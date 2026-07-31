# CLI · MVP0

Console script: `dataguard` · module: `python -m dataguard`

## Commands

| Command | Args | Effect |
|---------|------|--------|
| `list` | — | print case ids under `sql/cases/` |
| `up` | `--case ID` | ensure image · compose up · wait healthy |
| `migrate` | `--case ID` | apply `migrations/NNN_*.sql` in lexical order |
| `seed` | `--case ID` | apply `seeds/NNN_*.sql` |
| `grants` | `--case ID` | apply `grants/NNN_*.sql` (optional) |
| `verify` | `--case ID` | run `verify/NNN_*.sql` probes (`_expect_fail_` = must error) |
| `destroy` | `--case ID` | compose `down -v` for case project |
| `--version` | — | print package version |
| `--root PATH` | global | override repo root auto-detect |

## Exit codes

| Code | Meaning |
|-----:|---------|
| 0 | success |
| 1 | runtime / SQL apply failure |
| 2 | usage (argparse) |
| 3 | image missing (offline refuse) |
| 4 | unknown case / missing migration files |

## Environment

| Variable | Default | Role |
|----------|---------|------|
| `DATAGUARD_HOST_PORT` | `13306` | loopback host port |
| `DATAGUARD_MYSQL_ROOT_PASSWORD` | `dataguard_root` | root password (local learning) |
| `DATAGUARD_MYSQL_DATABASE` | per-case map | Compose `MYSQL_DATABASE` |
| `DATAGUARD_ALLOW_PULL` | unset | `1` permits `docker pull mysql:8.0` |
| `DATAGUARD_COMPOSE_FILE` | `{root}/deploy/compose.yml` | override |
| `DATAGUARD_HEALTH_TIMEOUT_SEC` | `180` | health wait |

Compose project name is always `-p dg-<case-id>` (not ambient `COMPOSE_PROJECT_NAME`).

## Not in MVP2

ops/maintenance/scale profiles · multi-node HA claims (later MVPs)
