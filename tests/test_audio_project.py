import json

import numpy as np
import pytest
import soundfile as sf
from scipy.signal import periodogram

from opusmith import Note, Patch, Score
from opusmith.audio import analyze, process_asset, render
from opusmith.midi import replace_region
from opusmith.project import append_history, create_project, publish, sha, verify_history
from opusmith.synth import render_track


@pytest.mark.parametrize("engine", ["supersaw", "pluck", "acid", "wobble", "reese", "pad",
                                     "fm", "felt", "chamber", "additive", "wavetable", "kick", "snare", "hat", "noise"])
def test_every_synth_engine_is_audible_and_deterministic(score, tmp_path, engine):
    track = score.tracks[0].model_copy(deep=True)
    track.patch = Patch(engine=engine, wavetable=list(np.sin(np.linspace(0, 2*np.pi, 64, endpoint=False))))
    first = render_track(track, score, 22050, tmp_path)
    second = render_track(track, score, 22050, tmp_path)
    assert np.array_equal(first, second)
    assert np.isfinite(first).all() and np.max(np.abs(first)) > .001
    assert np.max(np.abs(first)) < 1


def test_actual_pitch_not_noise_or_dummy_audio(score, tmp_path):
    track = score.tracks[0].model_copy(deep=True)
    track.patch = Patch(engine="additive", partials=[1], attack=.005, release=.05)
    data = render_track(track, score, 22050, tmp_path)
    freq, power = periodogram(data[1000:9000, 0], fs=22050)
    assert freq[np.argmax(power)] == pytest.approx(440, abs=4)


def test_real_render_and_stem_reconstruction(score, tmp_path):
    out = tmp_path/"render"
    result = render(score, tmp_path, out, sample_rate=22050)
    master, sr = sf.read(out/"master.wav", always_2d=True)
    assert sr == 22050 and result["master"]["non_silent"]
    assert result["master"]["clipped_samples"] == 0
    assert result["master"]["estimated_true_peak_dbfs"] <= score.ceiling_db+.02
    assert (out/"master.mp3").stat().st_size > 1000
    stems = [sf.read(p, dtype="float32", always_2d=True)[0] for p in sorted((out/"stems").glob("*.flac"))]
    premaster, _ = sf.read(out/"premaster.wav", dtype="float32", always_2d=True)
    assert np.max(np.abs(sum(stems)-premaster)) < 1e-6
    assert master.shape == premaster.shape and len(master) == 5*sr
    with pytest.raises(FileExistsError):
        render(score, tmp_path, out)


def test_empty_notes_cannot_be_success(score, tmp_path):
    for track in score.tracks:
        track.notes = []
    with pytest.raises(ValueError, match="silent"):
        render(score, tmp_path, tmp_path/"silent", sample_rate=22050, mp3=False)


def test_local_history_exact_prompt_and_tamper_detection(tmp_path):
    root = tmp_path/"song"
    prompt = "原文\r\n第二行：不要改寫。\n"
    create_project(root, prompt, "brief")
    assert (root/"ORIGINAL_PROMPT.txt").read_bytes() == prompt.encode("utf-8")
    append_history(root, "改第二段", version="v002", assumptions=["保持節奏"])
    events = verify_history(root)
    assert events[0]["text"] == prompt and events[1]["version"] == "v002"
    (root/"ORIGINAL_PROMPT.txt").write_text("改掉的原文", encoding="utf-8")
    with pytest.raises(ValueError, match="original prompt"):
        verify_history(root)


def test_revision_reports_versions_and_unrelated_stem_hashes(score, tmp_path):
    root = create_project(tmp_path/"song", "只改旋律指定區間", "# Brief\nTest")
    first = publish(root, score, request="first", sample_rate=22050, mp3=False)
    changed = replace_region(score, "lead", 4, 8, [Note(pitch=76, start=4, duration=1)])
    second = publish(root, changed, request="只改4–8拍", sample_rate=22050, mp3=False)
    assert first.name == "v001" and second.name == "v002"
    assert sha(first/"audio/stems/bass.flac") == sha(second/"audio/stems/bass.flac")
    assert sha(first/"audio/stems/lead.flac") != sha(second/"audio/stems/lead.flac")
    assert Score.load(first/"score.json") == score
    assert json.loads((root/"CURRENT.json").read_text())["version"] == "v002"
    report = (second/"COMPOSITION_REPORT.md").read_text(encoding="utf-8")
    assert "旋律" in report and "未進行" in report and "4–8拍" in report
    assert len(verify_history(root)) == 3


