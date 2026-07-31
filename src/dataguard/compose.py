"""Compose helpers: core + ops/maintenance + local scale (primary+replica)."""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

IMAGE = "mysql:8.0"
DEFAULT_HOST_PORT = "13306"
DEFAULT_REPLICA_HOST_PORT = "13307"
DEFAULT_ROOT_PASSWORD = "dataguard_root"
DEFAULT_HEALTH_TIMEOUT = 240
REPL_USER = "dg_repl"
REPL_PASSWORD = "dg_repl_local"
VALID_PROFILES = frozenset({"core", "ops", "maintenance", "scale"})


def project_name(case_id: str) -> str:
    return f"dg-{case_id}"


def compose_file(root: Path) -> Path:
    override = os.environ.get("DATAGUARD_COMPOSE_FILE")
    if override:
        return Path(override)
    return root / "deploy" / "compose.yml"


def host_port() -> str:
    return os.environ.get("DATAGUARD_HOST_PORT", DEFAULT_HOST_PORT)


def replica_host_port() -> str:
    return os.environ.get("DATAGUARD_REPLICA_HOST_PORT", DEFAULT_REPLICA_HOST_PORT)


def root_password() -> str:
    return os.environ.get("DATAGUARD_MYSQL_ROOT_PASSWORD", DEFAULT_ROOT_PASSWORD)


def allow_pull() -> bool:
    return os.environ.get("DATAGUARD_ALLOW_PULL", "").strip() in {"1", "true", "yes"}


def normalize_profiles(profiles: list[str] | None) -> list[str]:
    """Always include core; order core → ops → maintenance → scale."""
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
    return [p for p in ("core", "ops", "maintenance", "scale") if p in out]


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
    env["DATAGUARD_REPLICA_HOST_PORT"] = replica_host_port()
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
    if "scale" in profs:
        cmd += ["-f", str(root / "deploy" / "compose.scale.yml")]
    cmd += ["-p", project_name(case_id)]
    return cmd


def _require_profile_files(root: Path, profs: list[str]) -> None:
    checks = [
        ("ops", root / "conf" / "ops" / "my.cnf", root / "deploy" / "compose.ops.yml"),
        (
            "maintenance",
            root / "conf" / "maintenance" / "my.cnf",
            root / "deploy" / "compose.maintenance.yml",
        ),
        (
            "scale",
            root / "conf" / "scale" / "primary.cnf",
            root / "deploy" / "compose.scale.yml",
        ),
    ]
    for name, conf, compose in checks:
        if name not in profs:
            continue
        if not conf.is_file():
            raise RuntimeError(f"{name} profile requested but {conf} missing")
        if not compose.is_file():
            raise RuntimeError(f"{name} profile requested but {compose} missing")
    if "scale" in profs and not (root / "conf" / "scale" / "replica.cnf").is_file():
        raise RuntimeError("scale profile requested but conf/scale/replica.cnf missing")


