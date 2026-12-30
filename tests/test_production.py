import json

import numpy as np
import pytest
import soundfile as sf

from opusmith.audio import render, true_peak
from opusmith.production import finish, shape
from opusmith.studio import Arrangement, audition


def plan(engine="prism", pitch=60):
    return dict(title="proof", style="fusion", intent="test", production=True,
                bpm=120, sections=[[0, "theme"], [2, "answer"]],
                motifs={"theme": [[0, pitch, .45, 80], [.75, pitch, .75, 89]]},
                tracks=[dict(id="a", role="lead", gain_db=-14, patch={"engine": engine},
                             clips=[dict(at=0, length=2, motif="theme", repeat=2)])])


@pytest.mark.parametrize(("engine", "pitch"), [
    ("prism", 67), ("clubkit", 39), ("subbass", 33), ("sweep", 56), ("impact", 36),
    ("bowed", 72), ("spiccato", 50), ("pizzbass", 40)])
def test_real_new_voices(tmp_path, engine, pitch):
    summary = audition(plan(engine, pitch), tmp_path/"draft", [{"start_sec": 0, "end_sec": 2}])
    assert summary["lufs"] is not None
    assert summary["section_events"] == [["theme", 0, 2], ["answer", 1, 2]]
    assert summary["bus_reduction_db"] and summary["dynamics"]
    assert summary["peak_db"] <= -1.79
    assert json.loads((tmp_path/"draft/score.json").read_text())["production"]


def test_motif_variation_and_rejection():
    data = plan()
    data["tracks"][0]["clips"] = [dict(at=0, length=4, motif="theme", stretch=2,
                                       velocity_scale=.5, transpose=7)]
    score = Arrangement.model_validate(data).score(2)
    assert [(n.start,n.pitch,n.velocity) for n in score.tracks[0].notes] == [(0,67,40),(1.5,67,44)]
    for extra in ({"motif": "absent"}, {"notes": [[0, 65, .2, 80]]}, {"stretch": 0}):
        item = plan()
        item["tracks"][0]["clips"][0].update(extra)
        with pytest.raises(ValueError):
            Arrangement.model_validate(item).score(2)
    with pytest.raises(ValueError):
        bad = plan("subbass")
        bad["tracks"][0]["automation"] = {"morph": [[0,.1]]}
        Arrangement.model_validate(bad).score(2)


def test_group_mix_is_rebuildable(tmp_path):
    data = plan()
    data["tracks"].append(dict(data["tracks"][0], id="b", bus="front", gain_db=-18))
    data["tracks"][0]["automation"] = {"morph": [[0,.05],[3,.95]]}
    score = Arrangement.model_validate(data).score(2)
    paths = [tmp_path/"one", tmp_path/"two"]
    for out in paths:
        result = render(score, tmp_path, out, sample_rate=22050, mp3=False)
        a, b = [sf.read(out/"stems"/f"{i}.flac", dtype="float32")[0] for i in "ab"]
        assert np.array_equal(a+b, sf.read(out/"premaster.wav", dtype="float32")[0])
        assert result["mastering"]["buses"]["front"]["tracks"] == ["a", "b"]
        assert not result["master"]["clipped_samples"]
    assert (paths[0]/"master.wav").read_bytes() == (paths[1]/"master.wav").read_bytes()


def test_interleaved_loud_peaks():
    sr = 22050
    a = np.zeros((140000, 2), dtype=np.float32)
    a[[0, 512, 131071, 131072, -1],0] = 1
    a[:,1] = .3*a[:,0]
    master, gain, info = finish(a, sr, 5., .72, true_peak)
    assert gain > 0 and info["soft_clip_db"] > 0 and info["limiter_reduction_db"] > 0
    assert true_peak(master) <= .72
    assert master.shape == a.shape and np.all(np.isfinite(master))
    assert abs(master[131072,0]) > .5


def test_dynamic_eq_and_bands():
    x = np.sin(2*np.pi*3300*np.arange(44100)/44100).astype(np.float32)
    y, info = shape(np.stack([x,x], axis=1), 44100)
    assert info["presence_reduction_db"] > 0
    assert np.array_equal(y[:,0], y[:,1]) and np.max(abs(y)) < 1
