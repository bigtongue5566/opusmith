---
name: opusmith
description: Compose, arrange, synthesize, render, revise and analyze editable multitrack music projects with local Python tools. Use for original music production, MIDI edits, sound design and mixing; not for requests to call text-to-audio services.
---

# Opusmith

**Craft music, not just generate it.**

You are the music producer. The current Codex or Claude Code model writes the music
and lyrics. Write musical source code freely; helpers are optional correctness tools,
not a required compositional pipeline. Do not call another LLM, Text-to-MIDI or whole-song
Text-to-Audio model. For vocal requests, local OpenUtau traditional UTAU or DiffSinger
may render explicit lyrics, notes and expression; these are singing instruments, not
additional composing agents. Data stays local unless the user requests otherwise.

## Locate and run

The plugin root is two directories above this file and contains `pyproject.toml`.
Resolve its real absolute path from the loaded skill location; do not assume the
user's working directory is the plugin. Python always uses **uv**.

Install once: `uv sync --project "<plugin-root>" --locked`.
Run a project source: `uv run --project "<plugin-root>" python "<work>/source.py"`.
If the installed plugin is read-only, set `UV_PROJECT_ENVIRONMENT` to a writable
local cache outside the plugin before syncing. Do not write songs inside plugin caches.
For a copied song's self-contained runtime, use its `rebuild/` directory as the uv project.

Read [tools.md](references/tools.md) for executable Python examples, project layout,
renderer limits, import/edit operations and optional external renderers.

## 用途與曲風

先讀 [用途和音樂方向](references/directions.json)。從內容和使用者要求判斷主要用途，列出哪些聲音要讓位、何時能升高能量，再選曲風。兩個維度能任意搭配，例如直播聊天可用輕放克，遊戲探索可用 Lo-fi，史詩風可用於遊戲或預告。方向只是提示，允許自創與混搭。未指定用途時可省略，避免硬套最近使用的音色。將取捨寫入創作簡報和 Arrangement.intent。評估要符合使用情境，直播要試疊人聲，遊戲需要循環時要連播兩次檢查接點。做不到的項目須明列。

## Creative freedom

User requirements outrank genre conventions. Choose your own themes, harmonic language,
form, groove, instrumentation and algorithms. Develop actual phrases and contrasts;
avoid delivering an unvaried loop as a complete song unless that is what the user wants.
The supplied studies are examples of decisions, not a song generator or templates.
Do not interpret a typical tempo, scale or 8/16-bar practice as a correctness rule.

Load only references that affect the present work:

- Genre and hybrid decisions: [genres/index.md](references/genres/index.md), then the relevant family.
- Scales, harmony, voice leading, counterpoint: [theory.md](references/production/theory.md).
- Motifs, phrases, transformations and form: [composition.md](references/production/composition.md).
- Registers, layers, groove and playable parts: [arrangement.md](references/production/arrangement.md).
- Real patch recipes and synthesis: [sound-design.md](references/production/sound-design.md).
- Signal processing and master delivery: [mixing.md](references/production/mixing.md).
- Optional sample discovery and licensing: [assets.md](references/assets.md).
- Optional native specialists: [roles.md](references/roles.md).
- Singing, syllables, phonemes, tuning, USTX and voicebank terms: [vocals.md](references/vocals.md).

## Correctness constraints

Before rendering a commissioned work, preserve the **exact original user prompt** in
`ORIGINAL_PROMPT.txt`. Do not paraphrase it or overwrite it. Append subsequent requests
with timestamp, author, assumptions and corresponding version. Distinguish user-specified
settings from your inferences. Demo prompts must be labelled as agent-authored.

Write a Creative Brief before formal production. Include concept/mood/narrative, genre
fusion, tempo/key/meter/duration, melodic/harmonic/rhythmic ideas, instruments, structure,
energy, sound design and whether external assets are needed. You may change the plan;
record meaningful changes. Do not require approval of routine artistic choices.

Each completed song needs:

- Prompt/history and Brief, editable multitrack MIDI, score/settings and source code.
- Real non-silent Master WAV and MP3; aligned stems when feasible.
- Runtime/dependency and sound-source information sufficient to rerender locally.
- Composition and Quality reports in Traditional Chinese, based on the actual artifacts.
- `ASSET_CREDITS.md` when assets are used (helpers also produce it for all-synth songs).
- For singing: original lyrics, native `.ustx`, dry vocals and render/license receipts;
  preserve native pitch, phoneme overrides, expressions and unknown fields.

