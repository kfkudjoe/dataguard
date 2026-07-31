# Flow · numbered feature ladder

Integration line is **`main` only**. Work lands on **`feature/NNN-<slug>`**.
After merge, **never delete** feature branches.

## MVP0 (retained · done)

| NNN | Branch |
|----:|--------|
| 001–004 | birth · core-compose · CLI list/up/migrate · campus-loan → `OK: dataguard-mvp0` |

## MVP1 (retained · done)

| NNN | Branch |
|----:|--------|
| 005–007 | seed/verify/destroy · roles-leastpriv · verify-ri → `OK: dataguard-mvp1` |

## MVP2 (retained · done)

| NNN | Branch |
|----:|--------|
| 008–010 | registry/doctor · index-explain · isolation-rr → `OK: dataguard-mvp2` |

## MVP3 (retained · done)

| NNN | Branch | Stage |
|----:|--------|-------|
| 011 | `feature/011-profile-ops` | conf/ops · compose.ops · `--profile` |
| 012 | `feature/012-profile-maintenance` | conf/maintenance · backup helper |
| 013 | `feature/013-case-slowlog-diag` | slow_query_log via ops |
| 014 | `feature/014-case-backup-logical` | dump → wipe → restore |
| 015 | `feature/015-case-online-ddl` | additive ALTER |
| 016 | `feature/016-case-config-ops-surface` | config variables · pin `OK: dataguard-mvp3` |

## Checkout a stage

```bash
git checkout feature/016-case-config-ops-surface
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
./scripts/smoke.sh
```

## Planned (post-MVP3)

| NNN | Branch | Ships |
|----:|--------|-------|
| 017 | `feature/017-profile-scale` | replica local topology |
| 018–020 | replica-async · read-split · partition-range | scale literacy |
| 021 | optional star-orders | KIM inject thin |

No `mvp/*` branches. Never delete `feature/*`. Local learning only — not multi-AZ HA.
