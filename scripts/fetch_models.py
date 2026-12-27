"""Puts the models of frontend/models.json in frontend/public/onnx/. Needs no login and no packages."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.parent
RELEASES = "https://github.com/j0rd1smit/cascadia-calculator/releases/download"


def main() -> int:
    models = json.loads((ROOT / "frontend" / "models.json").read_text())
    folder = ROOT / "frontend" / "public" / "onnx"
    folder.mkdir(parents=True, exist_ok=True)

    for graph in (ROOT / "training" / "onnx_yolov8_components").glob("*.onnx"):
        shutil.copy(graph, folder)

    for name, sha256 in models["sha256"].items():
        path = folder / name
        if path.exists() and _sha256_of(path) == sha256:
            continue

        download = path.with_suffix(".download")
        urllib.request.urlretrieve(f"{RELEASES}/{models['release']}/{name}", download)
        if _sha256_of(download) != sha256:
            download.unlink()
            print(f"{name} of {models['release']} is not the file that frontend/models.json describes", file=sys.stderr)
            return 1
        download.replace(path)

    print(f"{models['release']} ok")
    return 0


def _sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    sys.exit(main())