Use `create_project`, `snapshot_runtime` and `publish` where convenient. Versioned snapshots
must retain earlier prompts, source and settings. Never claim success from an empty WAV,
mock audio or MIDI alone. Do not pretend these helpers understand the natural-language brief.

## Revisions and continuity

Open the existing project's files, current score, asset ledger and version pointer.
Identify the requested track and half-open beat range. Preserve unrelated tracks,
expression and sections. `replace_region` refuses boundary-crossing notes so you can
decide explicitly whether to preserve, split or replace them. Record the exact request,
new version and meaningful musical changes; update the Brief if the plan changed.

The JSON score, SMF MIDI, PCM audio, relative asset paths and copied runtime are portable
between platforms. The conversation is not the project database. Do not regenerate a
whole song just to change one instrument or passage.

## Evaluate honestly

Separate engineering validity, prompt compliance, signal quality and subjective musical
quality. Inspect actual note/section inventories, transients, spectral overlap, loudness,
clipping, stereo/mono behavior and tails. Use listening when the environment supports it.
If you cannot hear audio, state **未進行主觀聽覺評估**. Neither a LUFS measurement nor a genre
label proves aesthetic quality. Do not assert orchestration, effects or theory absent
from the source. State known renderer/export limitations instead of silently discarding data.

External assets are optional. Search failure, missing credentials or no network must not
prevent music creation. Prefer verified CC0; verified CC BY requires attribution. Exclude
NC/ND/unknown by default. SA and other obligations require individual review. Search
metadata alone is not source/license verification.

Delegate only when useful through the host's native subagents. Give each specialist an
exclusive file/track/range or a read-only review task; the main producer owns integration,
prompt history and final publishing. Never build an agent runtime.

## 交付前試聽

依 CURRENT.json 找到本次匯出的 audio/master.wav，透過 Agent 能接收音訊的工具實際聽取。
短片或短曲完整聽完，長作分段檢查開頭、各段轉折、高潮與收尾，註明覆蓋範圍及聲道限制。
對照需求檢查重複感、音色是否刺耳、節奏與段落對比、遮蔽及尾音，提出具體時間與修法。
發現影響交付的問題時修訂並重聽，保留前一版。量測、播放指令、波形和先前版本的評語都無法證明本次已試聽。
無法接收音訊時保留待試聽狀態，提供試聽檔，不能編造紀錄或把 AI 評估寫成人工聆聽。

另存 UTF-8 JSON。master_sha256 填入本次完整檔案的 SHA256 小寫十六進位，
reviewer 填試聽者及 AI 或人工身分，method 填方式與限制，observations 是含 time 及 note 的物件陣列，
verdict 填整體判斷及剩餘問題。所有欄位必填。紀錄表示已評估，結論可以是不合格。

於 publish 完成並聽取後，在專案腳本中寫入紀錄，交付根目錄更新後的兩份報告。
版本快照保留匯出當下的狀態，後續試聽紀錄另存 listening-reviews/vNNN.json。

    import json
    from pathlib import Path
    from opusmith.project import record_listening_review
    record_listening_review(root, json.loads(Path("listening-review.json").read_text(encoding="utf-8")))

## 試作、退回與選版

替新影片配樂時，先取得已完成的無聲影片和依實際影格建立的時間表。依鏡頭、運動峰值、
字幕與停留點設計動機和節奏，保留片長與畫面。畫面改動後重新核對並配樂。若使用者要求
以既有音樂驅動畫面或僅製作音樂，遵循該需求。

當環境無法接收音訊且允許略過聆聽，仍要完成兩版。以實際成片的連續分鏡秒數建立 cues，
每項含 start_sec、end_sec，字幕密集段可加 quiet=true。使用下列技術選版，保留結果。

    from opusmith.project import compare_picture_mixes
    result = compare_picture_mixes(root, versions, picture=silent_video, cues=cues)

核對輸出畫面雜湊，使用 selected 指向的母帶混音並完整解碼。若沒有可用版本須重新製作。
報告標示「技術選版，未主觀試聽」。這條路徑不填聽感分數，不套用舊評語，也不把量測當作審美結論。
能聆聽時依下列流程選版。

