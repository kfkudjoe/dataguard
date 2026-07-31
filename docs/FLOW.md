# Flow · numbered feature ladder

Integration: **`main` only**. Work: **`feature/NNN-<slug>`**. **Never delete** `feature/*`.

## MVP0–MVP3 (retained · done)

| MVP | NNN | Pin |
|-----|-----|-----|
| 0 | 001–004 | `OK: dataguard-mvp0` |
| 1 | 005–007 | `OK: dataguard-mvp1` |
| 2 | 008–010 | `OK: dataguard-mvp2` |
| 3 | 011–016 | `OK: dataguard-mvp3` |

## MVP4 (retained · done)

| NNN | Branch | Stage |
|----:|--------|-------|
| 017 | `feature/017-profile-scale` | conf/scale · compose.scale · GTID local replica |
| 018 | `feature/018-case-replica-async` | lag-aware primary→replica |
| 019 | `feature/019-case-read-split` | refuse write on replica |
| 020 | `feature/020-case-partition-range` | RANGE partitions |
| 021 | `feature/021-case-star-orders` | optional mini star · pin `OK: dataguard-mvp4` |

## Checkout

```bash
git checkout feature/021-case-star-orders
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
./scripts/smoke.sh
```

No `mvp/*` branches. Scale topology is **local learning only** — not multi-AZ HA.
