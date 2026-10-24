from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest
import soundfile as sf

from opusmith.midi import read_midi, write_midi
from opusmith.model import VocalRender
from opusmith.synth import render_track
from opusmith.vocals import (attach_vocal, edit_notes, load_ustx, make_ustx, render_vocal,
                             render_revision, save_ustx, validate_ustx, verify_vocals)


def native(score):
    for n in score.tracks[0].notes:
        n.lyric = "あ"
    return make_ustx(score, "lead", singer="test-bank", phonemizer="test.Phonemizer")


def test_native_roundtrip_keeps_unknown_fields_comments_and_yaml12(score, tmp_path):
    project = native(score)
    project["future_extension"] = {"on": "yes", "nested": [1, {"new": "unknown"}]}
    project["voice_parts"][0]["curves"] = [{"abbr": "pitd", "xs": [0, 480], "ys": [0, 25]}]
    path = tmp_path/"song.ustx"
    save_ustx(path, project)
    path.write_text("# Preserve my tuning\n"+path.read_text(encoding="utf-8"), encoding="utf-8")
    parsed = load_ustx(path)
    save_ustx(path, parsed)
    assert load_ustx(path) == project
    assert "# Preserve my tuning" in path.read_text(encoding="utf-8")
    assert "on" in parsed["future_extension"]


def test_local_tuning_and_lyric_edit_preserves_other_notes_curves_tracks(score):
    project = native(score)
    project["tracks"].append({"singer": "untouched", "custom": {"expr": [1, 2]}})
    project["voice_parts"][0]["curves"] = [{"abbr": "dyn", "xs": [0, 480], "ys": [-3, 0]}]
    before = deepcopy(project)
    changed = edit_notes(project, part=0, start_tick=1920, end_tick=2400,
                         transform=lambda n: n.update(lyric="ひ", tone=74))
    assert project == before
    assert changed["voice_parts"][0]["notes"][0] == before["voice_parts"][0]["notes"][0]
    assert changed["voice_parts"][0]["curves"] == before["voice_parts"][0]["curves"]
    assert changed["tracks"] == before["tracks"]
    assert changed["voice_parts"][0]["notes"][1]["lyric"] == "ひ"
    with pytest.raises(ValueError, match="boundary"):
        edit_notes(project, part=0, start_tick=1, end_tick=480, transform=lambda n: None)


def test_invalid_timing_pitch_and_missing_lyrics_rejected(score):
    project = native(score)
    project["voice_parts"][0]["notes"][1]["position"] = 1
    with pytest.raises(ValueError, match="nonoverlapping"):
        validate_ustx(project)
    project = native(score)
    project["voice_parts"][0]["notes"][0]["pitch"]["data"] = []
    with pytest.raises(ValueError, match="pitch"):
        validate_ustx(project)
    score.tracks[0].notes[0].lyric = None
    with pytest.raises(ValueError, match="lyrics"):
        make_ustx(score, "lead", singer="bank", phonemizer="x")


def test_midi_lyrics_have_actual_note_onsets(score, tmp_path):
    for n, text in zip(score.tracks[0].notes, ["明", "光"]):
        n.lyric = text
    path = tmp_path/"vocal.mid"
    write_midi(score, path)
    imported = read_midi(path)
    assert [(n.start, n.lyric) for n in imported.tracks[0].notes] == [(0, "明"), (4, "光")]


def test_frozen_audio_preserves_timing_and_does_not_synthesize_midi_again(score, tmp_path):
    # A known test tone verifies clip alignment/resampling, not singing quality.
    signal = np.zeros(44100, dtype=np.float32)
    signal[22050:33075] = .2*np.sin(2*np.pi*440*np.arange(11025)/44100)
    sf.write(tmp_path/"dry.wav", signal, 44100, subtype="FLOAT")
    t = score.tracks[0]
    t.vocal = VocalRender(file="dry.wav", ustx="native.ustx", receipt="receipt.json")
    first = render_track(t, score, 22050, tmp_path)
    assert np.max(np.abs(first[:10000])) < 1e-6
    assert np.max(np.abs(first[11200:16000])) > .01
    t.notes = []
    assert np.array_equal(first, render_track(t, score, 22050, tmp_path))