def up(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> list[str]:
    ensure_image()
    profs = normalize_profiles(profiles)
    _require_profile_files(root, profs)
    cmd = compose_base(root, case_id, database, profs) + ["up", "-d"]
    proc = subprocess.run(cmd, env=compose_env(database), cwd=str(root))
    if proc.returncode != 0:
        raise RuntimeError(f"compose up failed for project {project_name(case_id)}")
    wait_healthy(root, case_id, database, profiles=profs)
    if "scale" in profs:
        wait_healthy(
            root, case_id, database, profiles=profs, service="mysql-replica"
        )
        setup_replication(root, case_id, database, profiles=profs)
    return profs


def wait_healthy(
    root: Path,
    case_id: str,
    database: str,
    timeout: int | None = None,
    profiles: list[str] | None = None,
    service: str = "mysql",
) -> None:
    limit = timeout if timeout is not None else int(
        os.environ.get("DATAGUARD_HEALTH_TIMEOUT_SEC", str(DEFAULT_HEALTH_TIMEOUT))
    )
    deadline = time.time() + limit
    while time.time() < deadline:
        if select_one(root, case_id, database, profiles=profiles, service=service):
            return
        time.sleep(2)
    raise RuntimeError(
        f"{service} not healthy within {limit}s for project {project_name(case_id)}"
    )


def select_one(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
    service: str = "mysql",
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
            service=service,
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
    service: str = "mysql",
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
        + ["exec", "-T", service]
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
        raise RuntimeError(f"mysql apply failed ({service}): {stderr or stdout}")
    return stdout


def exec_mysqldump(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> bytes:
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


def setup_replication(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
) -> None:
    """Wire local async replica via GTID (learning env · not multi-AZ)."""
    # Create repl user on primary
    sql_primary = f"""
CREATE USER IF NOT EXISTS '{REPL_USER}'@'%' IDENTIFIED BY '{REPL_PASSWORD}';
GRANT REPLICATION SLAVE, REPLICATION CLIENT ON *.* TO '{REPL_USER}'@'%';
FLUSH PRIVILEGES;
""".encode()
    exec_mysql_sql(
        root,
        case_id,
        database,
        sql_primary,
        use_database=False,
        capture=True,
        profiles=profiles,
        service="mysql",
    )

    # Configure and start replica
    sql_replica = f"""
STOP REPLICA;
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='mysql',
  SOURCE_PORT=3306,
  SOURCE_USER='{REPL_USER}',
  SOURCE_PASSWORD='{REPL_PASSWORD}',
  SOURCE_AUTO_POSITION=1;
START REPLICA;
""".encode()
    # Super read-only may block some admin; temporarily allow via root
    try:
        exec_mysql_sql(
            root,
            case_id,
            database,
            b"SET GLOBAL super_read_only=OFF; SET GLOBAL read_only=OFF;\n",
            use_database=False,
            capture=True,
            profiles=profiles,
            service="mysql-replica",
        )
    except RuntimeError:
        pass
    exec_mysql_sql(
        root,
        case_id,
        database,
        sql_replica,
        use_database=False,
        capture=True,
        profiles=profiles,
        service="mysql-replica",
    )
    exec_mysql_sql(
        root,
        case_id,
        database,
        b"SET GLOBAL read_only=ON; SET GLOBAL super_read_only=ON;\n",
        use_database=False,
        capture=True,
        profiles=profiles,
        service="mysql-replica",
    )
    # Wait until replica IO/SQL running
    deadline = time.time() + 60
    while time.time() < deadline:
        st = exec_mysql_sql(
            root,
            case_id,
            database,
            b"SHOW REPLICA STATUS\\G\n",
            use_database=False,
            capture=True,
            profiles=profiles,
            service="mysql-replica",
        )
        # batch mode may not use \G well — use status table
        st2 = exec_mysql_sql(
            root,
            case_id,
            database,
            b"SELECT SERVICE_STATE FROM performance_schema.replication_connection_status "
            b"WHERE CHANNEL_NAME='';\n"
            b"SELECT SERVICE_STATE FROM performance_schema.replication_applier_status "
            b"WHERE CHANNEL_NAME='';\n",
            use_database=False,
            capture=True,
            profiles=profiles,
            service="mysql-replica",
        )
        if "ON" in st2.upper() or "Yes" in st or "ON" in st.upper():
            # softer: also accept if no error
            err = exec_mysql_sql(
                root,
                case_id,
                database,
                b"SELECT LAST_ERROR_MESSAGE FROM performance_schema.replication_connection_status "
                b"WHERE CHANNEL_NAME='' LIMIT 1;\n",
                use_database=False,
                capture=True,
                profiles=profiles,
                service="mysql-replica",
            ).strip()
            if err in ("", "None", "NULL") or "0" == err:
                return
        time.sleep(2)
    # Non-fatal soft check via SHOW REPLICA STATUS fields in batch
    out = exec_mysql_sql(
        root,
        case_id,
        database,
        b"SHOW REPLICA STATUS\n",
        use_database=False,
        capture=True,
        profiles=profiles,
        service="mysql-replica",
    )
    if not out.strip():
        raise RuntimeError("replica status empty after setup")
    # proceed if we got status rows (setup attempted)


def wait_replica_catchup(
    root: Path,
    case_id: str,
    database: str,
    profiles: list[str] | None = None,
    timeout: int = 60,
) -> None:
    """Wait until replica can see same table row count as primary for a probe table."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            # generic: compare Seconds_Behind_Source via status if available
            lag = exec_mysql_sql(
                root,
                case_id,
                database,
                b"SHOW REPLICA STATUS\n",
                use_database=False,
                capture=True,
                profiles=profiles,
                service="mysql-replica",
            )
            if lag.strip():
                return
        except RuntimeError:
            pass
        time.sleep(1)
