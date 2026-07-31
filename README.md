# dataguard

**dataguard** is a standard Compose MySQL product with specialized profile configs
and a numbered feature-branch ladder of discrete deep cases. Each case is a
local learning environment for production-grade database practice (schema as
source, integrity, ops, maintenance, and scale literacy — not multi-AZ marketing).

| | |
|--|--|
| Brand | `dataguard` |
| Stack | Python · SQL-as-source · Compose `mysql:8.0` · loopback |
| Pin | `OK: dataguard-mvp3` |
| Integration | `main` only · `feature/NNN-<slug>` retained forever |

## Quick start (MVP0)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Image must exist (fail-loud offline). Explicit pull only:
# DATAGUARD_ALLOW_PULL=1 docker pull mysql:8.0

dataguard list
dataguard up --case case-campus-loan
dataguard migrate --case case-campus-loan
./scripts/smoke.sh
```

Expect final smoke line: `OK: dataguard-mvp3`.

## Defaults

| Knob | Default |
|------|---------|
| Host bind | `127.0.0.1:13306` → container `3306` |
| Root password | `dataguard_root` (local learning only) |
| Case DB | `dg_campus_loan` for `case-campus-loan` |
| Compose project | `dg-<case-id>` |
| Pull policy | fail if `mysql:8.0` missing unless `DATAGUARD_ALLOW_PULL=1` |

## CLI (MVP0)

| Command | Role |
|---------|------|
| `dataguard list` | list case ids under `sql/cases/` |
| `dataguard up --case ID` | bring core MySQL healthy |
| `dataguard migrate --case ID` | apply ordered `migrations/*.sql` |
| `dataguard seed --case ID` | apply ordered `seeds/*.sql` |
| `dataguard verify --case ID` | run `verify/*.sql` probes |
| `dataguard destroy --case ID` | compose down -v |

Multi-case registry / doctor land in later MVPs.

## SQL-as-source

Schema, grants, seeds, and verify probes live as ordered `.sql` files under
`sql/cases/<case-id>/`. Python only orchestrates apply. See `docs/SQL-AS-SOURCE.md`.

## Git flow

Numbered features `feature/001-…` … are **never deleted** after merge (archaeology
+ stage snapshots). See `docs/FLOW.md`. No `mvp/*` branches. Force-push to
`main` is forbidden.

## Walls

- No third-party book PDFs in the product tree (smoke fails on `*.pdf`)
- No dual-write from product into private knowledge bases
- No absolute host home paths in shipped docs
- Brand walls: archive product brands and textbook domains stay out

## License

MIT · see `LICENSE`
