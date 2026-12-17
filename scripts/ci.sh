#!/usr/bin/env bash
# CI entry point. Works with any CI system: it only needs python3 and bash.
# 1. Unit tests for the sync script, in scripts/test_*.py.
# 2. Sync this repo into itself using AGENTS.base.md. The repo's own
#    AGENTS.md is a sync target, so this tests the script on a real file.
# 3. Fail if the sync changed AGENTS.md. It must already match the shared block.
set -euo pipefail

cd "$(dirname "$0")/.."

python3 -m unittest discover -s scripts -p "test_*.py" -v

snap="$(mktemp -d)"
trap 'rm -rf "$snap"' EXIT
cp AGENTS.md "$snap/AGENTS.md"

python3 skill/agents-sync/agents_sync.py .

if ! cmp -s "$snap/AGENTS.md" AGENTS.md; then
    echo "FAIL: sync changed AGENTS.md in this repo. Its shared block is out of date." >&2
    echo "Run: python3 skill/agents-sync/agents_sync.py . and commit the result." >&2
    diff -u "$snap/AGENTS.md" AGENTS.md >&2 || true
    exit 1
fi

echo "OK: unit tests passed and AGENTS.md is in sync."
