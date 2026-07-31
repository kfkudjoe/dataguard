# Changelog

All notable changes to **dataguard** are documented here.

## [Unreleased]

## [0.4.0] - 2026-07-31

### MVP4 — scale profile · replica · read-split · partition · star

- Profile scale local primary+replica (`feature/017-profile-scale`)
- Cases replica-async · read-split · partition-range · star-orders (018–021)
- Tags: `dataguard-mvp4` · `v0.4.0` · features 001–021 retained
- Local learning only — not multi-AZ HA


## [0.3.0] - 2026-07-31

### MVP3 — ops/maintenance profiles · slowlog · backup · online-ddl · config-ops

- Profiles ops + maintenance (`feature/011` · `feature/012`)
- Cases slowlog-diag · backup-logical · online-ddl · config-ops-surface (013–016)
- CLI `--profile` · `backup` · registry profiles field
- Tags: `dataguard-mvp3` · `v0.3.0` · features 001–016 retained


## [0.2.0] - 2026-07-31

### MVP2 — registry · index-explain · isolation-rr

- Multi-case registry + `doctor` (`feature/008-case-registry-multi`)
- Case `case-index-explain` (`feature/009-case-index-explain`)
- Case `case-isolation-rr` (`feature/010-case-isolation-rr`)
- FLOW.md debt: 005–007 marked done retained
- Tags: `dataguard-mvp2` · `v0.2.0` · features 001–010 retained


## [0.1.0] - 2026-07-31

### MVP1 — seed/verify/destroy · roles · RI

- CLI `seed` · `verify` · `grants` · `destroy` (`feature/005-cli-seed-verify-destroy`)
- Case `case-roles-leastpriv` (`feature/006-case-roles-leastpriv`)
- Case `case-verify-ri` (`feature/007-case-verify-ri`)
- Tags: `dataguard-mvp1` · `v0.1.0` · features 001–007 retained


## [0.0.0] - 2026-07-31

### MVP0 — monorepo · core · list/up/migrate · case-campus-loan

- Birth monorepo (`feature/001-birth-monorepo`)
- Core Compose `mysql:8.0` loopback + `conf/core` (`feature/002-core-compose`)
- CLI `list` · `up` · `migrate` + SQL apply engine (`feature/003-cli-list-up-migrate`)
- Case `case-campus-loan` SQL pack + smoke pin `OK: dataguard-mvp0` (`feature/004-case-campus-loan`)
- Tags: `dataguard-mvp0` · `v0.0.0` · features 001–004 retained
