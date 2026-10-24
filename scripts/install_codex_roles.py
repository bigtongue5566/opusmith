"""Install native project roles without changing global settings or replacing user files."""

import argparse
from pathlib import Path


def install(plugin: Path, workspace: Path):
    sources = sorted((plugin/"adapters/codex/agents").glob("*.toml"))
    if len(sources) != 5:
        raise ValueError("missing generated native roles")
    dest = workspace.resolve()/".codex/agents"
    dest.mkdir(parents=True, exist_ok=True)
    # Check the entire set before writing any new file.
    for source in sources:
        target = dest/("opusmith-"+source.name)
        if target.exists() and target.read_bytes() != source.read_bytes():
            raise FileExistsError(f"refusing to overwrite modified role: {target}")
    for source in sources:
        target = dest/("opusmith-"+source.name)
        if not target.exists():
            target.write_bytes(source.read_bytes())
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    print(install(Path(__file__).resolve().parents[1], args.workspace))
