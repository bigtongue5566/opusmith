from copy import deepcopy
from pathlib import Path

import mido
import numpy as np
import pytest
from pydantic import ValidationError

from opusmith import Note, Score
from opusmith.midi import humanize, read_midi, replace_region, write_midi
from opusmith.model import Automation, Bend, Control, inside


@pytest.mark.parametrize("field,value", [("bpm", 0), ("bpm", float("nan")),
                                       ("length_beats", -1), ("meter", (4, 3))])
def test_invalid_score(score, field, value):
    data = score.model_dump()
    data[field] = value
    with pytest.raises(ValidationError):
        Score.model_validate(data)


def test_invalid_references_and_bounds(score):
    data = score.model_dump()
    data["tracks"][0]["effects"]["sidechain_from"] = "absent"
    with pytest.raises(ValidationError):
        Score.model_validate(data)
    data = score.model_dump()
    data["tracks"][0]["notes"][0]["duration"] = 9
    with pytest.raises(ValidationError):
        Score.model_validate(data)


def test_roundtrip_midi_keeps_notes_timing_expression(score, tmp_path):
    score.tracks[0].controls = [Control(beat=1, number=11, value=70)]
    score.tracks[0].bends = [Bend(beat=2, value=1024)]
    path = tmp_path/"song.mid"
    write_midi(score, path)
    midi = mido.MidiFile(path, charset="utf-8")
    assert midi.type == 1 and len(midi.tracks) == 3
    assert midi.tracks[0][0].name == score.title
    restored = read_midi(path)
    assert restored.bpm == score.bpm and restored.meter == score.meter
    assert restored.length_beats == score.length_beats
    for a, b in zip(score.tracks, restored.tracks, strict=True):
        assert [n.model_dump() for n in a.notes] == [n.model_dump() for n in b.notes]
    assert restored.tracks[0].bends == score.tracks[0].bends
    assert any(c.number == 11 and c.value == 70 for c in restored.tracks[0].controls)


def test_articulation_is_real_midi_gate_change(score, tmp_path):
    score.tracks[0].notes[0].articulation = "staccato"
    path = tmp_path/"staccato.mid"
    write_midi(score, path)
    restored = read_midi(path)
    assert restored.tracks[0].notes[0].duration == pytest.approx(.55)


def test_import_refuses_tempo_loss(tmp_path):
    midi = mido.MidiFile()
    track = mido.MidiTrack()
    midi.tracks.append(track)
    track.extend([mido.MetaMessage("set_tempo", tempo=500000),
                  mido.Message("note_on", note=60, velocity=90),
                  mido.MetaMessage("set_tempo", tempo=600000, time=480),
                  mido.Message("note_off", note=60, time=480)])
    path = tmp_path/"variable.mid"
    midi.save(path)
    with pytest.raises(ValueError, match="tempo/meter"):
        read_midi(path)


def test_export_rejects_ambiguous_voice_before_writing(score, tmp_path):
    score.tracks[0].notes.append(Note(pitch=69, start=.5, duration=1))
    with pytest.raises(ValueError, match="same-pitch MIDI"):
        write_midi(score, tmp_path/"bad.mid")
    assert not (tmp_path/"bad.mid").exists()


def test_delayed_first_tempo_is_still_a_tempo_change(tmp_path):
    midi = mido.MidiFile()
    track = mido.MidiTrack()
    midi.tracks.append(track)
    track.extend([mido.Message("note_on", note=60, velocity=90),
                  mido.MetaMessage("set_tempo", tempo=600000, time=480),
                  mido.Message("note_off", note=60, time=480)])
    path = tmp_path/"delayed.mid"
    midi.save(path)
    with pytest.raises(ValueError, match="tempo/meter"):
        read_midi(path)


def test_region_edit_preserves_every_other_field(score):
    before = deepcopy(score.model_dump())
    edited = replace_region(score, "lead", 4, 8, [Note(pitch=76, start=4, duration=1)])
    assert score.model_dump() == before
    expected = deepcopy(before)
    expected["tracks"][0]["notes"][1]["pitch"] = 76
    expected["tracks"][0]["notes"][1]["velocity"] = 96
    assert edited.model_dump() == expected


def test_boundary_notes_not_silently_changed(score):
    with pytest.raises(ValueError, match="crosses edit boundary"):
        replace_region(score, "lead", .5, 2, [])
    with pytest.raises(ValueError, match="outside edit range"):
        replace_region(score, "lead", 4, 8, [Note(pitch=60, start=3, duration=1)])


def test_humanize_reproducible_and_bounded(score):
    notes = humanize(score.tracks[0].notes, seed=7, start=0, end=8)
    assert notes == humanize(score.tracks[0].notes, seed=7, start=0, end=8)
    assert all(0 <= n.start and n.start+n.duration <= 8 for n in notes)
    assert all(1 <= n.velocity <= 127 for n in notes)
    assert abs(notes[1].start-4) <= .012


@pytest.mark.parametrize("relative", ["../x.wav", "C:/secret", "\\\\host\\share", "/tmp/x", "a/../../x"])
def test_asset_path_safety(tmp_path, relative):
    with pytest.raises(ValueError):
        inside(tmp_path, relative)
    assert inside(tmp_path, "assets/x.wav") == tmp_path/"assets/x.wav"


def test_invalid_automation():
    for points in [[(2, 400), (1, 500)], [(0, 400), (0, 500)], [(0, np.inf)]]:
        with pytest.raises(ValidationError):
            Automation(parameter="cutoff_hz", points=points)


def test_score_schema_can_validate_saved_json(score, tmp_path):
    import json
    import jsonschema

    path = tmp_path/"score.json"
    score.save(path)
    jsonschema.validate(json.loads(path.read_text(encoding="utf-8")), Score.model_json_schema())
    assert Score.load(Path(path)) == score
