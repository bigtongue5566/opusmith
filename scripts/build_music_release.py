"""Package complete, editable music projects separately from the small plugin."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def build(root=ROOT):
    version = json.loads((root / "plugin.json").read_text(encoding="utf-8"))["version"]
    dest = root / "dist/music"
    dest.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for song in sorted((root / "examples/projects").iterdir()):
        current_file = song / "CURRENT.json"
        if not current_file.exists():
            continue
        current = json.loads(current_file.read_text(encoding="utf-8"))["path"]
        master = song / current / "audio/master.mp3"
        archive = dest / f"opusmith-project-{song.name}-{version}.zip"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
            for path in sorted(song.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    zipped.write(path, song.name + "/" + path.relative_to(song).as_posix())
        with ZipFile(archive) as zipped:
            if bad := zipped.testzip():
                raise ValueError(f"Corrupt archive member: {bad}")
        preview = dest / f"opusmith-{song.name}-{version}.mp3"
        shutil.copyfile(master, preview)
        for path in (archive, preview):
            with path.open("rb") as stream:
                hashes[path.name] = hashlib.file_digest(stream, "sha256").hexdigest()
        print(f"{song.name}: {archive.stat().st_size / 1024**2:.1f} MiB", flush=True)
    (dest / "MUSIC_SHA256SUMS.json").write_text(
        json.dumps(hashes, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    build()
