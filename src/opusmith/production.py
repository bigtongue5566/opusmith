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


def _picture_gain(score, stems, members, rate, frames):
    """Conservative mid-band competition control with a separate reading envelope."""
    if not score.picture_mix or not members.get("front"):
        return {}, []
    # Fractional 50 ms blocks at 22.05 kHz must not accumulate clock drift.
    edges = np.rint(np.arange(int(np.ceil(score.seconds*20)))*rate/20).astype(int)
    stop = round(score.seconds*rate)
    edges = edges[edges < stop]
    lengths = np.diff(np.append(edges, stop))

    def power(keys):
        stereo = np.zeros((frames, 2), dtype=np.float32)
        for key in keys:
            stereo += sf.read(stems/f"{key}.flac", dtype="float32", always_2d=True)[0]
        mid = _band(stereo, rate, (350, 3500))
        energy = np.mean(mid[:stop]**2, axis=1, dtype=np.float64)
        return np.add.reduceat(energy, edges)/lengths

    front = power(members["front"])
    bed = power(members.get("music", []))
    t = (edges+lengths*.5)/rate
    quiet = np.zeros(len(t), dtype=bool)
    for start, stop in score.reading_windows:
        quiet |= (t >= start) & (t < stop)
    # Only react while there is energy. Do not mistake silence for spectral competition.
    ratio = 10*np.log10((front+1e-12)/(bed+1e-12))
    both = (front > 1e-7) & (bed > 1e-7)
    reductions = {
        "front": np.where(quiet & (front > 1e-7), np.clip((ratio+6)*.4, 0, 3), 0),
        "music": np.where(~quiet & both, np.clip((6-abs(ratio))*.25, 0, 1.5), 0),
    }
    result = {}
    for bus, values in reductions.items():
        if bus in members and values.any():
            # Smooth over 150 ms, with a continuous gain curve between analysis frames.
            smooth = uniform_filter1d(values, 3, mode="nearest")
            smooth[quiet != (bus == "front")] = 0
            result[bus] = (np.append(t, score.seconds), np.append(smooth, 0.))
    windows = []
    for i in range(0, len(t), 10):
        start = i/20
        sl = slice(i, i+10)
        f, b = float(front[sl].mean()), float(bed[sl].mean())
        delta = round(float(10*np.log10(f/b)), 2) if min(f, b) > 1e-7 else None
        windows.append([round(start, 3), round(min(score.seconds, (i+10)/20), 3),
                        delta, bool(quiet[sl].any())])
    return result, windows


def groups(score, stems, mix, rate, track_stats):
    """Apply one detector per bus to the component stems. Their sum stays the premaster."""
    members = defaultdict(list)
    for t in score.tracks:
        members[routing(t)].append(t.id)
    curves, windows = _picture_gain(score, stems, members, rate, len(mix))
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
        if name == "front" and windows:
            report[name]["windows"] = windows
        if name in curves:
            times, reduction = curves[name]
            report[name]["picture_db"] = round(float(reduction.max()), 3)
            gain_db = np.interp(np.arange(len(mix))/rate, times, reduction, right=0.)
            envelope *= 10**(-gain_db/20)
        for key in ids:
            file = stems/f"{key}.flac"
            x = sf.read(file, dtype="float32", always_2d=True)[0]
            if peak or name in curves:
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