def test_failed_render_not_promoted_to_current(score, tmp_path):
    root = create_project(tmp_path/"song", "test", "brief")
    for t in score.tracks:
        t.notes = []
    with pytest.raises(ValueError):
        publish(root, score, request="failure case", sample_rate=22050, mp3=False)
    assert not (root/"CURRENT.json").exists()
    assert json.loads((root/"versions/v001/version.json").read_text())["status"] == "failed"


def test_asset_processing_real_audio_changes_pitch_and_time(tmp_path):
    sr = 22050
    source = tmp_path/"source.wav"
    sf.write(source, .2*np.sin(2*np.pi*440*np.arange(sr*3)/sr), sr)
    target = tmp_path/"processed.wav"
    result = process_asset(source, target, start=.2, duration=2, semitones=12, tempo=.8)
    data, sr2 = sf.read(target)
    assert 2.3 < result["duration_seconds"] < 2.7
    freq, power = periodogram(data[:sr2, 0], fs=sr2)
    assert freq[np.argmax(power)] == pytest.approx(880, abs=5)
    assert "atempo=" in str(result["filters"])


def test_analysis_rejects_nonfinite():
    with pytest.raises(ValueError, match="nonfinite"):
        analyze(np.full((22050, 2), float("nan")), 22050)


def test_complete_production_needs_no_network(score, tmp_path, monkeypatch):
    import socket

    def no_network(*args, **kwargs):
        raise AssertionError("offline production attempted a network connection")
    monkeypatch.setattr(socket.socket, "connect", no_network)
    root = create_project(tmp_path/"offline", "完全離線作曲", "離線合成")
    out = publish(root, score, request="offline", sample_rate=22050)
    assert (out/"audio/master.wav").exists() and (out/"audio/master.mp3").exists()


def test_review_bound_to_published_master(tmp_path, score):
    from opusmith.project import record_listening_review
    root = create_project(tmp_path/"song", "test", "brief")
    version = publish(root, score, request="one", sample_rate=22050, mp3=False)
    snapshots = {name: sha(version/name) for name in ("QUALITY_REPORT.md", "COMPOSITION_REPORT.md")}
    review = dict(master_sha256=sha(version/"audio/master.wav"), reviewer="test", method="fixture",
                  verdict="revise", observations=[dict(time="0s", note="tone")])
    for change in (dict(master_sha256="0"*64), dict(observations=[]), dict(method=" ")):
        with pytest.raises(ValueError):
            record_listening_review(root, review | change)
    path = record_listening_review(root, review)
    assert json.loads(path.read_text(encoding="utf-8")) == review
    record_listening_review(root, review)
    for name, digest in snapshots.items():
        assert sha(version/name) == digest
        assert (root/name).read_text(encoding="utf-8").count("revise") == 1
    publish(root, score, request="two", sample_rate=22050, mp3=False)
    assert "revise" not in (root/"QUALITY_REPORT.md").read_text(encoding="utf-8")
    assert path.exists()
    assert not (root/"listening-reviews/v002.json").exists()


def test_review_rejects_replaced_master_even_with_matching_review(tmp_path, score):
    from opusmith.project import record_listening_review
    root = create_project(tmp_path/"song", "test", "brief")
    version = publish(root, score, request="one", sample_rate=22050, mp3=False)
    master = version/"audio/master.wav"
    master.write_bytes(b"replaced")
    review = dict(master_sha256=sha(master), reviewer="test", method="fixture",
                  verdict="revise", observations=[dict(time="0s", note="tone")])
    with pytest.raises(ValueError, match="母帶與匯出紀錄不符"):
        record_listening_review(root, review)
    assert not (root/"listening-reviews/v001.json").exists()
    assert sha(root/"QUALITY_REPORT.md") == sha(version/"QUALITY_REPORT.md")


