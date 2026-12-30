"""Bundled CC0 instruments. Optional offline MIDI rendering uses trusted local banks only."""
from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from .model import inside

BANK = Path(__file__).resolve().parent / "bank"
SOURCE = "https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409"
ORCHESTRA = "https://github.com/sgossner/VSCO-2-CE/tree/52ceb8232052f43e60090dbdccc6eff7d0252ac2"
SAMPLED = ("grand", "kit", "bowed", "spiccato", "pizzbass")
DRUMS = {36: "kick", 37: "rim", 38: "snare", 42: "closed_hat", 46: "open_hat"}


@lru_cache(maxsize=1)
def regions():
    return json.loads((BANK/"regions.json").read_text(encoding="utf-8"))


def credits(score):
    for engine in SAMPLED:
        ids = [t.id for t in score.tracks if t.patch.engine == engine and not t.vocal]
        if not ids:
            continue
        original = engine in ("grand", "kit")
        title = {"grand": "VCSL Kawai Grand", "kit": "VCSL percussion"}.get(engine, "VSCO 2 CE " + engine)
        yield dict(title=title, creator="Versilian Studios LLC",
                   source_url=SOURCE if original else ORCHESTRA, license="CC0",
                   license_version="1.0", license_url="https://creativecommons.org/publicdomain/zero/1.0/",
                   file="opusmith/bank/regions.json",
                   sha256=hashlib.sha256((BANK/"regions.json").read_bytes()).hexdigest(),
                   modifications=["裁切起音空白、低切、重取樣、尾音淡出、峰值調整、FLAC 編碼"]
                   + (["低鼓疊合低頻、鼓邊疊合短小鼓及共振音"] if engine == "kit" else []),
                   used_by_tracks=ids, quality_limitations="有限音區、力度與輪替層，逐檔來源見 regions.json")


