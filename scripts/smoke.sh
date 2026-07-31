#!/usr/bin/env bash
# Full MVP0 pin — final line must be exactly: OK: dataguard-mvp0
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

CASE_ID="case-campus-loan"
PROJECT="dg-${CASE_ID}"
DB="dg_campus_loan"
COMPOSE_FILE="${DATAGUARD_COMPOSE_FILE:-$ROOT/deploy/compose.yml}"
IMAGE="mysql:8.0"

# --- walls ---
if find . -name '*.pdf' 2>/dev/null | grep -q .; then
  echo "FAIL: PDF found under product tree" >&2
  find . -name '*.pdf'
  exit 1
fi

if grep -RInE 'nullbane|SE-007|DreamHome' \
  --exclude-dir=.git --exclude-dir=.venv --exclude-dir='*.egg-info' \
  --exclude='*.pyc' . 2>/dev/null | grep -v 'smoke.sh' | grep -q .; then
  echo "FAIL: banned brand/domain string found" >&2
  grep -RInE 'nullbane|SE-007|DreamHome' \
    --exclude-dir=.git --exclude-dir=.venv --exclude-dir='*.egg-info' \
    --exclude='*.pyc' . 2>/dev/null | grep -v 'smoke.sh' || true
  exit 1
fi

# --- venv + install ---
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python3 -m pip install -e ".[dev]" -q

python3 -c "from dataguard import __version__; assert __version__ == '0.0.0'"

# --- docker preflight ---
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

# --- cold project ---
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" down -v --remove-orphans >/dev/null 2>&1 || true

# --- unit (no docker) ---
python3 -m pytest tests/ -q

# --- CLI path ---
dataguard list | grep -qx "$CASE_ID"

dataguard up --case "$CASE_ID"
dataguard migrate --case "$CASE_ID"

# assert tables via compose exec
PW="${DATAGUARD_MYSQL_ROOT_PASSWORD:-dataguard_root}"
TABLES="$(
  docker compose -f "$COMPOSE_FILE" -p "$PROJECT" exec -T mysql \
    mysql -uroot "-p${PW}" -N -e "SHOW TABLES FROM \`${DB}\`;"
)"
echo "$TABLES" | grep -qx 'title'
echo "$TABLES" | grep -qx 'copy'
echo "$TABLES" | grep -qx 'loan'

# --- cleanup (cold re-run hygiene) ---
if [[ "${SMOKE_KEEP:-}" != "1" ]]; then
  docker compose -f "$COMPOSE_FILE" -p "$PROJECT" down -v --remove-orphans >/dev/null 2>&1 || true
fi

echo "OK: dataguard-mvp0"
