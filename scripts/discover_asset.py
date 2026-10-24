"""Read-only Openverse candidate discovery; candidates remain pending until reviewed."""

import argparse
import json
from pathlib import Path

from opusmith.assets import Openverse, candidate_record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--cache", type=Path, default=Path(".cache/openverse"))
    parser.add_argument("--output", type=Path, default=Path(".cache/asset-candidates.json"))
    args = parser.parse_args()
    with Openverse(args.cache) as api:
        result = api.search(args.query, page_size=5)
    candidates = [candidate_record(r) for r in result["results"]]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(candidates, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(candidates, ensure_ascii=False, indent=2))
