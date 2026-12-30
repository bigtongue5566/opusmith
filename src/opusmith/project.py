"""Local project provenance, immutable version snapshots and evidence-based reports."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

from .audio import render
from .midi import write_midi
from .model import Score, inside, json_write


def sha(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def now() -> str:
    return datetime.now(UTC).isoformat()


def create_project(root: Path, prompt: str, brief: str, *, source: Path | None = None,
                   author: str = "user") -> Path:
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    (root/"ORIGINAL_PROMPT.txt").write_bytes(prompt.encode("utf-8"))
    (root/"CREATIVE_BRIEF.md").write_text(brief, encoding="utf-8")
    (root/"versions").mkdir()
    (root/"assets").mkdir()
    json_write(root/"assets.json", [])
    json_write(root/"project.json", {"format_version": 1, "created_at": now(),
               "original_prompt_sha256": sha(root/"ORIGINAL_PROMPT.txt"),
               "prompt_author": author, "storage": "local"})
    if source:
        shutil.copyfile(source, root/"source.py")
    append_history(root, prompt, version=None, kind="original", author=author)
    return root


def verify_history(root: Path) -> list[dict]:
    metadata = json.loads((root/"project.json").read_text(encoding="utf-8"))
    if sha(root/"ORIGINAL_PROMPT.txt") != metadata["original_prompt_sha256"]:
        raise ValueError("original prompt was modified")
    events, previous = [], ""
    for line in (root/"PROMPT_HISTORY.jsonl").read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        digest = event.pop("sha256")
        canonical = json.dumps(event, ensure_ascii=False, sort_keys=True).encode()
        if event["previous_sha256"] != previous or hashlib.sha256(canonical).hexdigest() != digest:
            raise ValueError("history hash chain was modified")
        event["sha256"] = digest
        events.append(event)
        previous = digest
    if not events or events[0]["text"] != (root/"ORIGINAL_PROMPT.txt").read_bytes().decode("utf-8"):
        raise ValueError("history must begin with the exact original prompt")
    return events


def append_history(root: Path, text: str, *, version: str | None, kind: str = "revision",
                   author: str = "user", assumptions: list[str] | None = None):
    history = root/"PROMPT_HISTORY.jsonl"
    events = verify_history(root) if history.exists() else []
    event = {"time_utc": now(), "kind": kind, "author": author, "text": text,
             "version": version, "assumptions": assumptions or [],
             "previous_sha256": events[-1]["sha256"] if events else ""}
    canonical = json.dumps(event, ensure_ascii=False, sort_keys=True).encode()
    event["sha256"] = hashlib.sha256(canonical).hexdigest()
    with history.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, ensure_ascii=False)+"\n")


def _asset_check(root: Path, score: Score) -> list[dict]:
    from .assets import approved

    ledger = json.loads((root/"assets.json").read_text(encoding="utf-8"))
    for track in score.tracks:
        if track.vocal or track.patch.engine != "sample":
            continue
        file = inside(root, track.patch.sample)
        if not file.is_file():
            raise ValueError(f"missing sample: {track.patch.sample}")
        record = next((a for a in ledger if a["file"] == track.patch.sample), None)
        if record is None or not approved(record) or record["sha256"] != sha(file):
            raise ValueError(f"sample needs verified provenance/hash: {track.patch.sample}")
        if track.id not in record.get("used_by_tracks", []):
            raise ValueError(f"asset usage location missing: {track.id}")
    from .instruments import credits
    return ledger + list(credits(score))


def snapshot_runtime(root: Path, repository: Path):
    """Copy the small implementation + lock, never a venv or sample library."""
    dest = root/"rebuild"
    dest.mkdir(exist_ok=False)
    shutil.copytree(repository/"src", dest/"src", ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("pyproject.toml", "uv.lock"):
        shutil.copyfile(repository/name, dest/name)
    if (repository/"LICENSE").exists():
        shutil.copyfile(repository/"LICENSE", dest/"LICENSE")
    # Optional singing can be rebuilt without relying on the Agent conversation.
    for relative in ("adapters/openutau", "skills/opusmith/references/vocals"):
        if (repository/relative).is_dir():
            shutil.copytree(repository/relative, dest/relative,
                            ignore=shutil.ignore_patterns("bin", "obj", "__pycache__"))
    if (repository/"scripts/setup_vocals.py").is_file():
        (dest/"scripts").mkdir(exist_ok=True)
        shutil.copyfile(repository/"scripts/setup_vocals.py", dest/"scripts/setup_vocals.py")


def publish(root: Path, score: Score, *, request: str, author: str = "agent",
            assumptions: list[str] | None = None, sample_rate: int = 44100, mp3: bool = True,
            commercial_ready: bool = True) -> Path:
    """Versioned render. Failures leave a labelled failed version, never a success report."""
    root = Path(root)
    score = Score.model_validate(score.model_dump())
    verify_history(root)
    assets = _asset_check(root, score)
    from .vocals import verify_vocals
    vocals = verify_vocals(root, score, commercial=commercial_ready)
    lock = root/".publishing"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        used = [int(p.name[1:]) for p in (root/"versions").glob("v*")
                if p.is_dir() and p.name[1:].isdigit()]
        version = f"v{max(used, default=0)+1:03d}"
        out = root/"versions"/version
        out.mkdir(exist_ok=False)
        score.save(out/"score.json")
        shutil.copyfile(root/"CREATIVE_BRIEF.md", out/"CREATIVE_BRIEF.md")
        json_write(out/"assets.json", assets)
        if (root/"LYRICS.md").is_file():
            shutil.copyfile(root/"LYRICS.md", out/"LYRICS.md")
        if vocals:
            json_write(out/"vocals.json", vocals)
            for track in score.tracks:
                if track.vocal:
                    for relative in track.vocal.model_dump().values():
                        target = inside(out, relative)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(inside(root, relative), target)
                    phonemes = inside(root, track.vocal.receipt).parent/"phonemes.json"
                    if phonemes.exists():
                        shutil.copyfile(phonemes, inside(out, track.vocal.receipt).parent/phonemes.name)
                    record = next(v for v in vocals if v["track_id"] == track.id)
                    for name in record.get("support_files", {}):
                        relative = (Path(track.vocal.receipt).parent/name).as_posix()
                        target = inside(out, relative)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(inside(root, relative), target)
        for source_file in root.glob("*.py"):
            shutil.copyfile(source_file, out/source_file.name)
        if (root/"source").is_dir():
            shutil.copytree(root/"source", out/"source", ignore=shutil.ignore_patterns("__pycache__"))
        if (root/"rebuild").is_dir():
            # Freeze the implementation actually executing this render, not an older
            # copied runtime. Keep dependency locks and current sources beside the version.
            runtime = out/"rebuild"
            runtime.mkdir()
            for name in ("pyproject.toml", "uv.lock"):
                shutil.copyfile(root/"rebuild"/name, runtime/name)
            for name in ("scripts", "adapters", "skills"):
                if (root/"rebuild"/name).is_dir():
                    shutil.copytree(root/"rebuild"/name, runtime/name,
                                    ignore=shutil.ignore_patterns("bin", "obj", "__pycache__"))
            shutil.copytree(Path(__file__).resolve().parent, runtime/"src/opusmith",
                            ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(runtime/"src", root/"rebuild/src", dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__"))
        append_history(root, request, version=version, author=author, assumptions=assumptions)
        try:
            write_midi(score, out/"multitrack.mid")
            result = render(score, root, out/"audio", sample_rate=sample_rate, mp3=mp3)
            from .assets import write_credits

            write_credits(out/"ASSET_CREDITS.md", assets)
            if vocals:
                with (out/"ASSET_CREDITS.md").open("a", encoding="utf-8") as credits:
                    credits.write("\n## 合成歌聲\n\n")
                    for v in vocals:
                        credits.write(f"- {v['track_id']}：{v['license']['credit']}；"
                                      f"[使用條款]({v['license']['terms_url']})。\n")
                        if v.get("evaluation_only"):
                            credits.write("  本作品僅供非商業技術評估；尚未核准整條歌聲鏈的商業用途。\n")
            _reports(score, result, out, verify_history(root), assets)
            files = {p.relative_to(out).as_posix(): sha(p) for p in out.rglob("*") if p.is_file()}
            json_write(out/"version.json", {"status": "complete", "time_utc": now(), "sha256": files,
                                          "commercial_ready": commercial_ready})
        except Exception as exc:
            json_write(out/"version.json", {"status": "failed", "error": str(exc), "time_utc": now()})
            raise
        # Current pointers are written only after all required artifacts are complete.
        score.save(root/"score.json")
        json_write(root/"CURRENT.json", {"version": version, "path": f"versions/{version}"})
        for name in ("COMPOSITION_REPORT.md", "QUALITY_REPORT.md", "ASSET_CREDITS.md"):
            shutil.copyfile(out/name, root/name)
        return out
    finally:
        lock.unlink(missing_ok=True)


def _validate_listening(review: dict, digest: str) -> None:
    if not isinstance(review, dict) or review.get("master_sha256") != digest:
        raise ValueError("試聽紀錄與本次檔案的 SHA256 不符")

    def complete(obj, fields):
        return isinstance(obj, dict) and all(
            isinstance(obj.get(k), str) and obj[k].strip() for k in fields
        )

    notes = review.get("observations")
    if (not complete(review, ("reviewer", "method", "verdict")) or not isinstance(notes, list)
            or not notes or not all(complete(note, ("time", "note")) for note in notes)):
        raise ValueError("需要試聽者、方法、具體時間與聽感、結論")


LISTENING_CRITERIA = {
    "fit": "需求契合", "timbre": "音色質感", "development": "段落發展",
    "clarity": "混音清晰度", "identity": "辨識度",
}


def _assessment(review: dict) -> dict:
    """Evaluate listener-supplied ratings. Never infer musical quality from signal analysis."""
    if "scores" not in review and "decision" not in review:
        return {"status": "unscored", "average": None}
    scores = review.get("scores")
    if (not isinstance(scores, dict) or scores.keys() != LISTENING_CRITERIA.keys()
            or any(type(n) is not int or not 0 <= n <= 10 for n in scores.values())):
        raise ValueError("五項試聽分數須為 0 到 10 的整數")
    if review.get("decision") not in ("accept", "revise"):
        raise ValueError("試聽決定須為 accept 或 revise")
    average = sum(scores.values()) / len(scores)
    eligible = average >= 8 and min(scores.values()) >= 7 and review["decision"] == "accept"
    if not eligible and (not isinstance(review.get("revision"), str) or not review["revision"].strip()):
        raise ValueError("未達門檻或要求重做時需提供修訂建議")
    return {"status": "eligible" if eligible else "revise", "average": average}


def _master(root: Path, version: str):
    if not isinstance(version, str) or not version.startswith("v") or not version[1:].isdigit():
        raise ValueError("無效的版本資訊")
    out = inside(root, f"versions/{version}")
    manifest = json.loads((out / "version.json").read_text(encoding="utf-8"))
    digest = sha(out / "audio/master.wav")
    if manifest["status"] != "complete" or manifest["sha256"]["audio/master.wav"] != digest:
        raise ValueError("母帶與匯出紀錄不符")
    return out, manifest, digest


def compare_listening_reviews(root: Path, versions: list[str], *, rationale: str) -> dict:
    """Recheck each candidate against its WAV and select only an eligible, scored take."""
    root = Path(root)
    if not isinstance(versions, (list, tuple)) or len(versions) < 2:
        raise ValueError("請提供至少兩個不同版本")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("請記錄音量對齊方式及試聽比較理由")
    rows = []
    seen = set()
    for version in versions:
        _, _, digest = _master(root, version)
        if digest in seen:
            raise ValueError("不可重複計入同一份母帶")
        seen.add(digest)
        path = inside(root, f"listening-reviews/{version}.json")
        if not path.is_file():
            raise ValueError(f"{version} 尚未試聽")
        review = json.loads(path.read_text(encoding="utf-8"))
        _validate_listening(review, digest)
        assessment = _assessment(review)
        if assessment["status"] == "unscored":
            raise ValueError(f"{version} 尚未評分")
        rows.append({"version": version, "master_sha256": digest, "scores": review["scores"],
                     "verdict": review["verdict"], "revision": review.get("revision"), **assessment})
    viable = [row for row in rows if row["status"] == "eligible"]
    best = max((row["average"] for row in viable), default=None)
    leaders = [row["version"] for row in viable if row["average"] == best]
    return {"status": "selected" if len(leaders) == 1 else "tie" if leaders else "revise",
            "selected": leaders[0] if len(leaders) == 1 else None,
            "rationale": rationale, "candidates": rows}


def _picture_balance(out, manifest, limits):
    """Use the verified, post-effects stem measurements. Limits are supplied by the brief."""
    import math

    if not limits:
        return [], 0.0
    rendered = out / "audio/render.json"
    if sha(rendered) != manifest["sha256"]["audio/render.json"]:
        raise ValueError("分軌量測與匯出紀錄不符")
    levels = {t["id"]: t["rms_dbfs"] for t in
              json.loads(rendered.read_text(encoding="utf-8"))["tracks"]}
    checks = []
    for (foreground, reference), (low, high) in limits.items():
        if (foreground == reference or not math.isfinite(low) or not math.isfinite(high)
                or low > high or foreground not in levels or reference not in levels):
            raise ValueError("分軌名稱或平衡範圍無效")
        a, b = levels[foreground], levels[reference]
        if any(v is None or not math.isfinite(v) or v <= -100 for v in (a, b)):
            raise ValueError("分軌沒有可比較的訊號")
        delta = a - b
        checks.append(dict(track=foreground, reference=reference, delta_db=delta,
                           range_db=[low, high], excess_db=max(0., low-delta, delta-high)))
    return checks, sum(c["excess_db"] for c in checks)


def compare_picture_mixes(root: Path, versions: list[str], *, picture: Path, cues: list[dict],
                          target_lufs: float = -18, stem_limits: dict | None = None,
                          studio: bool = False, preferred: str | None = None) -> dict:
    """Technical selection for a locked picture when listening is unavailable."""
    import math
    import soundfile as sf
    import numpy as np

    root = Path(root)
    if len(versions) < 2 or not cues or not math.isfinite(target_lufs):
        raise ValueError("需要至少兩版、畫面時間軸與目標響度")
    start = 0.0
    for cue in cues:
        end = cue["end_sec"]
        if cue["start_sec"] != start or not math.isfinite(end) or end <= start:
            raise ValueError("鏡頭時間必須從零開始且連續")
        start = end
    candidates, seen = [], set()
    for version in versions:
        out, manifest, digest = _master(root, version)
        if digest in seen:
            raise ValueError("比較需要不同的母帶")
        seen.add(digest)
        with sf.SoundFile(out / "audio/master.wav") as handle:
            rate = handle.samplerate
            if len(handle) < round(start * rate):
                raise ValueError("母帶未覆蓋畫面")
            audio = handle.read(round(start * rate), always_2d=True)
        from .audio import analyze
        metrics = analyze(audio, rate)
        levels = [float(np.sqrt(np.mean(audio[round(c["start_sec"]*rate):
                                               round(c["end_sec"]*rate)]**2))) for c in cues]
        dialogue = [v for c, v in zip(cues, levels) if c.get("quiet")]
        action = [v for c, v in zip(cues, levels) if not c.get("quiet")]
        loudness = metrics["integrated_lufs"]
        passed = (metrics["finite"] and metrics["non_silent"] and not metrics["clipped_samples"]
                  and metrics["estimated_true_peak_dbfs"] <= -.9 and min(levels) > .003
                  and loudness is not None and abs(loudness - target_lufs) <= 8)
        balance, penalty = _picture_balance(out, manifest, stem_limits)
        cost = None
        if passed:
            error = abs(loudness - target_lufs)
            cost = max(0., error-.5) + penalty if stem_limits else error
            if dialogue and action:
                ratio = float(np.mean(dialogue) / np.mean(action))
                # A quiet scene needs continuity. Do not reward dropping to near silence.
                cost += 3 * (abs(.62-ratio) if stem_limits else ratio)
        review = None
        if studio:
            from .studio import inspect_mix
            for name in ("audio/render.json", "score.json"):
                if sha(out/name) != manifest["sha256"][name]:
                    raise ValueError("studio evidence changed")
            score = Score.load(out/"score.json")
            stats = json.loads((out/"audio/render.json").read_text(encoding="utf-8"))
            review = inspect_mix(score, out/"audio/master.wav", stats, cues)
            if passed:
                cost = max(0., abs(loudness-target_lufs)-.5) + penalty + review["penalty"]
        preference = review["editorial"]["cost"] if review else 0.
        candidates.append(dict(version=version, master_sha256=digest, lufs=loudness, studio=review,
                               preference_cost=preference,
                               total_cost=round(cost+preference, 6) if passed else None,
                               section_rms=levels, balance=balance, cost=cost, technical_passed=bool(passed)))
    usable = [c for c in candidates if c["technical_passed"]]
    best = min((c["total_cost"] for c in usable), default=None)
    tied = [c for c in usable if c["total_cost"] == best]
    chosen = None
    reason = "no_eligible_master"
    if tied:
        chosen = min(tied, key=lambda c: (c["version"] != preferred, c["master_sha256"]))["version"]
        reason = ("lowest_cost" if len(tied) == 1 else
                  "preferred_tie" if chosen == preferred else "master_hash_tie")
    return dict(selected=chosen, candidates=candidates, picture_sha256=sha(Path(picture)),
                tied=sorted(c["version"] for c in tied) if len(tied) > 1 else [], reason=reason,
                cues=cues, subjective="not_listened", selection="technical_only")


def record_listening_review(root: Path, review: dict, *, version: str | None = None) -> Path:
    """Record an observed listening session without modifying the published snapshot."""
    root = Path(root)
    lock = root / ".publishing"
    with lock.open("x", encoding="utf-8"):
        pass
    try:
        current = json.loads((root / "CURRENT.json").read_text(encoding="utf-8"))
        if current["path"] != f"versions/{current['version']}":
            raise ValueError("無效的版本資訊")
        if version is None:
            version = current["version"]
        out, manifest, digest = _master(root, version)
        _validate_listening(review, digest)
        assessment = _assessment(review)
        lines = [f"試聽者：{review['reviewer']}。{review['method']}", ""]
        if assessment["status"] == "unscored":
            lines.extend(["已試聽，尚未評分。", ""])
        else:
            state = "可參與選版" if assessment["status"] == "eligible" else "退回重做"
            lines.extend(["、".join(f"{name} {review['scores'][key]}" for key, name
                                   in LISTENING_CRITERIA.items()),
                          f"平均 {assessment['average']:.1f}/10，{state}。", ""])
            if assessment["status"] == "revise":
                lines.extend([f"修訂建議：{review['revision']}", ""])
        lines.extend(f"- {item['time']}　{item['note']}" for item in review["observations"])
        lines.extend(["", review["verdict"], "", f"母帶 SHA256：{digest}", ""])
        rendered = out / "audio/render.json"
        if sha(rendered) != manifest["sha256"]["audio/render.json"]:
            raise ValueError("音訊量測與匯出紀錄不符")
        pending = json.loads(rendered.read_text(encoding="utf-8"))["master"]["subjective_listening"]
        reports = {}
        for name in ("QUALITY_REPORT.md", "COMPOSITION_REPORT.md"):
            if sha(out / name) != manifest["sha256"][name]:
                raise ValueError("報告與匯出紀錄不符")
            text = (out / name).read_text(encoding="utf-8")
            # Only replace the final status line. Prompt history may contain the same text.
            before, marker, after = text.rpartition(f"\n{pending}\n")
            if not marker:
                raise ValueError("找不到報告中的試聽欄位")
            if name == "QUALITY_REPORT.md":
                before = before.replace('"subjective_listening":', '"subjective_listening_at_export":')
            elif before.endswith("## 未完成／評估限制\n"):
                before = before.removesuffix("## 未完成／評估限制\n") + "## 試聽與評估限制\n"
            reports[name] = "\n".join([before, *lines, after])
        path = inside(root, f"listening-reviews/{version}.json")
        path.parent.mkdir(exist_ok=True)
        json_write(path, review)
        if version == current["version"]:
            for name, text in reports.items():
                (root / name).write_text(text, encoding="utf-8")
        return path
    finally:
        lock.unlink(missing_ok=True)


def _reports(score: Score, result: dict, out: Path, history: list[dict], assets: list[dict]):
    master = result["master"]
    content = [f"# {score.title} — 作品構成報告", "",
               f"音樂時間 {score.seconds:.3f} 秒；含尾音 WAV {master['duration_seconds']:.3f} 秒。",
               f"{score.bpm:g} BPM；調性標籤：{score.key}（創作者標註，非自動判定）；"
               f"{score.meter[0]}/{score.meter[1]} 拍。", "",
               f"風格標籤：{', '.join(score.genres)}（創作意圖，非分類器驗證）。", "",
               "## 實際段落", "", "| 段落 | 起訖秒 | 音軌（有音符起點） |", "|---|---|---|"]
    for section in score.sections:
        tracks = [t.name for t in score.tracks if any(section.start <= n.start < section.end
                                                      for n in t.notes)]
        content.append(f"| {section.name} | {section.start*60/score.bpm:.2f}–"
                       f"{section.end*60/score.bpm:.2f} | {', '.join(tracks)} |")
    content += ["", "## 音符、音源與處理", ""]
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    for t in score.tracks:
        pitches = [n.pitch for n in t.notes]
        pcs = sorted(set(n % 12 for n in pitches))
        prefix = ", ".join(f"{n.start:g}:{n.pitch}/{n.duration:g}" for n in t.notes[:12])
        content += [f"### {t.name} ({t.id})", "",
                    f"{len(t.notes)} 個音符；音域 MIDI {min(pitches) if pitches else '—'}–"
                    f"{max(pitches) if pitches else '—'}；音高類別 {', '.join(names[n] for n in pcs)}。",
                    f"前 12 個實際音符（拍:音高/長度）：{prefix}",
                    f"音源 `{'OpenUtau' if t.vocal else t.patch.engine}`；可重現參數：", "```json",
                    json.dumps(t.vocal.model_dump() if t.vocal else t.patch.model_dump(exclude={"wavetable"}), ensure_ascii=False), "```",
                    f"增益 {t.gain_db:g} dB，Pan {t.pan:g}；{len(t.controls)} CC、"
                    f"{len(t.bends)} Pitch Bend、{len(t.automation)} Automation lanes。",
                    f"實際 DSP 設定：`{json.dumps(t.effects.model_dump(), ensure_ascii=False)}`", ""]
    content += ["## 創作決策與版本", "",
                "以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。", ""]
    content += [f"- {d}" for d in score.decisions]
    content += ["", f"外部／本地素材紀錄 {len(assets)} 筆；詳 ASSET_CREDITS.md。", "",
                "母帶："+result["mastering"]["method"],
                f"實際母帶增益 {result['mastering']['gain_db']:.2f} dB；"
                f"LUFS 目標達成：{result['mastering']['target_attained']}。", "",
                "Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，"
                "Master 另依 render.json 記載的處理鏈及增益製作。", "",
                "音源由 score.json 記載；附有 vocal 的音軌使用本地 OpenUtau 歌聲渲染，"
                "其聲庫、引擎、授權與原始乾聲詳 vocals.json 及對應 receipt.json。"
                "其餘音軌使用本地合成或已核對素材。未呼叫外部作曲／音訊生成服務。", ""]
    content += [f"- {e['time_utc']} · {e['version'] or '初始化'} · {e['author']} · {e['text']}"
                for e in history]
    content += ["", "## 未完成／評估限制", "", master["subjective_listening"],
                "未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。"]
    if (out/"vocals.json").exists():
        vocal_records = json.loads((out/"vocals.json").read_text(encoding="utf-8"))
        if any(v.get("evaluation_only") for v in vocal_records):
            content += ["", "**此版本僅供非商業技術評估，歌聲整條商業授權鏈尚未核准。**"]
    (out/"COMPOSITION_REPORT.md").write_text("\n".join(content)+"\n", encoding="utf-8")
    quality = ["# 品質報告", "", "## 工程正確性", "",
               "Score 已通過範圍／段落／引用驗證；MIDI、真實 WAV、Stems 與版本快照已產生。",
               f"WAV 非靜音：{master['non_silent']}；有限數值：{master['finite']}；"
               f"削波樣本：{master['clipped_samples']}。", "", "## 使用者需求符合度", "",
               "未由訊號分析器判定。請逐項對照 ORIGINAL_PROMPT.txt 與 Prompt History。", "",
               "## 音訊技術量測", "", "```json", json.dumps(master, ensure_ascii=False, indent=2),
               "```", "", "4 倍過取樣峰值為估計值，非認證 true-peak meter；MP3 有損編碼可能增加峰值。",
               "", "## 主觀音樂品質", "", master["subjective_listening"]]
    (out/"QUALITY_REPORT.md").write_text("\n".join(quality)+"\n", encoding="utf-8")
