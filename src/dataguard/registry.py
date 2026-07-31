"""Multi-case registry: filesystem discovery + optional registry.yaml metadata."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dataguard import paths as paths_mod

try:
    import yaml  # type: ignore
except ImportError:  # stdlib fallback: minimal YAML subset not required
    yaml = None  # type: ignore


@dataclass
class CaseMeta:
    case_id: str
    database: str
    intent: str = ""
    depends_on: list[str] = field(default_factory=list)
    on_disk: bool = False


def registry_path(root: Path | None = None) -> Path:
    r = root or paths_mod.repo_root()
    return paths_mod.cases_dir(r) / "registry.yaml"


def _parse_simple_registry(text: str) -> dict[str, Any]:
    """Minimal YAML-ish parse for our fixed schema without PyYAML dependency."""
    cases: dict[str, dict[str, Any]] = {}
    current: str | None = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.startswith("  ") and not line.startswith("    ") and line.strip().endswith(":"):
            # case id line: "  case-foo:"
            current = line.strip()[:-1]
            cases[current] = {"depends_on": []}
            continue
        if current and line.startswith("    "):
            key, _, val = line.strip().partition(":")
            key = key.strip()
            val = val.strip()
            if key == "depends_on":
                if val in ("", "[]"):
                    cases[current]["depends_on"] = []
                else:
                    # [a, b]
                    inner = val.strip("[]")
                    cases[current]["depends_on"] = [
                        x.strip().strip("'\"") for x in inner.split(",") if x.strip()
                    ]
            else:
                cases[current][key] = val.strip("'\"")
    return {"cases": cases}


def load_registry(root: Path | None = None) -> dict[str, CaseMeta]:
    r = root or paths_mod.repo_root()
    disk_ids = set(paths_mod.list_case_ids(r))
    meta: dict[str, CaseMeta] = {}

    path = registry_path(r)
    file_cases: dict[str, Any] = {}
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        if yaml is not None:
            data = yaml.safe_load(text) or {}
            file_cases = data.get("cases") or {}
        else:
            data = _parse_simple_registry(text)
            file_cases = data.get("cases") or {}

    all_ids = sorted(disk_ids | set(file_cases.keys()))
    for case_id in all_ids:
        f = file_cases.get(case_id) or {}
        if not isinstance(f, dict):
            f = {}
        db = f.get("database") or paths_mod.case_database(case_id)
        deps = f.get("depends_on") or []
        if not isinstance(deps, list):
            deps = []
        meta[case_id] = CaseMeta(
            case_id=case_id,
            database=str(db),
            intent=str(f.get("intent") or ""),
            depends_on=[str(d) for d in deps],
            on_disk=case_id in disk_ids,
        )
    return meta


def resolve_database(case_id: str, root: Path | None = None) -> str:
    meta = load_registry(root)
    if case_id in meta:
        return meta[case_id].database
    return paths_mod.case_database(case_id)


def doctor(root: Path | None = None) -> list[str]:
    """Return list of problems (empty = healthy)."""
    r = root or paths_mod.repo_root()
    problems: list[str] = []

    compose = r / "deploy" / "compose.yml"
    if not compose.is_file():
        problems.append("missing deploy/compose.yml")

    conf = r / "conf" / "core" / "my.cnf"
    if not conf.is_file():
        problems.append("missing conf/core/my.cnf")

    if not registry_path(r).is_file():
        problems.append("missing sql/cases/registry.yaml")

    meta = load_registry(r)
    if not any(m.on_disk for m in meta.values()):
        problems.append("no cases on disk under sql/cases/")

    for case_id, m in sorted(meta.items()):
        if not m.on_disk:
            problems.append(f"{case_id}: in registry but not on disk")
            continue
        mig = paths_mod.case_dir(case_id, r) / "migrations"
        if not mig.is_dir() or not any(mig.glob("*.sql")):
            problems.append(f"{case_id}: missing migrations/*.sql")
        for dep in m.depends_on:
            if dep not in meta or not meta[dep].on_disk:
                problems.append(f"{case_id}: missing dependency {dep}")

    # docker image optional check (non-fatal offline note as problem)
    import subprocess

    img = subprocess.run(
        ["docker", "image", "inspect", "mysql:8.0"],
        capture_output=True,
    )
    if img.returncode != 0:
        problems.append("image mysql:8.0 not present (set DATAGUARD_ALLOW_PULL=1 to pull)")

    return problems
