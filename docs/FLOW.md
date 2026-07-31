# Flow · numbered feature ladder

Integration line is **`main` only**. Work lands on **`feature/NNN-<slug>`**.
After merge, **never delete** feature branches — they remain independently
check-out-able stage snapshots.

## MVP0 features (retained)

| NNN | Branch | Stage | Smoke at tip |
|----:|--------|-------|--------------|
| 001 | `feature/001-birth-monorepo` | skeleton · package · docs | PDF ban · `pip install -e .` · `dataguard --help` |
| 002 | `feature/002-core-compose` | core Compose · conf | image pin · compose healthy loopback |
| 003 | `feature/003-cli-list-up-migrate` | CLI list/up/migrate | apply engine without full case optional |
| 004 | `feature/004-case-campus-loan` | first case SQL | full `./scripts/smoke.sh` → `OK: dataguard-mvp0` |

## Checkout a stage

```bash
git checkout feature/004-case-campus-loan
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
./scripts/smoke.sh   # full pin available from 004 tip / main MVP0
```

Earlier tips may only support partial checks listed above.

## Planned ladder (not MVP0)

| NNN | Branch | Ships |
|----:|--------|-------|
| 005 | `feature/005-cli-seed-verify-destroy` | seed · verify · destroy |
| 006 | `feature/006-case-roles-leastpriv` | grants case |
| 007 | `feature/007-case-verify-ri` | RI verify case |
| 008+ | … | multi-case · ops · maintenance · scale profiles |

Full map lives in product Product-Map (input plane). No `mvp/*` branches.
