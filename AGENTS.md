# Opusmith 開發規範

- Python 一律以 `uv run`、`uv add`、`uv sync` 執行與管理。
- 優先使用成熟套件；不建立 Agent Runtime、LLM 客戶端、Web API 或資料庫。
- 共用創作邏輯位於 `skills/opusmith/`；平台 adapters 只處理封裝與原生角色。
- 不將流派慣例、範例曲式或示範音符變成所有作品的硬性規則。
- 新增音訊功能須以真實非靜音音訊驗證。沒有聽覺評估時明確標記未聆聽。
- 報告必須根據實際專案及音訊量測產生，使用者文件預設繁體中文。
- 測試：`uv run pytest`；靜態檢查：`uv run ruff check .`。