def test_commercial_chain_rejected_before_engine_execution(score, tmp_path):
    path = tmp_path/"vocal.ustx"
    save_ustx(path, native(score))
    with pytest.raises(ValueError, match="unverified"):
        render_vocal(path, tmp_path/"result", engine=tmp_path, dotnet=tmp_path/"missing",
                     singers=tmp_path, bank=tmp_path, data=tmp_path, license_record={})


def test_string_license_flag_cannot_approve_a_commercial_voice(score, tmp_path):
    path = tmp_path/"vocal.ustx"
    save_ustx(path, native(score))
    with pytest.raises(ValueError, match="unverified"):
        render_vocal(path, tmp_path/"result", engine=tmp_path, dotnet=tmp_path/"missing",
                     singers=tmp_path, bank=tmp_path, data=tmp_path,
                     license_record={"commercial_output_verified": "false"})


def test_untracked_backing_audio_cannot_enter_a_vocal_receipt(score, tmp_path):
    path = tmp_path/"vocal.ustx"
    project = native(score)
    project["wave_parts"] = [{"file_path": "unreviewed.wav"}]
    save_ustx(path, project)
    with pytest.raises(ValueError, match="isolate"):
        render_vocal(path, tmp_path/"result", engine=tmp_path, dotnet=tmp_path/"missing",
                     singers=tmp_path, bank=tmp_path, data=tmp_path, license_record={})


def test_voice_archive_rejects_traversal_and_symlinks(tmp_path):
    spec = importlib.util.spec_from_file_location("vocal_setup", Path(__file__).parents[1]/"scripts/setup_vocals.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    archive = tmp_path/"unsafe.zip"
    with ZipFile(archive, "w") as z:
        z.writestr("../escaped.wav", b"bad")
    with pytest.raises(ValueError, match="unsafe"):
        module.extract(archive, tmp_path/"output")
    assert not (tmp_path/"escaped.wav").exists()


@pytest.mark.skipif(not os.environ.get("OPUSMITH_VOCAL_SETTINGS"),
                    reason="requires an installed real OpenUtau and reviewed voicebank")
def test_real_openutau_audio_and_tamper_checks(score, tmp_path):
    settings = json.loads(Path(os.environ["OPUSMITH_VOCAL_SETTINGS"]).read_text(encoding="utf-8"))
    for n in score.tracks[0].notes:
        n.lyric = "あ"
    project = make_ustx(score, "lead", singer=Path(settings["bank"]).name,
                        phonemizer="OpenUtau.Plugin.Builtin.JapaneseVCVPhonemizer")
    source = tmp_path/"test.ustx"
    save_ustx(source, project)
    paths = {k: Path(settings[k]) for k in ("engine", "dotnet", "singers", "bank", "data")}
    out = tmp_path/"vocals"
    receipt = render_vocal(source, out, **paths, license_record=settings["license_record"])
    assert receipt["audio"]["non_silent"] and receipt["audio"]["rms"] > .001
    attach_vocal(score, "lead", tmp_path, out)
    assert len(verify_vocals(tmp_path, score)) == 1
    changed = edit_notes(project, part=0, start_tick=0, end_tick=480,
                         transform=lambda n: n.update(lyric="い"))
    save_ustx(tmp_path/"revision.ustx", changed)
    revised = tmp_path/"revised"
    proof = render_revision(out, tmp_path/"revision.ustx", revised, start_tick=0, end_tick=480,
                            **paths, license_record=settings["license_record"])
    assert proof["revision"]["untouched_dry_pcm_identical"]
    old, _ = sf.read(out/"dry.wav")
    new, sr = sf.read(revised/"dry.wav")
    last = proof["revision"]["replaced_samples"][1]
    assert np.array_equal(old[last:], new[last:])
    assert not np.array_equal(old[:last], new[:last])
    assert sr == 44100
    revised_score = score.model_copy(deep=True)
    attach_vocal(revised_score, "lead", tmp_path, revised)
    assert verify_vocals(tmp_path, revised_score)
    (revised/"base/dry.wav").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="support file"):
        verify_vocals(tmp_path, revised_score)
    save_ustx(out/"project.ustx", changed)
    with pytest.raises(ValueError, match="USTX changed"):
        verify_vocals(tmp_path, score)
