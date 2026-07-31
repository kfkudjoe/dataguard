#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
IMAGE="mysql:8.0"
COMPOSE_FILE="${DATAGUARD_COMPOSE_FILE:-$ROOT/deploy/compose.yml}"

if find . -name '*.pdf' 2>/dev/null | grep -q .; then
  echo "FAIL: PDF found" >&2; exit 1
fi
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
  docker compose -f "$COMPOSE_FILE" -p "dg-${case_id}" down -v --remove-orphans >/dev/null 2>&1 || true
  # also tear with ops/maint files if present
  dataguard destroy --case "$case_id" >/dev/null 2>&1 || true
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

# representative MVP0/1 + all MVP2 + all MVP3
for c in \
  case-campus-loan \
  case-index-explain \
  case-isolation-rr \
  case-slowlog-diag \
  case-backup-logical \
  case-online-ddl \
  case-config-ops-surface
do
  if dataguard list | grep -qx "$c"; then
    run_case "$c"
  fi
done

VER=$(python3 -c "from dataguard import __version__; print(__version__)")
if [[ "$VER" == "0.3.0" ]]; then
  test -f conf/ops/my.cnf && test -f conf/maintenance/my.cnf
  test -f deploy/compose.ops.yml && test -f deploy/compose.maintenance.yml
  for c in case-slowlog-diag case-backup-logical case-online-ddl case-config-ops-surface; do
    dataguard list | grep -qx "$c"
  done
  dataguard doctor | grep -q 'doctor: OK'
  echo "OK: dataguard-mvp3"
elif [[ "$VER" == "0.2.0" ]]; then
  echo "OK: dataguard-mvp2"
elif [[ "$VER" == "0.1.0" ]]; then
  echo "OK: dataguard-mvp1"
else
  echo "OK: dataguard-mvp0"
fi
