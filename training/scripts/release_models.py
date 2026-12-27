"""Publishes the models in frontend/public/onnx/ as a GitHub release, and points the site at it."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
FRONTEND = ROOT / "frontend"
RELEASE_NOTES = "ONNX models of the site, trained with Ultralytics YOLOv8. License: AGPL-3.0. The training code is in this repo."
MODELS = ("habitat_masker.onnx", "object_masker.onnx", "tile_cropper.onnx")


def main(photos: str) -> int:
    files = [FRONTEND / "public" / "onnx" / name for name in MODELS]

    # Ultralytics writes the dataset path into the model.
    private = [file.name for file in files if re.search(rb"/(Users|home)/", file.read_bytes())]
    if private:
        print(f"These files contain the path of a home folder: {', '.join(private)}")
        return 1

    n_photos, n_boards = len(list(Path(photos).glob("[!.]*.jpg"))), len(list((ROOT / "fixtures" / "boards").glob("*.json")))
    if n_photos != n_boards:
        print(f"Expected {n_boards} photos in {photos}, found {n_photos}")
        return 1

    print("Scoring the labelled boards with these models ...")
    if subprocess.run(["npx", "tsx", "scripts/evaluate.ts", photos], cwd=FRONTEND).returncode != 0:
        print("The check failed or a score is wrong, so nothing is released.")
        return 1

    release = _next_release(_run("gh", "release", "list", "--limit", "1000", "--json", "tagName", "--jq", ".[].tagName").splitlines())
    for file in files:
        print(f"{file.name}: {file.stat().st_size / 1e6:.1f} MB")
    if input(f"Publish these files as {release}? Everybody can download them. [y/N] ") != "y":
        return 1

    _run("gh", "release", "create", release, *map(str, files), "--title", release, "--notes", RELEASE_NOTES, "--latest=false")
    sha256 = {file.name: hashlib.sha256(file.read_bytes()).hexdigest() for file in files}
    (FRONTEND / "models.json").write_text(json.dumps({"release": release, "sha256": sha256}, indent=2) + "\n")
    print(f"{release} is published. Commit frontend/models.json and push it to main to use it on the site.")
    return 0


def _next_release(tags: list[str]) -> str:
    numbers = [int(match[1]) for tag in tags if (match := re.fullmatch(r"models-(\d+)", tag))]
    return f"models-{max(numbers, default=0) + 1}"


def _run(*command: str) -> str:
    return subprocess.run(command, cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True).stdout.strip()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
