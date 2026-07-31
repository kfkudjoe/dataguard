"""Compose helpers for core MySQL + additive ops/maintenance profiles."""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

IMAGE = "mysql:8.0"
DEFAULT_HOST_PORT = "13306"
DEFAULT_ROOT_PASSWORD = "dataguard_root"
DEFAULT_HEALTH_TIMEOUT = 180
VALID_PROFILES = frozenset({"core", "ops", "maintenance"})


def project_name(case_id: str) -> str:
    return f"dg-{case_id}"


def compose_file(root: Path) -> Path:
    override = os.environ.get("DATAGUARD_COMPOSE_FILE")
    if override:
        return Path(override)
    return root / "deploy" / "compose.yml"


def host_port() -> str:
    return os.environ.get("DATAGUARD_HOST_PORT", DEFAULT_HOST_PORT)


def root_password() -> str:
    return os.environ.get("DATAGUARD_MYSQL_ROOT_PASSWORD", DEFAULT_ROOT_PASSWORD)


def allow_pull() -> bool:
    return os.environ.get("DATAGUARD_ALLOW_PULL", "").strip() in {"1", "true", "yes"}


def normalize_profiles(profiles: list[str] | None) -> list[str]:
    """Always include core; order core → ops → maintenance."""
    raw = profiles or ["core"]
    out: list[str] = ["core"]
    for p in raw:
        p = p.strip().lower()
        if not p or p == "core":
            continue
        if p not in VALID_PROFILES:
            raise ValueError(f"unknown profile {p!r}; valid: {sorted(VALID_PROFILES)}")
        if p not in out:
            out.append(p)
    # stable order
    ordered = [p for p in ("core", "ops", "maintenance") if p in out]
    return ordered


def ensure_image() -> None:
    inspect = subprocess.run(
        ["docker", "image", "inspect", IMAGE],
        capture_output=True,
        text=True,
    )
    if inspect.returncode == 0:
        return
    if not allow_pull():
        raise RuntimeError(
            f"image {IMAGE} not present; pull offline is refused. "
            f"Set DATAGUARD_ALLOW_PULL=1 to allow: docker pull {IMAGE}"
        )
    pull = subprocess.run(["docker", "pull", IMAGE], check=False)
    if pull.returncode != 0:
        raise RuntimeError(f"docker pull {IMAGE} failed")


def compose_env(database: str) -> dict[str, str]:
    env = os.environ.copy()
    env["DATAGUARD_HOST_PORT"] = host_port()
    env["DATAGUARD_MYSQL_ROOT_PASSWORD"] = root_password()
    env["DATAGUARD_MYSQL_DATABASE"] = database
    return env


def compose_base(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> list[str]:
    profs = normalize_profiles(profiles)
    cmd = ["docker", "compose", "-f", str(compose_file(root))]
    if "ops" in profs:
        cmd += ["-f", str(root / "deploy" / "compose.ops.yml")]
    if "maintenance" in profs:
        cmd += ["-f", str(root / "deploy" / "compose.maintenance.yml")]
    cmd += ["-p", project_name(case_id)]
    return cmd


def up(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> list[str]:
    ensure_image()
    profs = normalize_profiles(profiles)
    # profile conf files must exist when requested
    if "ops" in profs and not (root / "conf" / "ops" / "my.cnf").is_file():
        raise RuntimeError("ops profile requested but conf/ops/my.cnf missing")
    if "maintenance" in profs and not (root / "conf" / "maintenance" / "my.cnf").is_file():
        raise RuntimeError(
            "maintenance profile requested but conf/maintenance/my.cnf missing"
        )
    if "maintenance" in profs and not (
        root / "deploy" / "compose.maintenance.yml"
    ).is_file():
        raise RuntimeError("maintenance profile requested but deploy/compose.maintenance.yml missing")
    if "ops" in profs and not (root / "deploy" / "compose.ops.yml").is_file():
        raise RuntimeError("ops profile requested but deploy/compose.ops.yml missing")

    cmd = compose_base(root, case_id, database, profs) + ["up", "-d"]
    proc = subprocess.run(cmd, env=compose_env(database), cwd=str(root))
    if proc.returncode != 0:
        raise RuntimeError(f"compose up failed for project {project_name(case_id)}")
    return profs


def wait_healthy(
    root: Path,
    case_id: str,
    database: str,
    timeout: int | None = None,
    profiles: list[str] | None = None,
) -> None:
    limit = timeout if timeout is not None else int(
        os.environ.get("DATAGUARD_HEALTH_TIMEOUT_SEC", str(DEFAULT_HEALTH_TIMEOUT))
    )
    deadline = time.time() + limit
    while time.time() < deadline:
        if select_one(root, case_id, database, profiles=profiles):
            return
        time.sleep(2)
    raise RuntimeError(
        f"MySQL not healthy within {limit}s for project {project_name(case_id)}"
    )


def select_one(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> bool:
    try:
        exec_mysql_sql(
            root,
            case_id,
            database,
            b"SELECT 1",
            use_database=False,
            capture=True,
            profiles=profiles,
        )
        return True
    except RuntimeError:
        return False


def down(
    root: Path,
    case_id: str,
    database: str,
    volumes: bool = True,
    profiles: list[str] | None = None,
) -> None:
    cmd = compose_base(root, case_id, database, profiles) + ["down", "--remove-orphans"]
    if volumes:
        cmd.append("-v")
    subprocess.run(cmd, env=compose_env(database), cwd=str(root), check=False)


def exec_mysql_sql(
    root: Path,
    case_id: str,
    database: str,
    sql_bytes: bytes,
    *,
    use_database: bool = True,
    as_user: str | None = None,
    as_password: str | None = None,
    capture: bool = False,
    profiles: list[str] | None = None,
) -> str:
    user = as_user or "root"
    pw = as_password if as_password is not None else root_password()
    mysql_cmd = [
        "mysql",
        f"-u{user}",
        f"-p{pw}",
        "--batch",
        "--raw",
        "--skip-column-names",
    ]
    if use_database:
        mysql_cmd.extend(["-D", database])
    cmd = (
        compose_base(root, case_id, database, profiles)
        + ["exec", "-T", "mysql"]
        + mysql_cmd
    )
    proc = subprocess.run(
        cmd,
        input=sql_bytes,
        capture_output=True,
        env=compose_env(database),
        cwd=str(root),
    )
    stdout = (proc.stdout or b"").decode("utf-8", errors="replace")
    stderr = (proc.stderr or b"").decode("utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"mysql apply failed: {stderr or stdout}")
    return stdout


def exec_mysqldump(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> bytes:
    """Logical dump of one database (maintenance literacy)."""
    pw = root_password()
    cmd = compose_base(root, case_id, database, profiles) + [
        "exec",
        "-T",
        "mysql",
        "mysqldump",
        "-uroot",
        f"-p{pw}",
        "--single-transaction",
        "--routines",
        "--databases",
        database,
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        env=compose_env(database),
        cwd=str(root),
    )
    if proc.returncode != 0:
        err = (proc.stderr or b"").decode("utf-8", errors="replace")
        raise RuntimeError(f"mysqldump failed: {err}")
    return proc.stdout or b""
