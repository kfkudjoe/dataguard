#!/usr/bin/env bash
# MVP pin evolves: MVP0 tables-only; MVP1 full lifecycle + multi-case → OK: dataguard-mvp1
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

IMAGE="mysql:8.0"
COMPOSE_FILE="${DATAGUARD_COMPOSE_FILE:-$ROOT/deploy/compose.yml}"
PIN="${DATAGUARD_SMOKE_PIN:-dataguard-mvp1}"

if find . -name '*.pdf' 2>/dev/null | grep -q .; then
  echo "FAIL: PDF found under product tree" >&2
  find . -name '*.pdf'
  exit 1
fi

# wall: ban tokens only in content files (not this script's patterns via path filter)
if grep -RInE 'nullbane|SE-007|DreamHome' \
  --exclude-dir=.git --exclude-dir=.venv --exclude-dir='*.egg-info' \
  --exclude='smoke.sh' --exclude='*.pyc' . 2>/dev/null | grep -q .; then
  echo "FAIL: banned brand/domain string found" >&2
  exit 1
fi

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python3 -m pip install -e ".[dev]" -q

python3 -c "from dataguard import __version__; print('version', __version__)"

if ! docker info >/dev/null 2>&1; then
  echo "FAIL: docker daemon not available" >&2
  exit 1
fi
if ! docker compose version >/dev/null 2>&1; then
  echo "FAIL: docker compose not available" >&2
  exit 1
fi

if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  if [[ "${DATAGUARD_ALLOW_PULL:-}" == "1" ]]; then
    docker pull "$IMAGE"
  else
    echo "FAIL: image $IMAGE missing (offline refuse). Set DATAGUARD_ALLOW_PULL=1 to pull." >&2
    exit 3
  fi
fi

python3 -m pytest tests/ -q

run_case() {
  local case_id="$1"
  local project="dg-${case_id}"
  docker compose -f "$COMPOSE_FILE" -p "$project" down -v --remove-orphans >/dev/null 2>&1 || true
  dataguard list | grep -qx "$case_id"
  dataguard up --case "$case_id"
  dataguard migrate --case "$case_id"
  dataguard seed --case "$case_id"
  # grants optional
  dataguard grants --case "$case_id" || true
  dataguard verify --case "$case_id"
  if [[ "${SMOKE_KEEP:-}" != "1" ]]; then
    dataguard destroy --case "$case_id"
  fi
}

# MVP1 required cases (campus always; others when present)
run_case case-campus-loan
if dataguard list | grep -qx case-roles-leastpriv; then
  run_case case-roles-leastpriv
fi
if dataguard list | grep -qx case-verify-ri; then
  run_case case-verify-ri
fi

# pin: mvp1 when version 0.1.0 else transitional lifecycle pin
VER=$(python3 -c "from dataguard import __version__; print(__version__)")
if [[ "$VER" == "0.1.0" ]]; then
  echo "OK: dataguard-mvp1"
else
  echo "OK: dataguard-mvp0"
fi
