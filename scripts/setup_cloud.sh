#!/bin/bash
# SessionStart hook: prepares a cloud checkout. Local sessions exit at once.
# Safe to rerun: a finished step is skipped until its lock file changes, a half-finished one starts over.
set -uo pipefail
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/..}" || exit 1

logs=$(mktemp -d)

# once <marker> <command> <files the result depends on>
once() {
  local marker=$1 command=$2 wanted
  wanted=$(cat "${@:3}" | sha256sum)
  [ "$(cat "$marker" 2> /dev/null)" = "$wanted" ] && return 0
  $command && echo "$wanted" > "$marker"
}

python_env() {
  once training/.venv/.setup-done "bash scripts/setup_python.sh" training/poetry.lock scripts/setup_python.sh
}

node_modules() {
  once frontend/node_modules/.setup-done "npm ci --prefix frontend --no-audit --no-fund" frontend/package-lock.json
}

python3 scripts/fetch_models.py > "$logs/models" 2>&1 & models=$!
python_env > "$logs/python" 2>&1 & python=$!
node_modules > "$logs/node" 2>&1 & node=$!

status=0
report() {
  if wait "$2"; then echo "setup: $1 ok"; else status=1; echo "setup: $1 FAILED"; tail -15 "$logs/$1"; fi
}
report models "$models"
report python "$python"
report node "$node"
exit $status