@lru_cache(maxsize=50)
def _load(name, digest):
    file = inside(BANK, name)
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"invalid instrument sample: {name}")
    x, sr = sf.read(file, dtype="float32", always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    if x.shape[1] != 2 or not np.isfinite(x).all():
        raise ValueError("expected mono/stereo sample")
    return x, sr


def sampled_voice(note, track, score, rate, index):
    """Natural attack/decay, separately damped piano tails and rotating percussion."""
    engine = track.patch.engine
    drum = engine == "kit"
    rotate = engine in ("kit", "spiccato", "pizzbass")
    if track.bends:
        raise ValueError("sample bank pitch bends are not supported")
    available = [r for r in regions() if r["instrument"] == track.patch.engine
                 and r["lokey"] <= note.pitch <= r["hikey"] and r["rr"] == (1+index % 2 if rotate else 1)]
    if not available:
        raise ValueError("kit MIDI 36,37,38,42,46 or grand MIDI 28–101 required for those engines, strings 34–88, pizzbass 26–61")
    velocity = min(127, note.velocity+(10 if note.articulation == "accent" else 0))
    sec = note.duration * 60 / score.bpm * (.55 if note.articulation == "staccato" else 1)
    release = max(.05, track.patch.release)
    mix = None
    # Preserve distinct hammer attacks, crossfade soft/hard recordings near the split.
    for region in available:
        if engine != "grand":
            weight = float(region["lovel"] <= velocity <= region["hivel"])
        else:
            blend = np.clip((velocity-64)/28, 0, 1)
            weight = np.sin(blend*np.pi/2) if region["lovel"] > 1 else np.cos(blend*np.pi/2)
        if weight < 1e-6:
            continue
        x, sr = _load(region["file"], region["sha256"])
        speed = 2**((note.pitch-region["root"])/12)
        length = len(x)/sr/speed
        if not drum or note.pitch == 46:
            length = min(length, sec+release)
        count = int(np.ceil(length*rate*2))
        t = np.arange(count)/(rate*2)
        # Interpolate at double rate and anti-alias before decimation.
        pos = t * sr * speed
        idx = np.minimum(pos.astype(int), len(x)-1)
        frac = (pos-idx)[:, None]
        wave = x[idx]*(1-frac) + x[np.minimum(idx+1, len(x)-1)]*frac
        if not drum or note.pitch == 46:
            wave *= np.clip(1-(t-sec)/release, 0, 1)[:, None]**2
        wave = resample_poly(wave, 1, 2, axis=0).astype(np.float32)
        if mix is None:
            mix = np.zeros_like(wave)
        n = min(len(mix), len(wave))
        mix[:n] += weight*wave[:n]
    if drum:
        # Preserve the recorded transients, shape the tails for a close, dry kit.
        t = np.arange(len(mix)) / rate
        if note.pitch == 37:
            # Dampen the ringing stick resonance. A soft shell mode gives it body.
            mix *= (.19*np.exp(-t/.025))[:, None]
            # A quiet, short snare layer softens the pitched stick transient.
            layer = note.model_copy(update={"pitch": 38, "velocity": 68, "articulation": "normal"})
            shell = sampled_voice(layer, track, score, rate, index)
            n = min(len(shell), len(mix))
            mix[:n] += .85*shell[:n]*np.exp(-t[:n, None]/.052)
            body = .17*np.sin(2*np.pi*(215+index%2*6)*t)*np.exp(-t/.027)
            mix += body[:, None]
        elif note.pitch == 36:
            # A short falling low layer supports the orchestral beater without a long rumble.
            phase = 58*t + 1.24*(1-np.exp(-t/.015))
            body = np.sin(2*np.pi*phase)*np.exp(-t/.096)*np.minimum(t/.002, 1)
            mix *= (.76*np.exp(-t/.145))[:, None]
            mix += (.42*body)[:, None]
        elif note.pitch == 42:
            mix *= (.86*np.exp(-t/.105))[:, None]
    return mix * (velocity/127)**1.35


def render_instrument(midi: Path, bank: Path, output: Path, *, rate=44100):
    """Offline FluidSynth/sfizz bridge for trusted local projects, never model-provided paths.

    An SFZ can reference other files. Only use a library you trust and have permission to use.
    Archive the external bank's source and licence with the project before distribution.
    """
    bank, midi, output = Path(bank).resolve(strict=True), Path(midi).resolve(strict=True), Path(output)
    if rate not in (22050, 32000, 44100, 48000) or midi.suffix.lower() not in (".mid", ".midi"):
        raise ValueError("unsupported MIDI format or sample rate")
    if output.suffix.lower() != ".wav" or output.exists():
        raise ValueError("use a new .wav destination")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp)/"render.wav"
        if bank.suffix.lower() in (".sf2", ".sf3"):
            args = ["fluidsynth", "-ni", "-F", str(wav), "-T", "wav", "-r", str(rate),
                    str(bank), str(midi)]
        elif bank.suffix.lower() == ".sfz":
            cli = "sfizz_render" if not shutil.which("sfizz-render") and shutil.which("sfizz_render") else "sfizz-render"
            args = [cli, "--wav", str(wav), "--sfz", str(bank), "--midi",
                    str(midi), "--samplerate", str(rate)]
        else:
            raise ValueError("expected SoundFont or SFZ instrument")
        subprocess.run(args, check=True, timeout=180, stdin=subprocess.DEVNULL, capture_output=True)
        with sf.SoundFile(wav) as f:
            if f.samplerate != rate or f.channels not in (1, 2) or not 0 < len(f) <= rate*600:
                raise ValueError("invalid rendered stem")
            data = f.read(always_2d=True)
        if not np.isfinite(data).all() or np.max(np.abs(data)) < .00001:
            raise ValueError("invalid or silent audio")
        with output.open("xb") as stream:
            sf.write(stream, data, rate, format="WAV", subtype="PCM_24")
    return {"engine": args[0], "sample_rate": rate, "frames": len(data),
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}
