# Flow · numbered feature ladder

Integration line is **`main` only**. Work lands on **`feature/NNN-<slug>`**.
After merge, **never delete** feature branches — they remain independently
check-out-able stage snapshots.

## MVP0 features (retained · done)

| NNN | Branch | Stage | Smoke at tip |
|----:|--------|-------|--------------|
| 001 | `feature/001-birth-monorepo` | skeleton · package · docs | PDF ban · install · help |
| 002 | `feature/002-core-compose` | core Compose · conf | `mysql:8.0` loopback healthy |
| 003 | `feature/003-cli-list-up-migrate` | CLI list/up/migrate | SQL apply engine |
| 004 | `feature/004-case-campus-loan` | first case SQL | pin `OK: dataguard-mvp0` |

## MVP1 features (retained · done)

| NNN | Branch | Stage | Smoke at tip |
|----:|--------|-------|--------------|
| 005 | `feature/005-cli-seed-verify-destroy` | seed · verify · grants · destroy | campus lifecycle |
| 006 | `feature/006-case-roles-leastpriv` | least-priv case | reader write refuse |
| 007 | `feature/007-case-verify-ri` | RI case | orphan expect-fail · pin `OK: dataguard-mvp1` |

## MVP2 features (retained)

| NNN | Branch | Stage | Smoke at tip |
|----:|--------|-------|--------------|
| 008 | `feature/008-case-registry-multi` | registry · deps · doctor | `dataguard doctor` |
| 009 | `feature/009-case-index-explain` | index + EXPLAIN | key `uq_lookup_code` |
| 010 | `feature/010-case-isolation-rr` | isolation RR | pin `OK: dataguard-mvp2` |

## Checkout a stage

```bash
git checkout feature/010-case-isolation-rr
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
./scripts/smoke.sh   # full pin on main / MVP2 tip
```

Earlier tips support partial checks only (see stage column).

## Planned ladder (post-MVP2)

| NNN | Branch | Ships |
|----:|--------|-------|
| 011 | `feature/011-profile-ops` | conf/ops · compose profile |
| 012 | `feature/012-profile-maintenance` | backup hooks · conf |
| 013–016 | slowlog · backup · online-ddl · config-ops | MVP3 cases |
| 017–021 | scale · replica · read-split · partition · optional star | MVP4 |

Full map: Product-Map (input plane). No `mvp/*` branches. Never delete `feature/*`.
