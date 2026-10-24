"""Generate native adapters from shared role texts; no duplicated creative logic."""

from pathlib import Path
import json
import yaml

ROOT = Path(__file__).resolve().parents[1]


def generate(root=ROOT):
    for path in sorted((root/"roles").glob("*.md")):
        _, header, body = path.read_text(encoding="utf-8").split("---", 2)
        meta = yaml.safe_load(header)
        body = body.strip()+"\n"
        claude = root/"agents"/path.name
        claude.parent.mkdir(parents=True, exist_ok=True)
        claude.write_text("---\n"+yaml.safe_dump(meta, sort_keys=False)+"---\n\n"+body,
                          encoding="utf-8")
        codex = root/"adapters/codex/agents"/(path.stem+".toml")
        codex.parent.mkdir(parents=True, exist_ok=True)
        # JSON quoted basic strings are also valid TOML strings for these inputs.
        codex.write_text(f'name = {json.dumps("opusmith_"+meta["name"].replace("-", "_"))}\n'
                         f'description = {json.dumps(meta["description"])}\n'
                         f'developer_instructions = {json.dumps(body)}\n', encoding="utf-8")


if __name__ == "__main__":
    generate()
