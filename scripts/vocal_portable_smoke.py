"""Move a vocal project and use only its copied runtime/frozen audio, offline."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from opusmith.project import sha

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = ROOT/"examples/projects/seams-of-dawn"
    with tempfile.TemporaryDirectory(prefix="vocal-portable-", dir=ROOT/".cache") as folder:
        target = Path(folder)/"song"
        shutil.copytree(source, target, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
        before = json.loads((target/"CURRENT.json").read_text())["path"]
        code = ("from pathlib import Path; import sys; from opusmith import Score; "
                "from opusmith.project import publish; root=Path(sys.argv[1]); "
                "publish(root,Score.load(root/'score.json'),request='離線搬移重建驗證',author='agent-validation')")
        result = subprocess.run(["uv", "run", "--offline", "--no-dev", "--python", sys.executable,
            "--project", str(target/"rebuild"), "python", "-c", code, str(target)], cwd=target,
            env=os.environ.copy(), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=600)
        if result.returncode:
            raise RuntimeError(result.stdout+result.stderr)
        after = json.loads((target/"CURRENT.json").read_text())["path"]
        identical = {p.name: sha(p) == sha(target/after/"audio/stems"/p.name)
                     for p in (target/before/"audio/stems").glob("*.flac")}
        master = sha(target/before/"audio/master.wav") == sha(target/after/"audio/master.wav")
        assert all(identical.values()) and master
        report = {"project": source.name, "offline": True, "uses_copied_runtime": True,
            "requires_vocal_engine_for_frozen_mix": False, "master_wav_identical": master,
            "identical_stems": identical, "model_invocations": 0,
            "scope": "檔案與凍結音訊可移植性；不冒充兩平台已登入模型現場創作驗收。",
            "stdout": result.stdout, "stderr": result.stderr}
        (ROOT/"docs/vocal-portable-smoke.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"master_wav_identical": master, "identical_stems": len(identical)}))


if __name__ == "__main__":
    main()
