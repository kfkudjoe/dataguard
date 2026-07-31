"""Compose helpers for core MySQL — full CLI wiring in feature/003."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

IMAGE = "mysql:8.0"
DEFAULT_HOST_PORT = "13306"
DEFAULT_ROOT_PASSWORD = "dataguard_root"
DEFAULT_HEALTH_TIMEOUT = 180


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


def ensure_image() -> None:
    """Fail-loud if mysql:8.0 is missing unless DATAGUARD_ALLOW_PULL=1."""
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


def compose_base(root: Path, case_id: str, database: str) -> list[str]:
    return [
        "docker",
        "compose",
        "-f",
        str(compose_file(root)),
        "-p",
        project_name(case_id),
    ]


def up(root: Path, case_id: str, database: str) -> None:
    ensure_image()
    cmd = compose_base(root, case_id, database) + ["up", "-d"]
    proc = subprocess.run(cmd, env=compose_env(database), cwd=str(root))
    if proc.returncode != 0:
        raise RuntimeError(f"compose up failed for project {project_name(case_id)}")


def wait_healthy(root: Path, case_id: str, database: str, timeout: int | None = None) -> None:
    import time

    limit = timeout if timeout is not None else int(
        os.environ.get("DATAGUARD_HEALTH_TIMEOUT_SEC", str(DEFAULT_HEALTH_TIMEOUT))
    )
    deadline = time.time() + limit
    base = compose_base(root, case_id, database)
    env = compose_env(database)
    while time.time() < deadline:
        # Prefer docker compose ps health when available
        ps = subprocess.run(
            base + ["ps", "--format", "json"],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(root),
        )
        if ps.returncode == 0 and "healthy" in (ps.stdout or "").lower():
            # Prove SELECT 1
            if _select_one(root, case_id, database):
                return
        elif _select_one(root, case_id, database):
            return
        time.sleep(2)
    raise RuntimeError(
        f"MySQL not healthy within {limit}s for project {project_name(case_id)}"
    )


def _select_one(root: Path, case_id: str, database: str) -> bool:
    pw = root_password()
    cmd = compose_base(root, case_id, database) + [
        "exec",
        "-T",
        "mysql",
        "mysql",
        "-uroot",
        f"-p{pw}",
        "-e",
        "SELECT 1",
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env=compose_env(database),
        cwd=str(root),
    )
    return proc.returncode == 0


def down(root: Path, case_id: str, database: str, volumes: bool = True) -> None:
    cmd = compose_base(root, case_id, database) + ["down", "--remove-orphans"]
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
) -> None:
    pw = root_password()
    mysql_cmd = [
        "mysql",
        "-uroot",
        f"-p{pw}",
    ]
    if use_database:
        mysql_cmd.extend(["-D", database])
    cmd = compose_base(root, case_id, database) + ["exec", "-T", "mysql"] + mysql_cmd
    proc = subprocess.run(
        cmd,
        input=sql_bytes,
        capture_output=True,
        env=compose_env(database),
        cwd=str(root),
    )
    if proc.returncode != 0:
        err = (proc.stderr or b"").decode("utf-8", errors="replace")
        out = (proc.stdout or b"").decode("utf-8", errors="replace")
        raise RuntimeError(f"mysql apply failed: {err or out}")
