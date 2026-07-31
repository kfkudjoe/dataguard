#!/usr/bin/env bash
# Partial pin on feature/001 — full OK: dataguard-mvp0 arrives with feature/004.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if find . -name '*.pdf' 2>/dev/null | grep -q .; then
  echo "FAIL: PDF found under product tree" >&2
  find . -name '*.pdf'
  exit 1
fi

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python3 -m pip install -e . -q

python3 -c "from dataguard import __version__; assert __version__ == '0.0.0'"
dataguard --help >/dev/null

echo "OK: dataguard-mvp0-skeleton"
