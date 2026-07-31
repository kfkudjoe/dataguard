# SQL-as-source

| Rule | Value |
|------|--------|
| Schema SoT | Ordered `.sql` files under `sql/cases/<case-id>/` only |
| Layout | `migrations/` · `seeds/` · `grants/` · `verify/` · files `NNN_*.sql` |
| Apply | CLI reads files from disk and pipes them into MySQL in Compose |
| Python | Orchestrator only — discover, order, apply, report |
| Forbidden | ORM migrations as schema SoT · primary DDL invented as Python strings |

## Apply surface (MVP1)

| CLI | Directory |
|-----|-----------|
| `migrate` | `migrations/NNN_*.sql` |
| `seed` | `seeds/NNN_*.sql` |
| `grants` | `grants/NNN_*.sql` (optional) |
| `verify` | `verify/NNN_*.sql` · name contains `_expect_fail_` → must fail |

Python only orchestrates; files remain SoT.

## Case isolation

One case → one database → one Compose project name (`dg-<case-id>`).
No shared volumes across cases.
