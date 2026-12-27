#!/bin/bash
# Creates training/.venv with what the scorer and its tests need. Not the training or Azure packages.
set -euo pipefail
cd "$(dirname "$0")/../training"

rm -rf .venv
uv python install 3.11
uv venv --python 3.11 .venv
# Poetry installs into the active environment. Pinned, because the lock file was written by this version.
VIRTUAL_ENV="$PWD/.venv" PATH="$PWD/.venv/bin:$PATH" uvx --python 3.11 poetry@1.8.3 install --only main --no-interaction
.venv/bin/python -c "import shapely, numpy"
uv pip install --python .venv/bin/python "pytest>=8,<9"
