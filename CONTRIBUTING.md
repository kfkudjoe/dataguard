# Contributing · dataguard

## Scope

This monorepo is the **product** SoT for **dataguard** (Compose MySQL learning
cases, SQL-as-source packs, profile configs, Python CLI orchestrator). Upstream
teaching materials (if any) are **one-way**: never write product source or docs
back into private knowledge bases.

## Branch rules

| Rule | Value |
|------|--------|
| Integration | `main` only · releasable · green smoke |
| Work | `feature/NNN-<slug>` · NNN zero-padded creation/complexity order |
| After merge | **never delete** `feature/*` (archaeology + stage snapshots) |
| Forbidden | `mvp/*` branches · force-push `main` · rewriting retained feature history |
| When remote exists | land via private PR preferred · retain all `feature/*` after merge |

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
| Brands | product brand is **dataguard** only · no prior-program brands |
| Scale | local learning only · **not** multi-AZ HA marketing |

## Public-release hygiene (E7b)

Thin law: **PREP scrub → GO private → push → GO public** · never public-first ·
separate human GOs per hop when not explicitly collapsed.

| Rule |
|------|
| No host absolute paths (`/home/…`) in docs or code comments shipped to remote |
| No private KB paths or registry slugs in public-facing docs |
| No book PDFs · no REF/SOL curriculum dumps · no solution manuals |
| LICENSE MIT present |
| Smoke pin green before any remote push |
| KB dual-plane teaching SoT stays **private** · **product only** may be public |
| Learning defaults (`dataguard_root`, etc.) stay labeled local-only |

| Hop | Meaning |
|-----|---------|
| PREP | Scrub green · pin green · LICENSE · no PDF · no host paths |
| Private | Create private remote · push `main` + tags + retain `feature/*` |
| Public | Visibility flip only after private · separate GO |

**Remote (after E7b):** `https://github.com/kfkudjoe/dataguard`

## Smoke

```bash
./scripts/smoke.sh
# final line: OK: dataguard-mvp4
```

## Dev workflow

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
# Image must exist (fail-loud offline). Explicit pull only:
# DATAGUARD_ALLOW_PULL=1 docker pull mysql:8.0
dataguard list
./scripts/smoke.sh
```
