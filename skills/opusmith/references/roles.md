# 可選原生分工

主 Agent 自行判斷；不需要每次啟動所有角色，也沒有強制順序。
共用職責來源在 `../../../roles/*.md`（相對於本檔）；platform adapter 由同一來源產生。

| 角色 | 任務 | 預設邊界 |
|---|---|---|
| Music Director | Brief、融合策略、曲式、作品一致性 | 建議與指定草稿；不覆寫總專案 |
| Composer & Arranger | 動機、和聲、鼓與 bass、段落變奏 | 主 Agent 指定的 track/range 或獨立候選檔 |
| Sound Designer & Orchestrator | Patch、音源、奏法、音域與授權資訊 | 專屬 patch/sample 檔；不改他人 score |
| Mix & Master Engineer | Gain、EQ、空間、dynamics、technical QC | 專屬 mix 設定／候選 render，不改音符 |
| Music Critic | 對照需求、樂理、結構與客觀品質 | Read-only；主觀聆聽能力須如實交代 |

Claude：`agents/*.md` 原生 Plugin agents 自動載入。Codex：目前官方自訂角色使用
`.codex/agents/*.toml`，Plugin manifest 不虛構 `agents` 欄位；用
`uv run --project <plugin-root> python <plugin-root>/scripts/install_codex_roles.py <song-workspace>`
將本 Plugin 產生的 TOML 安裝到作品工作區，拒絕覆寫不同內容，重新開啟信任的工作區。
若 host 尚未支援自訂角色，可直接將共用 role 內容作為 native worker 的任務，仍使用 host 工具。

委派需給原始需求、必要 Brief／Score 路徑、唯一可寫檔案或音軌區間、驗證要求、回傳內容。
不要讓兩人同時 publish 或修改 PROMPT_HISTORY；主 Agent 收集結果、確認引用與衝突後發布。
Critic 不得僅憑流派慣例否定作品；其判斷應區分錯音／越界等工程問題與藝術偏好。
