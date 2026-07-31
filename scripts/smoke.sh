#!/usr/bin/env bash
# Pin by package version: 0.2.0 → OK: dataguard-mvp2 · 0.1.0 → mvp1 · else mvp0 path
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

IMAGE="mysql:8.0"
COMPOSE_FILE="${DATAGUARD_COMPOSE_FILE:-$ROOT/deploy/compose.yml}"

if find . -name '*.pdf' 2>/dev/null | grep -q .; then
  echo "FAIL: PDF found under product tree" >&2
  find . -name '*.pdf'
  exit 1
fi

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

# MVP2+: doctor
if dataguard doctor --help >/dev/null 2>&1 || dataguard doctor >/dev/null 2>&1; then
  dataguard doctor
fi

run_case() {
  local case_id="$1"
  docker compose -f "$COMPOSE_FILE" -p "dg-${case_id}" down -v --remove-orphans >/dev/null 2>&1 || true
  dataguard list | grep -qx "$case_id"
  dataguard up --case "$case_id"
  dataguard migrate --case "$case_id"
  dataguard seed --case "$case_id"
  dataguard grants --case "$case_id" || true
  dataguard verify --case "$case_id"
  if [[ "${SMOKE_KEEP:-}" != "1" ]]; then
    dataguard destroy --case "$case_id"
  fi
}

# Required cases by pin
for c in case-campus-loan case-roles-leastpriv case-verify-ri; do
  if dataguard list | grep -qx "$c"; then
    run_case "$c"
  fi
done

# MVP2 cases when present
for c in case-index-explain case-isolation-rr; do
  if dataguard list | grep -qx "$c"; then
    run_case "$c"
  fi
done

VER=$(python3 -c "from dataguard import __version__; print(__version__)")
if [[ "$VER" == "0.2.0" ]]; then
  # require MVP2 cases on disk
  dataguard list | grep -qx case-index-explain
  dataguard list | grep -qx case-isolation-rr
  dataguard doctor | grep -q 'doctor: OK'
  echo "OK: dataguard-mvp2"
elif [[ "$VER" == "0.1.0" ]]; then
  echo "OK: dataguard-mvp1"
else
  echo "OK: dataguard-mvp0"
fi
