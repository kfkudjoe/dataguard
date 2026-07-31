"""Unit tests that do not require Docker."""

from pathlib import Path

from dataguard.apply import list_sql_files
from dataguard.paths import CASE_DATABASES, case_database, list_case_ids, repo_root


def test_repo_root_detects_product():
    root = repo_root(Path(__file__).resolve())
    assert (root / "pyproject.toml").is_file()
    assert (root / "deploy" / "compose.yml").is_file()


def test_case_database_campus():
    assert case_database("case-campus-loan") == "dg_campus_loan"
    assert CASE_DATABASES["case-campus-loan"] == "dg_campus_loan"


def test_list_case_ids_when_present():
    root = repo_root(Path(__file__).resolve())
    cases = list_case_ids(root)
    # may be empty until feature/004; if present, campus-loan is first case
    assert isinstance(cases, list)
    if cases:
        assert "case-campus-loan" in cases


def test_list_sql_files_ordering(tmp_path: Path):
    (tmp_path / "002_b.sql").write_text("-- b\n")
    (tmp_path / "001_a.sql").write_text("-- a\n")
    (tmp_path / "readme.txt").write_text("nope\n")
    names = [p.name for p in list_sql_files(tmp_path)]
    assert names == ["001_a.sql", "002_b.sql"]
