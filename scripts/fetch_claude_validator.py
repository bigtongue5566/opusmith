"""Fetch one official platform binary into a local cache, with npm integrity verification.

This developer-only validation convenience never runs an npm lifecycle script or logs in.
It is not required for the music plugin. It downloads only from registry.npmjs.org.
"""

import base64
from io import BytesIO
import hashlib
import json
from pathlib import Path
import sys
import tarfile

import httpx


def main():
    if sys.platform != "win32":
        raise SystemExit("Use your existing claude CLI outside Windows x64")
    cache = Path(".cache/claude-validator")
    cache.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=60, trust_env=False) as client:
        response = client.get("https://registry.npmjs.org/@anthropic-ai/claude-code/latest")
        response.raise_for_status()
        version = response.json()["version"]
        metadata = client.get(f"https://registry.npmjs.org/@anthropic-ai/claude-code-win32-x64/{version}")
        metadata.raise_for_status()
        data = metadata.json()
        url = data["dist"]["tarball"]
        if not url.startswith("https://registry.npmjs.org/"):
            raise ValueError("unexpected registry tarball")
        payload = client.get(url)
        payload.raise_for_status()
        algorithm, expected = data["dist"]["integrity"].split("-", 1)
        if algorithm != "sha512" or base64.b64encode(hashlib.sha512(payload.content).digest()).decode() != expected:
            raise ValueError("npm tarball integrity mismatch")
        with tarfile.open(fileobj=BytesIO(payload.content), mode="r:gz") as package:
            members = [m for m in package.getmembers() if m.isfile() and m.name.endswith("/claude.exe")]
            if len(members) != 1:
                raise ValueError("unexpected native package structure")
            content = package.extractfile(members[0]).read()
            (cache/"claude.exe").write_bytes(content)
        (cache/"provenance.json").write_text(json.dumps({"version": version, "tarball": url,
                                                       "integrity": data["dist"]["integrity"]}, indent=2))
    print(cache/"claude.exe")


if __name__ == "__main__":
    main()
