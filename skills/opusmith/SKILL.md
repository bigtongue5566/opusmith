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
