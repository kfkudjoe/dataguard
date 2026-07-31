# Compose profiles

Additive local learning configs. **Not** multi-AZ HA.

| Profile | Path | Intent |
|---------|------|--------|
| `core` | `conf/core/my.cnf` · `deploy/compose.yml` | always on · utf8mb4 · single MySQL 8.0 |
| `ops` | `conf/ops/my.cnf` · `deploy/compose.ops.yml` | slow query log · diagnostics |
| `maintenance` | `conf/maintenance/my.cnf` · `deploy/compose.maintenance.yml` | dump/restore · DDL literacy knobs |

## CLI

```bash
dataguard up --case case-slowlog-diag --profile ops
# or registry profiles: field in sql/cases/registry.yaml

dataguard backup --case case-backup-logical --out /tmp/dg.sql
```

Profiles are additive; `core` is always included.
