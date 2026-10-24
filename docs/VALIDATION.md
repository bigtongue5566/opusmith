# 驗收與測試邊界

所有 Python 以 uv 執行，依賴由 `uv.lock` 鎖定。
本次自動測試：**66 passed**；Ruff 與兩個 Skill 的 quick_validate 均通過。
`uv run pytest -q` 驗證音樂／工程不變量；`uv run ruff check .` 靜態檢查。
`uv run scripts/doctor.py` 實際 MIDI + WAV/MP3 生產；不使用 mock audio。

測試包含：每種 synth engine 非靜音與可重現、實際 A4 基頻、MIDI 音符／時間／表情回讀、
不支援的 tempo 語意拒絕、局部修改保留其餘欄位與 stem hash、同起點 stems 重建 premaster、
PCM clipping／估計 true peak／NaN、失敗渲染不更新目前版本、提示詞逐字與歷史竄改偵測、
真實 sample pitch/time processing、Openverse cache／429、NC/ND/未知授權拒絕、SSRF／redirect／
大小／偽裝 HTML 拒絕、授權或 hash 不符阻止發行、原生角色 adapter 與無覆寫 installer。

HTTP 單元測試使用 mock transport 來測試錯誤條件，不聲稱它們證明真實網路可用。
另外已實際呼叫 Openverse、打開 Freesound 原頁及 CC0 deed、下載 HQ MP3 預覽、
裁切／降調／時間伸縮後渲染 rain-garden，將來源與品質限制保存在作品帳本。
五首純合成作品以 `uv run --offline` 完成，無網路資產依賴。

每首作品的 `QUALITY_REPORT.md` 區分工程正確性、需求符合度、訊號技術品質與主觀音樂品質。
`COMPOSITION_REPORT.md` 的段落、樂器、音符統計與 DSP 直接讀取本次 Score；
風格、調性與創作理念明確標示為創作者標註，不冒充自動辨識的結論。
本環境未進行主觀聽覺評估，無「已聽起來專業／無瑕」等宣稱。

原生安裝驗證結果另記 `platform-smoke.json`；沒有呼叫第二個生成模型做驗收。
實測 CLI：Codex 0.164.0-alpha.11.1、Claude Code 2.1.310；兩平台均實際安裝並列為 enabled。
此外分別以兩邊安裝快取中的實際副本離線執行 Doctor，兩者均完成真實 MIDI/WAV/MP3 生產；
安裝副本的 synth 來源與發行包一致，Codex 角色 installer 也已從安裝副本執行成功。
目前六首作品通過實際 MIDI 回讀、PCM／峰值與 stems 重建檢查；
混合曲兩小節修改後八條無關 Stems 的 SHA-256 相同。
Ambient 複製至不同目錄後，使用隨附 runtime 與 lock 離線重渲染，Master WAV 與五條 Stems
SHA-256 完全相同，見 `portable-smoke.json`。這是檔案／runtime 可移植性，不冒充模型現場測試。
已登入 Codex 與 Claude 的自然語言自主創作與委派現場驗收，依 `COMPATIBILITY.md` 的案例補做；
不把 schema／安裝／單元測試冒充所有產品能力已獲證明。

`scripts/validate_examples.py` 重新讀取實際 MIDI/PCM、版本 hash、素材與歷史，產生
`examples-validation.json` 與作品索引。其結果是技術證據，不是美學評分。
