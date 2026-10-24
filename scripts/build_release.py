"""Build small installable plugins and separate music artifacts; no venv/sample bundles."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = ["plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json",
           "skills", "src", "roles", "agents", "adapters", "scripts", "tests",
           "pyproject.toml", "uv.lock", "README.md", "LICENSE", "docs", "schemas", "examples/compose.py",
           "examples/external_texture.py", "examples/reviewed-rain.json",
           "examples/vocal_song.py", "examples/vocal_study.py"]


def files(root):
    for item in INCLUDE:
        path = root/item
        if not path.exists():
            raise FileNotFoundError(path)
        for file in ([path] if path.is_file() else sorted(path.rglob("*"))):
            if (file.is_file() and not {"__pycache__", "obj", "bin"}.intersection(file.parts)
                    and file.suffix != ".pyc"):
                yield file


def build(root=ROOT):
    version = json.loads((root/"plugin.json").read_text(encoding="utf-8"))["version"]
    dest = root/"dist"
    dest.mkdir(exist_ok=True)
    archive = dest/f"opusmith-{version}.zip"
    marketplace = dest/"marketplace"
    package = marketplace/"plugins/opusmith"
    package.mkdir(parents=True, exist_ok=True)
    selected = list(files(root))
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
        for file in selected:
            rel = file.relative_to(root)
            zipped.write(file, "opusmith/"+rel.as_posix())
            target = package/rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, target)
    catalogs = {
        ".agents/plugins/marketplace.json": {
            "name": "opusmith-local", "interface": {"displayName": "Opusmith Local"},
            "plugins": [{"name": "opusmith", "source": {"source": "local", "path": "./plugins/opusmith"},
                         "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                         "category": "Productivity"}]},
        ".claude-plugin/marketplace.json": {
            "name": "opusmith-local", "owner": {"name": "Opusmith contributors"},
            "plugins": [{"name": "opusmith", "source": "./plugins/opusmith"}]}}
    for relative, catalog in catalogs.items():
        target = marketplace/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    catalog_zip = dest/f"opusmith-marketplace-{version}.zip"
    with ZipFile(catalog_zip, "w", compression=ZIP_DEFLATED) as zipped:
        for file in sorted(marketplace.rglob("*")):
            if file.is_file() and "__pycache__" not in file.parts:
                zipped.write(file, "opusmith-marketplace/"+file.relative_to(marketplace).as_posix())
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (archive, catalog_zip)}
    (dest/"SHA256SUMS.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8")
    print(json.dumps({"plugin": str(archive), "marketplace": str(catalog_zip), "sha256": hashes}, indent=2))


if __name__ == "__main__":
    build()