製作新配樂或整首重做時，先依需求列出可聽見的判準和禁忌，再試作至少兩個有實質差異的版本。
改變配器、動機或節奏設計，不把換檔名、改音量當另一版。局部修改、指定只做一版或單純轉檔時遵守原範圍。
比較時對齊播放響度，記錄差異及方法。配樂需將各版套在同一畫面，另聽最終編碼後的混音。

實際聽完才填 scores。五項分別為 fit（場合及需求）、timbre（音色質感）、development（段落發展）、
clarity（混音清晰度）和 identity（辨識度）。各項 0 到 10 分，使用整數。5 分代表問題明顯，
7 分代表有具體缺點但不妨礙使用，9 分代表表現突出且有可指出的時間點。分數要有聽感依據。
decision 填 accept 或 revise。平均至少 8 分、每項至少 7 分且試聽者同意才可入選。
有任何妨礙需求的問題，即使高分也填 revise。未過門檻或主動退回時，revision 必須指出要改的段落和做法。

    from opusmith.project import compare_listening_reviews, record_listening_review
    for version, review in reviews.items():
        record_listening_review(root, review, version=version)
    result = compare_listening_reviews(root, list(reviews), rationale=comparison_notes)
    (root / "comparison.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

每次交付前重新核對。selected 才能依所選版本路徑交付，不能假設 CURRENT.json 就是優勝版。
tie 時針對需求重聽再判斷。revise 時依 revision 修訂，另存新版本，重新渲染、複聽、評分後再比較。
不可沿用舊分數或為通過而提高評分。若反覆試作後仍無合格版，交代不足並明確標示試作。
沒有試聽工具或使用舊版無分數紀錄時，保留未驗證狀態，不能宣稱通過。

### 畫面配樂的分軌平衡

先檢查短音、長音和力度變化。避免只用固定泛音長音冒充銅管、把鋸齒波改名為弦樂，
或在每個畫面重音上重疊底鼓、低音和噪聲。需要柔和起音時可試 chamber，需要顆粒清楚的
鍵盤聲可試 felt。兩者皆為合成音色。以實際母帶和分軌決定是否保留。

針對有共同分軌的兩版配樂，可在 compare_picture_mixes 傳入 stem_limits。
例如本次新聞短片的 stem_limits={("theme", "bed"): (-2, 5), ("kick", "bed"): (-12, 1)}。
鍵是兩個實際軌道 ID，值是整段效果處理後兩軌 RMS 差的目標 dB 範圍。按創作需求調整。
指定時，超出範圍的 dB 數會加到選版成本，目標響度 ±0.5 LU 內視為相等，留白段的
RMS 以其他段落的 62% 為比較基準。讀取 candidates 中的 balance 和 excess_db，
若兩版同樣失衡，先調整樂器、音長、力度或混音再重算。測量無法驗證美感。
未指定時沿用一般技術選版。可聆聽時，仍需核對成片音軌並依實際聽感修訂。

## 取樣與演奏

以 [Studio](references/studio.md) 的 grand、kit 使用內建 CC0 取樣。先單獨聽高音和伴奏，再逐軌靜音比較。檢查短音是否像提示聲、相近音域是否互相填滿、鼓是否被峰值限制壓得太薄。允許全曲沒有主奏。若前景持續過密，先移除對位、留下完整休止，重做音色後再決定音量。外部音源限使用者信任且有授權的本地音源庫，按專案保存來源與使用紀錄。

## 自由編曲與試作

需要修改某幾秒時，優先用 Studio 的 phrases 指定音軌和時間窗，保留父版本，對照局部音量、前後試聽片段與整體動態。字幕密集段可啟用 picture_mix 並填 reading_windows。檢查相似度、曲風與用途指標，平手必須記錄。無法聽取音訊時保留 not_listened。
使用 [Studio](references/studio.md) 時，先做短樂句試聽，再發展段落。新製作可設 production=true。依創作目的選用實錄弦群、雙波表、電子鼓與音色自動化。檢查編曲角色、分組處理、限幅與成片，避免只憑響度選版。既有作品未要求變動時保留原處理鏈。
使用 [Studio](references/studio.md) 建立自訂編曲，依片長和內容自行選擇節奏、配器、段落和音效。
使用 opusmith.studio 中的 Arrangement、audition、distinct。試作與正式母帶各自留存，對照量測修訂並檢查實際匯出。
手寫 Score 和本地資產工作流程仍可使用。受限資料輸入的 Studio 不接收檔案路徑或執行外部程式。
