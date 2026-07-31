"""Apply ordered SQL files from disk — schema SoT stays in .sql files."""

from __future__ import annotations

import re
from pathlib import Path

from dataguard import compose as compose_mod

_SQL_NAME = re.compile(r"^\d{3,}_.+\.sql$", re.IGNORECASE)

# Subdirs under sql/cases/<id>/
KIND_DIRS = ("migrations", "seeds", "grants", "verify")


def list_sql_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    files = [
        p
        for p in directory.iterdir()
        if p.is_file() and _SQL_NAME.match(p.name)
    ]
    return sorted(files, key=lambda p: p.name)


def case_kind_dir(root: Path, case_id: str, kind: str) -> Path:
    if kind not in KIND_DIRS:
        raise ValueError(f"unknown sql kind: {kind}")
    return root / "sql" / "cases" / case_id / kind


def apply_sql_dir(
    root: Path,
    case_id: str,
    database: str,
    kind: str,
    *,
    require_files: bool = True,
    use_database: bool = True,
    as_user: str | None = None,
    as_password: str | None = None,
) -> list[str]:
    """Apply kind/*.sql in lexical order. Returns applied filenames."""
    directory = case_kind_dir(root, case_id, kind)
    files = list_sql_files(directory)
    if not files:
        if require_files:
            raise FileNotFoundError(
                f"no {kind} files matching NNN_*.sql under {directory}"
            )
        return []
    applied: list[str] = []
    for path in files:
        sql_bytes = path.read_bytes()
        compose_mod.exec_mysql_sql(
            root,
            case_id,
            database,
            sql_bytes,
            use_database=use_database,
            as_user=as_user,
            as_password=as_password,
        )
        applied.append(path.name)
    return applied


def apply_migrations(
    root: Path,
    case_id: str,
    database: str,
    migrations: Path | None = None,
) -> list[str]:
    """Apply migrations/*.sql in lexical order."""
    if migrations is not None:
        files = list_sql_files(migrations)
        if not files:
            raise FileNotFoundError(
                f"no migration files matching NNN_*.sql under {migrations}"
            )
        applied: list[str] = []
        for path in files:
            compose_mod.exec_mysql_sql(
                root, case_id, database, path.read_bytes(), use_database=True
            )
            applied.append(path.name)
        return applied
    return apply_sql_dir(root, case_id, database, "migrations", require_files=True)


def apply_seeds(root: Path, case_id: str, database: str) -> list[str]:
    return apply_sql_dir(root, case_id, database, "seeds", require_files=True)


def apply_grants(root: Path, case_id: str, database: str) -> list[str]:
    # grants often need session without -D or with root on mysql system
    return apply_sql_dir(
        root, case_id, database, "grants", require_files=False, use_database=False
    )


def run_verify(
    root: Path,
    case_id: str,
    database: str,
) -> list[str]:
    """Run verify/*.sql; each must exit 0. Returns filenames run."""
    directory = case_kind_dir(root, case_id, "verify")
    files = list_sql_files(directory)
    if not files:
        raise FileNotFoundError(
            f"no verify files matching NNN_*.sql under {directory}"
        )
    ran: list[str] = []
    for path in files:
        # Negative probes: filename contains _expect_fail_
        expect_fail = "_expect_fail_" in path.name
        sql_bytes = path.read_bytes()
        try:
            out = compose_mod.exec_mysql_sql(
                root,
                case_id,
                database,
                sql_bytes,
                use_database=True,
                capture=True,
            )
            if expect_fail:
                raise RuntimeError(
                    f"verify expected failure but succeeded: {path.name}"
                )
            # positive probes: if SELECT-like and empty result, fail
            text = (out or "").strip()
            if text == "" and _looks_like_select(sql_bytes):
                raise RuntimeError(
                    f"verify returned empty result: {path.name}"
                )
        except RuntimeError as e:
            if expect_fail and "mysql apply failed" in str(e):
                ran.append(path.name)
                continue
            raise
        ran.append(path.name)
    return ran


def _looks_like_select(sql_bytes: bytes) -> bool:
    # strip comments for a coarse check
    text = sql_bytes.decode("utf-8", errors="replace")
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("--"):
            continue
        lines.append(s)
    body = " ".join(lines).lstrip().upper()
    return body.startswith("SELECT")