def test_listening_comparison_does_not_promote_unqualified_audio(tmp_path, score):
    from opusmith.project import LISTENING_CRITERIA, compare_listening_reviews, record_listening_review
    root = create_project(tmp_path/"song", "test", "brief")
    first = publish(root, score, request="A", sample_rate=22050, mp3=False)
    changed = score.model_copy(deep=True)
    changed.tracks[0].notes[0].pitch += 3
    second = publish(root, changed, request="B", sample_rate=22050, mp3=False)

    def compare(versions=("v001", "v002")):
        return compare_listening_reviews(root, list(versions), rationale="matched playback test")

    def save(folder, **changes):
        review = dict(master_sha256=sha(folder/"audio/master.wav"), reviewer="test", method="fixture",
                      verdict="fixture", observations=[dict(time="0s", note="fixture")])
        return record_listening_review(root, review | changes, version=folder.name)

    passing = dict(scores=dict.fromkeys(LISTENING_CRITERIA, 8), decision="accept")
    root_report = sha(root/"QUALITY_REPORT.md")
    with pytest.raises(ValueError, match="尚未試聽"):
        compare()
    save(first)
    with pytest.raises(ValueError, match="尚未評分"):
        compare()
    for bad in (True, -1, 11, 7.5, None, "9"):
        with pytest.raises(ValueError, match="整數"):
            save(first, scores=passing["scores"] | {"fit": bad}, decision="accept")
    weak = dict(scores=dict.fromkeys(LISTENING_CRITERIA, 10) | {"fit": 6}, decision="accept")
    with pytest.raises(ValueError, match="修訂建議"):
        save(first, **weak)
    save(first, **weak, revision="rewrite intro")
    assert sha(root/"QUALITY_REPORT.md") == root_report
    save(second, scores=passing["scores"], decision="revise", revision="tame noise")
    assert compare()["status"] == "revise"
    assert "退回重做" in (root/"QUALITY_REPORT.md").read_text(encoding="utf-8")
    save(second, **passing)
    assert compare()["selected"] == "v002"
    save(first, **passing)
    assert compare()["status"] == "tie" and compare()["selected"] is None
    save(second, scores=passing["scores"] | {"fit": 7}, decision="accept", revision="intro")
    assert compare()["selected"] == "v001"
    with pytest.raises(ValueError, match="重複"):
        compare(["v001", "v001"])
    with pytest.raises(ValueError, match="至少兩個"):
        compare(["v001"])
    (second/"audio/master.wav").write_bytes(b"changed")
    with pytest.raises(ValueError, match="母帶與匯出紀錄不符"):
        compare()


def test_picture_selection_never_invents_a_listening_review(tmp_path, score):
    from opusmith.project import compare_picture_mixes
    root = create_project(tmp_path/"song", "test", "brief")
    publish(root, score, request="A", sample_rate=22050, mp3=False)
    changed = score.model_copy(deep=True)
    changed.tracks[0].notes[0].pitch += 3
    publish(root, changed, request="B", sample_rate=22050, mp3=False)
    picture = tmp_path/"clip.mp4"
    picture.write_bytes(b"test picture identity")
    cues = [dict(start_sec=0, end_sec=.5), dict(start_sec=.5, end_sec=1, quiet=True)]
    result = compare_picture_mixes(root, ["v001", "v002"], picture=picture, cues=cues)
    assert result["subjective"] == "not_listened"
    assert result["selection"] == "technical_only" and result["picture_sha256"] == sha(picture)
    assert len(result["candidates"]) == 2
    assert not (root/"listening-reviews").exists()
    with pytest.raises(ValueError, match="連續"):
        compare_picture_mixes(root, ["v001", "v002"], picture=picture, cues=cues[1:])
    with pytest.raises(ValueError, match="未覆蓋"):
        compare_picture_mixes(root, ["v001", "v002"], picture=picture,
                              cues=[dict(start_sec=0, end_sec=1000)])

def test_picture_balance_is_opt_in_and_checks_the_render(tmp_path, score):
    from opusmith.project import compare_picture_mixes
    root = create_project(tmp_path/"song", "test", "brief")
    first = publish(root, score, request="A", sample_rate=22050, mp3=False)
    boosted = score.model_copy(deep=True)
    boosted.tracks[1].gain_db -= 15
    second = publish(root, boosted, request="B", sample_rate=22050, mp3=False)
    picture = tmp_path/"clip.mp4"
    picture.write_bytes(b"picture")
    cues = [dict(start_sec=0, end_sec=4)]

    def compare(limits):
        return compare_picture_mixes(root, ["v002", "v001"], picture=picture,
                                     cues=cues, stem_limits=limits, target_lufs=-14)

    assert not compare(None)["candidates"][0]["balance"]
    stats = json.loads((first/"audio/render.json").read_text(encoding="utf-8"))["tracks"]
    delta = stats[0]["rms_dbfs"]-stats[1]["rms_dbfs"]
    limits = {("lead", "bass"): (delta-2, delta+2)}
    result = compare(limits)
    assert result["selected"] == "v001"
    assert result["candidates"][0]["balance"][0]["excess_db"] > 10
    assert result["candidates"][1]["balance"][0]["excess_db"] == 0
    assert result["subjective"] == "not_listened"
    with pytest.raises(ValueError, match="範圍無效"):
        compare({("none", "bass"): (0, 1)})
    (second/"audio/render.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="分軌量測"):
        compare(limits)
