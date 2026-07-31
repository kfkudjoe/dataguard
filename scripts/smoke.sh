#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
IMAGE="mysql:8.0"
COMPOSE_FILE="${DATAGUARD_COMPOSE_FILE:-$ROOT/deploy/compose.yml}"

if find . -name '*.pdf' 2>/dev/null | grep -q .; then echo "FAIL: PDF" >&2; exit 1; fi
if grep -RInE 'nullbane|SE-007|DreamHome' --exclude-dir=.git --exclude-dir=.venv \
  --exclude-dir='*.egg-info' --exclude='smoke.sh' --exclude='*.pyc' . 2>/dev/null | grep -q .; then
  echo "FAIL: banned string" >&2; exit 1
fi
[[ -d .venv ]] || python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python3 -m pip install -e ".[dev]" -q
python3 -c "from dataguard import __version__; print('version', __version__)"
docker info >/dev/null
docker compose version >/dev/null
if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  if [[ "${DATAGUARD_ALLOW_PULL:-}" == "1" ]]; then docker pull "$IMAGE"
  else echo "FAIL: image missing" >&2; exit 3; fi
fi
python3 -m pytest tests/ -q
dataguard doctor

run_case() {
  local case_id="$1"
  dataguard destroy --case "$case_id" >/dev/null 2>&1 || true
  docker compose -f "$COMPOSE_FILE" -f "$ROOT/deploy/compose.scale.yml" \
    -p "dg-${case_id}" down -v --remove-orphans >/dev/null 2>&1 || true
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

# MVP4 smoke set: floors + scale cases + partition + star
for c in \
  case-campus-loan \
  case-slowlog-diag \
  case-replica-async \
  case-read-split \
  case-partition-range \
  case-star-orders
do
  if dataguard list | grep -qx "$c"; then
    run_case "$c"
  fi
done

VER=$(python3 -c "from dataguard import __version__; print(__version__)")
if [[ "$VER" == "0.4.0" ]]; then
  test -f conf/scale/primary.cnf && test -f conf/scale/replica.cnf
  test -f deploy/compose.scale.yml
  for c in case-replica-async case-read-split case-partition-range case-star-orders; do
    dataguard list | grep -qx "$c"
  done
  dataguard doctor | grep -q 'doctor: OK'
  echo "OK: dataguard-mvp4"
elif [[ "$VER" == "0.3.0" ]]; then echo "OK: dataguard-mvp3"
elif [[ "$VER" == "0.2.0" ]]; then echo "OK: dataguard-mvp2"
elif [[ "$VER" == "0.1.0" ]]; then echo "OK: dataguard-mvp1"
else echo "OK: dataguard-mvp0"
fi
