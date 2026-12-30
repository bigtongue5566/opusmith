import json

import pytest

from opusmith.project import compare_picture_mixes, create_project, publish
from opusmith.studio import Arrangement, audition, distinct


def plan():
    return dict(title="studio", style="syncopated", intent="response", bpm=90, meter=[3, 4],
                sections=[[0, "start"], [1.25, "answer"]], tracks=[dict(
                    id="keys", role="lead", gain_db=-15, patch=dict(engine="felt"),
                    effects=dict(chorus_mix=.2, phaser_mix=.12, saturation_db=4),
                    automation={"pan": [[0, -.25], [2, .25]]},
                    clips=[dict(at=0, length=1, repeat=3, swing=.08,
                                notes=[[0, 62, .4, 75], [.5, 69, .48, 64]])])])


def test_arrangement():
    s = Arrangement.model_validate(plan()).score(2)
    assert s.seconds == 2 and s.meter == (3, 4)
    assert s.sections[1].start == 1.25
    assert s.tracks[0].notes[1].start == pytest.approx(.58)
    assert s.tracks[0].notes[-1].duration == pytest.approx(.42)
    other = plan()
    other["title"] = "changed"
    other["tracks"][0]["patch"]["engine"] = "fm"
    assert not distinct(s, Arrangement.model_validate(other).score(2))
    other["bpm"] = 110
    assert distinct(s, Arrangement.model_validate(other).score(2))


@pytest.mark.parametrize("key,value", [
    ("patch", {"engine": "sample", "sample": "../private"}),
    ("clips", [dict(at=0, length=1, repeat=5000, notes=[[0, 60, 1, 90]])]),
    ("automation", {"invalid": [[0, 1]]}),
    ("clips", [dict(at=0, length=1, notes=[[.25, 256, 1, 90]])]),
    ("path", "file"), ("id", "../../"),
])
def test_untrusted_plan(key, value):
    data = plan()
    data["tracks"][0][key] = value
    with pytest.raises(ValueError):
        Arrangement.model_validate(data).score(2)


def test_measured_audition_and_selection(tmp_path):
    cues = [dict(start_sec=0, end_sec=1, motion_sec=.5),
            dict(start_sec=1, end_sec=2, quiet=True)]
    brief = audition(plan(), tmp_path/"demo", cues)
    assert brief["lufs"] is not None and len(brief["scene_rms_db"]) == 2
    assert len(brief["motion_onset_gap_s"]) == 1
    assert brief["subjective"] == "not_listened"
    assert (tmp_path/"demo/audio/master.wav").stat().st_size > 1000
    root = create_project(tmp_path/"song", "request", "brief")
    for engine in ("felt", "fm"):
        data = plan()
        data["tracks"][0]["patch"]["engine"] = engine
        publish(root, Arrangement.model_validate(data).score(2), request=engine,
                sample_rate=22050, mp3=False)
    picture = tmp_path/"picture"
    picture.write_bytes(b"test")
    result = compare_picture_mixes(root, ["v001", "v002"], picture=picture, cues=cues, studio=True)
    assert result["selected"] in {"v001", "v002"}
    assert result["candidates"][0]["studio"] == brief
    json.dumps(result, allow_nan=False)
    (root/"versions/v001/score.json").write_text("{}")
    with pytest.raises(ValueError, match="evidence"):
        compare_picture_mixes(root, ["v001", "v002"], picture=picture, cues=cues, studio=True)


def test_guides():
    from opusmith.studio import guide
    assert "Arrangement" in guide("studio")
    assert "House" in guide("house")
    with pytest.raises(ValueError):
        guide("../pyproject.toml")
