# 平台規格與安裝驗證

查閱日期：2026-10-25（Asia/Taipei）。官方規格會更新，下列為本版採用的封裝。

| 層 | Codex | Claude Code |
|---|---|---|
| 主要 manifest | root `plugin.json` Agent Plugins schema；另附 `.codex-plugin/plugin.json` 相容 fallback | `.claude-plugin/plugin.json` |
| 共用指令 | `skills/<name>/SKILL.md` | 相同檔案；namespaced slash invocation |
| 自訂角色 | 專案 `.codex/agents/*.toml`，由 opt-in installer 複製 | Plugin `agents/*.md` 原生載入 |
| 角色邏輯 | 由 `roles/*.md` 產生 adapter | 同一來源，不維護第二套音樂邏輯 |
| 音樂 runtime | `uv` + 同一 Python package | 同一 package、JSON、SMF、音訊及歷史 |
| 人聲 | 共用 OpenUtau bridge／USTX／乾聲／收據；可選 .NET 10 | 同一實作與檔案，無另一套模型客戶端 |
| MCP/runtime | 無自訂 MCP、Web API、Agent Runtime | 同左 |

採用規格來自 [OpenAI Plugin packaging](https://developers.openai.com/plugins/build/plugins)、
[OpenAI Skills](https://developers.openai.com/plugins/build/skills)、
[Codex Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)、
[Claude Plugin manifest](https://code.claude.com/docs/en/plugins-reference)、
[Claude Subagents](https://code.claude.com/docs/en/sub-agents)、
[Claude Plugin creation](https://code.claude.com/docs/en/plugins/create)。

root portable manifest 與 compatibility overlay 同時存在時，OpenAI-specific inline extension 優先，
不將 overlay 與 inline settings 混合。Claude 的 `agents/` 不能假設 Codex Plugin 會直接執行；
因此另提供目前官方支持的 TOML 配置。Subagents 均繼承主 Agent 模型／權限，不建立模型路由器。

`scripts/build_release.py` 產生同一 Plugin ZIP 與可直接加入的本地 marketplace ZIP。
Marketplace 各自有原生 catalog，均指向 `./plugins/opusmith`；不需要符號連結。
Developer 測試透過專案內隔離設定目錄，不修改使用者的主要模型、全域 plugins 或權限。

實際 CLI、安裝結果與可驗證範圍記於 `docs/platform-smoke.json`（執行後產生）。
本次在隔離目錄實際驗證 Codex 0.164.0-alpha.11.1 與 Claude Code 2.1.310 的本地安裝；
兩邊 enabled、共用 Skill 檔案存在。Claude manifest 通過驗證，僅有非必要的 listing icon 提示。
CLI 安裝／manifest 驗證不等於已登入模型能自主完成任意音樂委託；
後者應在兩平台各用下列相同案例驗收：

1. 啟動新對話載入 Opusmith，以完全離線需求創作不同於示範的32小節作品。
2. 要求選擇性委派一個 native specialist，確認父 Agent 仍負責整合與歷史。
3. 將作品資料夾轉到另一平台，讀取 Score/history，僅改指定音軌8拍。
4. 比較無關軌 JSON、Stems hash、原始 prompt 與版本紀錄；檢查實際音訊。
5. 有聽覺能力時另做主觀評估；否則標示未聆聽。
