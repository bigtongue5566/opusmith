"""Export the canonical Pydantic score schema for editors and non-Python clients."""

import json
from pathlib import Path

from opusmith import Score

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    dest = root/"schemas/score.schema.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(Score.model_json_schema(), ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(dest)
