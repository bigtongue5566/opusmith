"""Exercise real host CLIs with isolated product config directories, without model calls."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]


def main():
    marketplace = ROOT/"dist/marketplace"
    package = marketplace/"plugins/opusmith"
    if not package.exists():
        raise SystemExit("Run scripts/build_release.py first")
    sandbox = ROOT/(".cache/platform-smoke-"+uuid.uuid4().hex[:8])
    sandbox.mkdir(parents=True, exist_ok=True)
    codex = shutil.which("codex")
    claude = shutil.which("claude") or str(ROOT/".cache/claude-validator/claude.exe")
    # These variables are used for their documented product-config purpose; the harness
    # never repurposes HOME or writes into the user's existing Codex/Claude configuration.
    codex_env = {**os.environ, "CODEX_HOME": str(sandbox/"codex")}
    claude_env = {**os.environ, "CLAUDE_CONFIG_DIR": str(sandbox/"claude"),
                  "DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    (sandbox/"codex").mkdir(exist_ok=True)
    results = []

    def run(platform, executable, arguments, env):
        try:
            process = subprocess.run([executable, *arguments], env=env, cwd=sandbox,
                                     capture_output=True, text=True, encoding="utf-8", errors="replace",
                                     timeout=60)
            result = {"platform": platform, "arguments": arguments, "exit_code": process.returncode,
                      "stdout": process.stdout[-12000:], "stderr": process.stderr[-3000:]}
        except (OSError, subprocess.TimeoutExpired) as exc:
            result = {"platform": platform, "arguments": arguments, "error": str(exc)}
        results.append(result)

    if codex:
        run("codex", codex, ["--version"], codex_env)
        run("codex", codex, ["plugin", "marketplace", "add", str(marketplace), "--json"], codex_env)
        run("codex", codex, ["plugin", "add", "opusmith@opusmith-local", "--json"], codex_env)
        run("codex", codex, ["plugin", "list", "--json"], codex_env)
    if Path(claude).is_file():
        run("claude", claude, ["--version"], claude_env)
        run("claude", claude, ["plugin", "validate", str(package/".claude-plugin/plugin.json")], claude_env)
        run("claude", claude, ["plugin", "marketplace", "add", str(marketplace)], claude_env)
        run("claude", claude, ["plugin", "install", "opusmith@opusmith-local", "--scope", "user", "--json"], claude_env)
        run("claude", claude, ["plugin", "list", "--json"], claude_env)
    installed = {}
    copied_runtime_checks = []
    for platform in ("codex", "claude"):
        installed[platform] = [str(p.relative_to(sandbox)) for p in (sandbox/platform).rglob("SKILL.md")
                               if "opusmith" in p.as_posix() and "/skills/opusmith/" in p.as_posix()]
        for relative in installed[platform]:
            installed_root = (sandbox/relative).parents[2]
            matches = (installed_root/"src/opusmith/synth.py").read_bytes() == (package/"src/opusmith/synth.py").read_bytes()
            vocal_matches = all((installed_root/p).read_bytes() == (package/p).read_bytes() for p in
                ("src/opusmith/vocals.py", "skills/opusmith/references/vocals/voicebanks.json",
                 "adapters/openutau/Program.cs"))
            copied_runtime_checks.append({"platform": platform, "source_matches_release": matches,
                                          "vocal_sources_match_release": vocal_matches})
            run(platform+"-runtime", shutil.which("uv"),
                ["run", "--offline", "--no-dev", "--python", sys.executable, "--project", str(installed_root),
                 "python", str(installed_root/"scripts/doctor.py")], os.environ.copy())
            run(platform+"-vocal-load", shutil.which("uv"),
                ["run", "--offline", "--no-dev", "--python", sys.executable,
                 "--project", str(installed_root), "python", "-c",
                 "from opusmith.vocals import load_ustx, validate_ustx; import sys; "
                 "print({'native_vocal_notes':len(validate_ustx(load_ustx(sys.argv[1])))} )",
                 str(ROOT/"examples/projects/seams-of-dawn/lead.ustx")], os.environ.copy())
    if installed["codex"]:
        installed_root = (sandbox/installed["codex"][0]).parents[2]
        run("codex-roles", shutil.which("uv"),
            ["run", "--offline", "--no-dev", "--python", sys.executable, "--project", str(installed_root), "python",
             str(installed_root/"scripts/install_codex_roles.py"), str(sandbox/"song-workspace")],
            os.environ.copy())
    payload = {"commands": results, "installed_skill_files": installed,
               "copied_runtime_checks": copied_runtime_checks,
               "model_invocations": 0,
               "limits": "CLI安裝與manifest/檔案驗證；未執行已登入模型的自然語言創作或原生角色委派。"}
    (ROOT/"docs/platform-smoke.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    failed = [r for r in results if r.get("exit_code") != 0]
    if failed or not all(installed.values()) or not all(
            r["source_matches_release"] and r["vocal_sources_match_release"] for r in copied_runtime_checks):
        raise RuntimeError("Platform smoke failed; inspect docs/platform-smoke.json")
    print(json.dumps({"commands_passed":len(results),"installed_platforms":list(installed),
                      "vocal_sources_match_release":True,"model_invocations":0},ensure_ascii=False))


if __name__ == "__main__":
    main()
