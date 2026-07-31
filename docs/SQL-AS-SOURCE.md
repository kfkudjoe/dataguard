# SQL-as-source

| Rule | Value |
|------|--------|
| Schema SoT | Ordered `.sql` files under `sql/cases/<case-id>/` only |
| Layout | `migrations/` · `seeds/` · `grants/` · `verify/` · files `NNN_*.sql` |
| Apply | CLI reads files from disk and pipes them into MySQL in Compose |
| Python | Orchestrator only — discover, order, apply, report |
| Forbidden | ORM migrations as schema SoT · primary DDL invented as Python strings |

## MVP0 apply surface

`dataguard migrate --case <id>` applies **only** `migrations/NNN_*.sql` in
lexical order. Seeds, grants, and verify SQL are present as files for later
CLI stages (MVP1+).

## Case isolation

One case → one database → one Compose project name (`dg-<case-id>`).
No shared volumes across cases.
