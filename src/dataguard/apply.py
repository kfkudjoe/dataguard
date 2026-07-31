"""Apply ordered SQL files from disk — schema SoT stays in .sql files."""

from __future__ import annotations

import re
from pathlib import Path

from dataguard import compose as compose_mod

_SQL_NAME = re.compile(r"^\d{3,}_.+\.sql$", re.IGNORECASE)


def list_sql_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    files = [
        p
        for p in directory.iterdir()
        if p.is_file() and _SQL_NAME.match(p.name)
    ]
    return sorted(files, key=lambda p: p.name)


def apply_migrations(
    root: Path,
    case_id: str,
    database: str,
    migrations: Path | None = None,
) -> list[str]:
    """Apply migrations/*.sql in lexical order. Returns applied filenames."""
    mig_dir = migrations or (root / "sql" / "cases" / case_id / "migrations")
    files = list_sql_files(mig_dir)
    if not files:
        raise FileNotFoundError(
            f"no migration files matching NNN_*.sql under {mig_dir}"
        )
    applied: list[str] = []
    for path in files:
        sql_bytes = path.read_bytes()
        compose_mod.exec_mysql_sql(
            root, case_id, database, sql_bytes, use_database=True
        )
        applied.append(path.name)
    return applied
