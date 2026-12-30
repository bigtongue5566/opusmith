"""Original wavetable pairs and synthesized percussion. No external presets or loops."""
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=64)
def _pair(harmonics):
    phase = np.arange(2049)*2*np.pi/2048
    hollow = np.zeros_like(phase)
    bright = np.zeros_like(phase)
    for k in range(1, harmonics+1):
        wave = np.sin(phase*k)
        hollow += wave*(1.0 if k % 2 else .18)/k**1.65
        bright += wave*(1+.46*np.exp(-((k-5)/2)**2))/k
    return hollow/abs(hollow).max(), bright/abs(bright).max()


def prism(p, freq, time, env, rate, rng, amount):
    """Pitch-bounded stereo unison with continuous per-note and beat modulation."""
    a, b = _pair(max(1, min(64, int(.21*rate/max(freq.max(), 1)))))
    blend = np.clip(amount + .23*np.exp(-time/max(.01, p.decay)) +
                    p.motion*np.sin(2*np.pi*p.lfo_hz*time), 0, 1)
    sound = np.zeros((len(time), 2))
    for pos in np.linspace(-1, 1, p.voices) if p.voices > 1 else [0.]:
        flutter = np.sin(time*2*np.pi*rng.uniform(.21, .58)+rng.random()*6.28)
        phase = np.cumsum(freq*2**((pos*p.detune_cents+flutter*1.7)/1200))/rate
        phase = ((phase + (.17*rng.random() if pos else 0)) % 1)*2048
        idx = phase.astype(np.int32)
        f = phase-idx
        soft = a[idx]+(a[idx+1]-a[idx])*f
        hard = b[idx]+(b[idx+1]-b[idx])*f
        mono = soft+(hard-soft)*blend
        sound[:, 0] += mono*np.sqrt(1-pos*p.width)
        sound[:, 1] += mono*np.sqrt(1+pos*p.width)
    return sound*(env/(1.25*np.sqrt(p.voices)))[:, None]


def percussion(pitch, t, rate, rng):
    noise = rng.normal(0, 1, len(t))
    edge = np.diff(noise, prepend=0)*.48
    if pitch == 36:
        body = np.sin(2*np.pi*(49*t+2.12*(1-np.exp(-t/.018))))
        return np.tanh(1.9*body)*np.exp(-t/.147)+.21*edge*np.exp(-t/.006)
    if pitch in (37, 38, 39):
        if pitch == 39:
            tail = sum(np.where(t>=s, np.exp(-(t-s)/.007), 0) for s in (0, .011, .024))
            return .55*edge*(tail+.36*np.exp(-t/.084))
        base = 330 if pitch == 37 else 187
        return (.73*np.sin(2*np.pi*(base*t+.39*(1-np.exp(-t/.012))))*np.exp(-t/.058)
                + (.16 if pitch == 37 else .6)*edge*np.exp(-t/.084))
    if pitch in (42, 46, 49):
        metal = sum(np.sin(2*np.pi*k*t) for k in (4171, 5621, 7147, 8527) if k < rate*.24)
        return (.28*edge+.042*metal)*np.exp(-t/{42: .032, 46: .18, 49: .45}[pitch])
    raise ValueError("clubkit expects MIDI 36, 37, 38, 39, 42, 46 or 49")
