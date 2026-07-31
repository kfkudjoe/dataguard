# Contributing · dataguard

## Branch rules

| Rule | Value |
|------|--------|
| Integration | `main` only |
| Work | `feature/NNN-<slug>` · NNN zero-padded creation/complexity order |
| After merge | **never delete** `feature/*` (archaeology + stage snapshots) |
| Forbidden | `mvp/*` branches · force-push `main` · rewriting retained feature history |

## Pins

Annotated tags on `main`: `dataguard-mvpN` and `v0.N.0` with message
`dataguard MVPN: <scope>`.

## SQL-as-source

DDL and policy live in `sql/cases/<id>/` as ordered `NNN_*.sql` files.
Python orchestrates only. No ORM as schema SoT. No primary DDL as Python strings.

## Product walls

| Wall | Policy |
|------|--------|
| PDF | no `*.pdf` in tree · smoke fails |
| Dual-write | product → private KB **forbidden** |
| Host paths | no absolute home paths in shipped docs |
| Brands | product brand is **dataguard** only |
| Public release | E7b PREP until explicit flip |

## Smoke

```bash
./scripts/smoke.sh
# final line: OK: dataguard-mvp0
```
