"""Repo and case path discovery — filesystem is the case registry."""

from __future__ import annotations

from pathlib import Path

# Known case → MySQL database name
CASE_DATABASES: dict[str, str] = {
    "case-campus-loan": "dg_campus_loan",
    "case-roles-leastpriv": "dg_roles_leastpriv",
    "case-verify-ri": "dg_verify_ri",
    "case-index-explain": "dg_index_explain",
    "case-isolation-rr": "dg_isolation_rr",
    "case-slowlog-diag": "dg_slowlog_diag",
    "case-backup-logical": "dg_backup_logical",
    "case-online-ddl": "dg_online_ddl",
    "case-config-ops-surface": "dg_config_ops",
    "case-replica-async": "dg_replica_async",
    "case-read-split": "dg_read_split",
    "case-partition-range": "dg_partition_range",
    "case-star-orders": "dg_star_orders",
}


def repo_root(start: Path | None = None) -> Path:
    """Walk parents until pyproject.toml + deploy/compose.yml found."""
    cur = (start or Path.cwd()).resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "pyproject.toml").is_file() and (
            candidate / "deploy" / "compose.yml"
        ).is_file():
            return candidate
    raise FileNotFoundError(
        "dataguard repo root not found (need pyproject.toml and deploy/compose.yml)"
    )


def cases_dir(root: Path | None = None) -> Path:
    r = root or repo_root()
    return r / "sql" / "cases"


def list_case_ids(root: Path | None = None) -> list[str]:
    d = cases_dir(root)
    if not d.is_dir():
        return []
    return sorted(
        p.name for p in d.iterdir() if p.is_dir() and not p.name.startswith(".")
    )


def case_dir(case_id: str, root: Path | None = None) -> Path:
    r = root or repo_root()
    path = cases_dir(r) / case_id
    if not path.is_dir():
        raise FileNotFoundError(f"unknown case: {case_id} (no directory {path})")
    return path


def case_database(case_id: str, root: Path | None = None) -> str:
    # Prefer registry.yaml when present (MVP2 multi-case)
    try:
        from dataguard.registry import resolve_database

        return resolve_database(case_id, root)
    except Exception:
        pass
    if case_id in CASE_DATABASES:
        return CASE_DATABASES[case_id]
    safe = case_id.replace("-", "_")
    if not safe.startswith("dg_"):
        safe = f"dg_{safe}"
    return safe


def migrations_dir(case_id: str, root: Path | None = None) -> Path:
    return case_dir(case_id, root) / "migrations"
