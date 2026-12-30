import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from opusmith import Note, Patch
from opusmith.instruments import BANK, regions, render_instrument, sampled_voice
from opusmith.project import create_project, publish
from opusmith.studio import Arrangement
from opusmith.synth import render_track


def test_bank_files():
    assert len(regions()) == 118
    for r in regions():
        assert hashlib.sha256((BANK/r["file"]).read_bytes()).hexdigest() == r["sha256"]
        assert r["file"] in (BANK/(r["instrument"]+".sfz")).read_text(encoding="utf8")


@pytest.mark.parametrize("engine", ["grand", "kit", "drift"])
def test_real_stems(tmp_path, engine):
    data = dict(title="sample test", style="test", intent="dynamics", bpm=90,
                sections=[[0, "one"]], tracks=[dict(id="part", role="texture", gain_db=-13,
                    patch=dict(engine=engine, release=.38), timing_ms=8, velocity_jitter=5,
                    clips=[dict(at=0, length=1, repeat=3, notes=[
                        [0, 46 if engine=="kit" else 60, .55, 62],
                        [.65, 42 if engine=="kit" else 67, .3, 94]])])])
    plan = Arrangement.model_validate(data)
    score = plan.score(2)
    assert score == plan.score(2)
    assert score.tracks[0].notes[0].start == 0
    assert score.tracks[0].notes[1].start != .65
    root = create_project(tmp_path/"song", "test", "test")
    out = publish(root, score, request="test", sample_rate=22050, mp3=False)
    assert json.loads((out/"audio/render.json").read_text(encoding="utf8"))["master"]["non_silent"]
    if engine != "drift":
        assert "VCSL" in (out/"ASSET_CREDITS.md").read_text(encoding="utf8")


def test_pitch_velocity_and_rotation(score, tmp_path):
    track = score.tracks[0]
    track.patch = Patch(engine="grand", release=.4)
    note = Note(start=0, pitch=60, duration=2, velocity=58)
    x = sampled_voice(note, track, score, 44100, 0)
    note.velocity = 100
    y = sampled_voice(note, track, score, 44100, 0)
    assert np.std(y) > np.std(x)
    assert not np.allclose(x/np.std(x), y/np.std(y))
    fft = np.abs(np.fft.rfft(y[:44100, 0]))
    assert fft[257:265].max() > fft.max()*.12
    track.patch = Patch(engine="kit")
    for pitch in [36, 37, 38, 42, 46]:
        note.pitch = pitch
        a = sampled_voice(note, track, score, 22050, 0)
        b = sampled_voice(note, track, score, 22050, 1)
        assert np.std(a) > 0 and not np.allclose(a[:512], b[:512])
    with pytest.raises(ValueError, match="kit MIDI"):
        render_track(track, score, 22050, tmp_path)


@pytest.mark.parametrize("ext,executable", [(".sf2", "fluidsynth"), (".sfz", "sfizz-render")])
def test_external_bridge(tmp_path, monkeypatch, ext, executable):
    def run(args, **kwargs):
        assert args[0] == executable and kwargs["check"] and "shell" not in kwargs
        wav = Path(args[args.index("-F" if ext == ".sf2" else "--wav")+1])
        sf.write(wav, .1*np.sin(np.arange(22050)*.1), 22050)
    monkeypatch.setattr("opusmith.instruments.shutil.which", lambda name: None)
    monkeypatch.setattr("opusmith.instruments.subprocess.run", run)
    bank, midi, output = tmp_path/("test"+ext), tmp_path/"test.mid", tmp_path/"out.wav"
    bank.touch()
    midi.touch()
    assert render_instrument(midi, bank, output, rate=22050)["frames"] == 22050
    with pytest.raises(ValueError):
        render_instrument(midi, bank, output, rate=22050)
