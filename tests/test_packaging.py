import importlib.util
import json
from pathlib import Path
import re
import tomllib

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_manifests_share_identity_and_resolve_skills():
    manifests = [json.loads((ROOT/p).read_text(encoding="utf-8")) for p in
                 ["plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"]]
    assert {m["name"] for m in manifests} == {"opusmith"}
    assert len({m["version"] for m in manifests}) == 1
    assert manifests[1]["skills"] == "./skills/"
    for skill in (ROOT/"skills").glob("*/SKILL.md"):
        _, header, body = skill.read_text(encoding="utf-8").split("---", 2)
        meta = yaml.safe_load(header)
        assert meta["name"] == skill.parent.name and meta["description"]
        for rel in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", body):
            if not rel.startswith("https://"):
                assert (skill.parent/rel).exists(), rel


def test_native_adapters_derive_from_same_roles():
    for source in (ROOT/"roles").glob("*.md"):
        _, header, body = source.read_text(encoding="utf-8").split("---", 2)
        meta = yaml.safe_load(header)
        codex = tomllib.loads((ROOT/"adapters/codex/agents"/(source.stem+".toml")).read_text(encoding="utf-8"))
        claude = (ROOT/"agents"/source.name).read_text(encoding="utf-8")
        assert codex["developer_instructions"].strip() == body.strip()
        assert claude.split("---", 2)[2].strip() == body.strip()
        assert codex["description"] == meta["description"]
        assert "model" not in codex  # Use the current host model; no extra model dependency.


def test_role_installer_is_idempotent_and_never_overwrites(tmp_path):
    spec = importlib.util.spec_from_file_location("installer", ROOT/"scripts/install_codex_roles.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    dest = module.install(ROOT, tmp_path)
    assert module.install(ROOT, tmp_path) == dest
    assert len(list(dest.glob("*.toml"))) == 5
    path = next(dest.glob("*.toml"))
    path.write_text("custom user content", encoding="utf-8")
    import pytest
    with pytest.raises(FileExistsError):
        module.install(ROOT, tmp_path)
    assert path.read_text() == "custom user content"
