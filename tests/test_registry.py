"""Registry + doctor unit tests (no Docker required for structure)."""

from pathlib import Path

from dataguard.paths import repo_root
from dataguard.registry import doctor, load_registry


def test_load_registry_has_campus():
    root = repo_root(Path(__file__).resolve())
    meta = load_registry(root)
    assert "case-campus-loan" in meta
    assert meta["case-campus-loan"].database == "dg_campus_loan"
    assert meta["case-campus-loan"].on_disk is True


def test_doctor_structure_without_hard_fail_on_image():
    root = repo_root(Path(__file__).resolve())
    problems = doctor(root)
    hard = [p for p in problems if "mysql:8.0 not present" not in p]
    # structure should be clean for live cases
    assert hard == [], hard
