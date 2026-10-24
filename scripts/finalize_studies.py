"""Attach the final small portable runtime and a checksum inventory to each study."""

import json
from pathlib import Path
import shutil

from opusmith.project import sha

ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    for song in (ROOT/"examples/projects").iterdir():
        if not (song/"CURRENT.json").exists():
            continue
        runtime = song/"rebuild"
        shutil.copytree(ROOT/"src/opusmith", runtime/"src/opusmith", dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("pyproject.toml", "uv.lock", "LICENSE"):
            shutil.copyfile(ROOT/name, runtime/name)
        checksums = {p.relative_to(runtime).as_posix(): sha(p) for p in runtime.rglob("*")
                     if p.is_file() and not {"__pycache__", ".venv", ".cache"}.intersection(p.parts)
                     and p.name != "RUNTIME_SHA256.json"}
        (runtime/"RUNTIME_SHA256.json").write_text(json.dumps(checksums, indent=2), encoding="utf-8")
    print("Attached final source runtime to all six projects.")
