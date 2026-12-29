#!/bin/bash
# Creates training/.venv with what the scorer and its tests need. Not the training packages.
set -euo pipefail
cd "$(dirname "$0")/../training"
uv sync --locked
