"""Copy an ambient project and rerender through its own locked runtime, offline."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from opusmith.project import sha

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = ROOT/"examples/projects/ambient"
    target = ROOT/".cache/portable-ambient"
    if target.exists():
        raise FileExistsError("portable test destination already exists; use a fresh checkout/cache")
    shutil.copytree(source, target)
    # Snapshot the final released helper implementation into the movable project.
    shutil.copytree(ROOT/"src/opusmith", target/"rebuild/src/opusmith", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    before = json.loads((target/"CURRENT.json").read_text())["path"]
    result = subprocess.run(["uv", "run", "--offline", "--no-dev", "--python", sys.executable,
                             "--project", str(target/"rebuild"), "python", str(target/"source.py"),
                             "--rerender", str(target)], cwd=target, env=os.environ.copy(),
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    if result.returncode:
        raise RuntimeError(result.stdout+result.stderr)
    after = json.loads((target/"CURRENT.json").read_text())["path"]
    unchanged = []
    for path in (target/before/"audio/stems").glob("*.flac"):
        assert sha(path) == sha(target/after/"audio/stems"/path.name)
        unchanged.append(path.name)
    assert sha(target/before/"audio/master.wav") == sha(target/after/"audio/master.wav")
    report = {"copied_project": "ambient", "offline": True,
              "uses_copied_runtime": True, "master_wav_sha256_identical": True,
              "identical_stems": unchanged, "model_platforms": "portable files; no model invoked",
              "stdout": result.stdout, "stderr": result.stderr}
    (ROOT/"docs/portable-smoke.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
