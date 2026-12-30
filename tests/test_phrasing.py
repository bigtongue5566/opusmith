import json

import numpy as np
import pytest
import soundfile as sf

from opusmith.editorial import profiles
from opusmith.phrasing import similarity
from opusmith.project import compare_picture_mixes, create_project, publish
from opusmith.studio import Arrangement, audition, distinct


def plan():
    return dict(title="dialogue", intent="test", style="lo-fi", purpose="stream",
                bpm=120, sections=[[0, "verse"]], production=True,
                tracks=[dict(id="keys", role="lead", gain_db=-14, patch=dict(engine="fm"),
                             automation={"gain_db": [[0, -16], [4, -14], [8, -18]]},
                             clips=[dict(at=0, length=2, repeat=4,
                                         notes=[[0, 60, .5, 70], [1, 64, .55, 74]])])])


def score(**kwargs):
    return Arrangement.model_validate({**plan(), **kwargs}).score(4)


def test_phrase_is_local_and_repeatable():
    edit = dict(track="keys", start_sec=1, end_sec=3, velocity=[.8, 1.2],
                articulation="legato", lean_ms=10, breath_ms=50, gain_db=-5)
    orig = score().tracks[0]
    revised = score(phrases=[edit]).tracks[0]
    assert revised == score(phrases=[edit]).tracks[0]
    assert orig.notes[:2]+orig.notes[6:] == revised.notes[:2]+revised.notes[6:]
    assert revised.notes[2].duration == pytest.approx(.75)
    assert revised.notes[2].velocity == 56
    assert revised.notes[3].start > 3
    assert revised.notes[5].duration == pytest.approx(.45)
    grid = [0, 1, 2, 4, 6, 7, 8]
    old, new = [np.interp(grid, *zip(*t.automation[0].points)) for t in [orig, revised]]
    assert new-old == pytest.approx([0, 0, 0, -5, 0, 0, 0])


def test_local_rewrite():
    edit = dict(track="keys", start_sec=1, end_sec=3, notes=[[.25, 67, 1, 80]])
    notes = score(phrases=[edit]).tracks[0].notes
    assert [n.start for n in notes] == [0, 1, 2.25, 6, 7]
    assert notes[2].pitch == 67
    for bad in (dict(track="absent"), dict(end_sec=5), dict(notes=[[0, 61, 5, 44]]),
                dict(notes=[[0, 60, 1, 50], [.5, 60, 1, 40]]), dict(velocity=[.1, 1])):
        with pytest.raises(ValueError):
            score(phrases=[{**edit, **bad}])


def test_micro_edits_and_transposition():
    a = score()
    b = score()
    b.tracks[0].notes[2].pitch += 1
    b.tracks[0].notes[2].start += .042
    assert not distinct(a, b)
    assert similarity(a, b)["all"]["matched"] == 7
    assert similarity(a, b) == similarity(b, a)
    b = score()
    for note in b.tracks[0].notes:
        note.pitch += 7
    b.bpm = 160
    assert not distinct(a, b)
    assert similarity(a, b)["all"]["overlap"] == 1
    # A changed tempo may add repetitions at the end of a fixed-duration picture.
    data = plan()
    data["tracks"][0]["clips"][0]["repeat"] = 8
    data["bpm"] = 150
    assert not distinct(a, Arrangement.model_validate(data).score(4))
    # A different tune on top of exactly the same rhythm is a valid candidate.
    for i, n in enumerate(b.tracks[0].notes):
        n.pitch = 77-i
    b.bpm = a.bpm
    assert distinct(a, b)


def test_percussion_cannot_hide_different_melodies():
    data = plan()
    data["tracks"].append(dict(id="drums", role="beat", gain_db=-20, patch=dict(engine="kit"),
                               clips=[dict(at=0, length=.1, repeat=80, notes=[[0, 42, .05, 60]])]))
    a = Arrangement.model_validate(data).score(4)
    b = a.model_copy(deep=True)
    for i, n in enumerate(b.tracks[0].notes):
        n.pitch = 70-i
        n.start += .125
    result = similarity(a, b)
    assert result["all"]["near"] and not result["pitched"]["near"]
    assert distinct(a, b)


def test_reading_mix_and_style(tmp_path):
    data = plan()
    data["tracks"].append(dict(data["tracks"][0], id="pad", role="harmony"))
    data.update(style="EDM + Lo-fi + 史詩", reading_windows=[[2, 3]], picture_mix=True)
    cues = [dict(start_sec=0, end_sec=2, motion_sec=1), dict(start_sec=2, end_sec=3, quiet=True),
            dict(start_sec=3, end_sec=4)]
    draft = audition(data, tmp_path/"trial", cues)
    assert draft["editorial"]["profiles"] == ["edm", "lofi", "epic", "stream"]
    assert len(draft["editorial"]["criteria"]) >= 6
    assert draft["editorial"]["motion"][0]["change_db"] is not None
    assert [w[0] for w in draft["front_windows"] if w[3]] == [2., 2.5]
    assert 0 < draft["picture_reduction_db"]["front"] <= 3
    assert 0 < draft["picture_reduction_db"]["music"] <= 1.5
    audio = tmp_path/"trial/audio"
    front, bed = [sf.read(audio/f"stems/{t}.flac", dtype="float32")[0] for t in ["keys", "pad"]]
    assert np.array_equal(front+bed, sf.read(audio/"premaster.wav", dtype="float32")[0])
    assert np.mean(front[46305:63945]**2) < np.mean(bed[46305:63945]**2)
    assert np.mean(front[2205:19845]**2) > np.mean(bed[2205:19845]**2)
    assert profiles(score(style="custom", purpose="")) == ["neutral"]
    assert profiles(score(style="custom", purpose="game")) == ["game"]
    json.dumps(draft, allow_nan=False)


def test_ties_are_order_independent(tmp_path):
    root = create_project(tmp_path/"p", "test", "tie")
    data = plan()
    for pan in (-.25, .25):
        data["tracks"][0]["pan"] = pan
        publish(root, Arrangement.model_validate(data).score(4), request="test", sample_rate=22050, mp3=False)
    pic = tmp_path/"pic"
    pic.write_bytes(b"picture")
    def compare(order, preferred=None):
        return compare_picture_mixes(root, order, picture=pic, cues=[dict(start_sec=0, end_sec=4)],
                                     studio=True, preferred=preferred)
    versions = ["v001", "v002"]
    first, second = compare(versions), compare(versions[::-1])
    assert first["tied"] == second["tied"] == versions
    assert first["selected"] == second["selected"]
    assert first["reason"] == "master_hash_tie"
    assert compare(versions, "v002")["selected"] == "v002"
    assert compare(versions, "v001")["reason"] == "preferred_tie"
