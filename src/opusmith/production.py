"""Stereo-linked offline dynamics. All decisions are based on the rendered signal."""
from collections import defaultdict

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt, resample_poly


def _band(x, rate, edges):
    kind = "bandpass" if isinstance(edges, tuple) else "lowpass"
    return sosfiltfilt(butter(2, edges, fs=rate, btype=kind, output="sos"), x,
                       axis=0).astype(np.float32)


def _level(x, rate, ms):
    energy = np.mean(x*x, axis=1, dtype=np.float64)
    rms2 = uniform_filter1d(energy, max(1, round(rate*ms/1000)), mode="nearest")
    return 10*np.log10(np.maximum(1e-13, rms2))


def _compression(x, rate, threshold, slope, maximum, ms=65):
    # Symmetric offline detector with shared left/right gain. Threshold is RMS dBFS.
    over = np.clip((_level(x, rate, ms)-threshold)*slope, 0, maximum)
    reduction = uniform_filter1d(over, int(rate*.022), mode="nearest")
    return (10**(-reduction/20)).astype(np.float32), round(float(reduction.max()), 3)


def routing(t):
    if t.bus != "auto":
        return t.bus
    if t.is_drum:
        return "drums"
    if t.role in ("bass", "sub"):
        return "bass"
    if t.role in ("theme", "lead", "counter") or t.vocal:
        return "front"
    return "music"


def groups(score, stems, mix, rate, track_stats):
    """Apply one detector per bus to the component stems. Their sum stays the premaster."""
    members = defaultdict(list)
    for t in score.tracks:
        members[routing(t)].append(t.id)
    report = {}
    signals = {t["id"]: t for t in track_stats}
    mix.fill(0)
    for name, ids in members.items():
        bus = np.zeros_like(mix)
        for key in ids:
            bus += sf.read(stems/f"{key}.flac", dtype="float32", always_2d=True)[0]
        # Derive a soft reference per group, independent of absolute session gain.
        rms = float(10*np.log10(max(1e-12, np.mean(bus*bus))))
        delta, ratio = {"drums": (5, .38), "bass": (3, .31), "music": (4, .25),
                        "front": (3, .35), "bypass": (0, 0)}[name]
        envelope, peak = _compression(bus, rate, rms+delta, ratio, 2.5,
                                      32 if name == "drums" else 85)
        report[name] = dict(tracks=ids, max_reduction_db=peak, threshold_dbfs=rms+delta)
        for key in ids:
            file = stems/f"{key}.flac"
            x = sf.read(file, dtype="float32", always_2d=True)[0]
            if peak:
                sf.write(file, x*envelope[:, None], rate, subtype="PCM_24")
                x = sf.read(file, dtype="float32", always_2d=True)[0]
            mix += x
            signals[key].update(bus=name, peak_dbfs=float(20*np.log10(max(1e-12, np.max(abs(x))))),
                                rms_dbfs=float(10*np.log10(max(1e-24, np.mean(x*x)))))
    return report


def shape(x, rate):
    """Reduce intermittent upper-mid glare, then compress complementary residual bands."""
    level = float(10*np.log10(max(1e-12, np.mean(x*x))))
    presence = _band(x, rate, (2450, 5100))
    gain, glare = _compression(presence, rate, level-9, .46, 3.0, 28)
    x = x + presence*(gain-1)[:, None]
    del presence
    low, high = _band(x, rate, 145), x-_band(x, rate, 4200)
    mid = x-low-high
    result = np.zeros_like(x)
    reductions = {}
    for name, band, delta, slope in (("low", low, 0, .4), ("mid", mid, 2, .23),
                                      ("high", high, -9, .32)):
        g, reductions[name] = _compression(band, rate, level+delta, slope, 2.4)
        result += band*g[:, None]
    return result, dict(presence_reduction_db=glare, band_reduction_db=reductions)


def finish(x, rate, target_gain, ceiling, peak_meter):
    """Soft knee saturator, linked lookahead peak gain and final oversampled safety trim."""
    # Bound make-up on highly dynamic material. Leave dynamics when loudness is unreachable.
    gain = min(target_gain, 3*ceiling/max(1e-12, np.max(np.abs(x))))
    y = x*gain
    knee = .76*ceiling
    span = .46*ceiling
    before = float(abs(y).max())
    if before > knee:
        # Chunked oversampling keeps temporary storage bounded for longer projects.
        for start in range(0, len(y), 131072):
            left = max(0, start-64)
            stop = min(len(y), start+131072)
            z = resample_poly(x[left:stop+64]*gain, 2, 1, axis=0)
            over = np.maximum(0., abs(z)-knee)
            z += np.sign(z)*(span*np.tanh(over/span)-over)
            y[start:stop] = resample_poly(z, 1, 2, axis=0)[start-left:stop-left]
    clip_db = 20*np.log10(max(1., before/max(1e-12, float(abs(y).max()))))
    # A centred maximum followed by a smaller centred smoothing window retains
    # the instantaneous peak bound and avoids adding delay to the picture.
    radius = round(rate*.005)
    top = maximum_filter1d(abs(y).max(axis=1), 2*radius+1, mode="nearest")
    g = np.minimum(1., ceiling/np.maximum(top, 1e-9))
    g = uniform_filter1d(g, 2*radius+1, mode="nearest")
    y *= g[:, None]
    trim = min(1., (ceiling-2e-6)/max(1e-12, peak_meter(y)))
    return y*trim, float(gain*trim), dict(soft_clip_db=float(clip_db),
        limiter_reduction_db=float(-20*np.log10(g.min())), trim_db=float(20*np.log10(trim)))
