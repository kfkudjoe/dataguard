# Case portfolio

Discrete learning environments. Isolation: one case → one DB → one Compose project.

| case-id | Intent | Profiles | MVP | Status |
|---------|--------|----------|-----|--------|
| `case-campus-loan` | migrate lifecycle · Title/Copy/Loan synthetic | core | 0 | **live** |
| `case-roles-leastpriv` | app vs admin · refuse write as reader | core | 1 | **live** |
| `case-verify-ri` | tables · floors · FK · orphan refuse | core | 1 | **live** |
| `case-index-explain` | index + EXPLAIN key used | core (+ops) | 2 | **live** |
| `case-isolation-rr` | concurrent sessions · dirty-read refuse | core | 2 | **live** |
| `case-slowlog-diag` | slow stmt → log → diagnose | core+ops | 3 | **live** |
| `case-backup-logical` | dump → destroy → restore | core+maintenance | 3 | **live** |
| `case-online-ddl` | additive migrate under load-lite | core+maintenance | 3 | **live** |
| `case-config-ops-surface` | tunables as conf files | core+ops | 3 | **live** |
| `case-replica-async` | primary+replica local · lag-aware | core+scale | 4 | **live** |
| `case-read-split` | reader DSN · refuse write on reader | core+scale | 4 | **live** |
| `case-partition-range` | range partition · prune | core | 4 | **live** |
| `case-star-orders` | mini star grain (optional) | core | 4 | **live** |

Scale cases are **local learning** environments — not multi-AZ HA claims.
