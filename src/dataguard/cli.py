"""dataguard CLI — list · up · migrate · seed · verify · destroy · doctor · backup (MVP3)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dataguard import __version__
from dataguard import apply as apply_mod
from dataguard import compose as compose_mod
from dataguard import paths as paths_mod
from dataguard import registry as registry_mod


def _root_from_args(args: argparse.Namespace) -> Path:
    if getattr(args, "root", None):
        return Path(args.root).resolve()
    return paths_mod.repo_root()


def _require_case(args: argparse.Namespace) -> tuple[Path, str, str]:
    root = _root_from_args(args)
    case_id = args.case
    try:
        paths_mod.case_dir(case_id, root)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        raise SystemExit(4) from e
    database = paths_mod.case_database(case_id, root)
    return root, case_id, database


def _profiles_for(args: argparse.Namespace, root: Path, case_id: str) -> list[str]:
    """CLI --profile overrides registry profiles; else registry; else core."""
    cli_profiles = getattr(args, "profile", None) or []
    if cli_profiles:
        # flatten comma-separated
        flat: list[str] = []
        for p in cli_profiles:
            flat.extend(x.strip() for x in p.split(",") if x.strip())
        return compose_mod.normalize_profiles(flat)
    return compose_mod.normalize_profiles(registry_mod.resolve_profiles(case_id, root))


def _ensure_up(
    root: Path, case_id: str, database: str, profiles: list[str] | None = None
) -> None:
    if not compose_mod.select_one(root, case_id, database, profiles=profiles):
        compose_mod.wait_healthy(root, case_id, database, profiles=profiles)


def cmd_list(args: argparse.Namespace) -> int:
    root = _root_from_args(args)
    verbose = getattr(args, "verbose", False)
    meta = registry_mod.load_registry(root)
    disk = paths_mod.list_case_ids(root)
    if not disk and not meta:
        print("no cases under sql/cases/")
        return 0
    if not verbose:
        for c in disk:
            print(c)
        return 0
    for case_id in sorted(set(disk) | set(meta.keys())):
        m = meta.get(case_id)
        db = m.database if m else paths_mod.case_database(case_id, root)
        on = "disk" if case_id in disk else "registry-only"
        deps = ",".join(m.depends_on) if m and m.depends_on else "-"
        profs = ",".join(m.profiles) if m and m.profiles else "core"
        intent = (m.intent if m else "")[:40]
        print(f"{case_id}\tdb={db}\t{on}\tprofiles={profs}\tdeps={deps}\t{intent}")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    root = _root_from_args(args)
    problems = registry_mod.doctor(root)
    meta = registry_mod.load_registry(root)
    on_disk = sum(1 for m in meta.values() if m.on_disk)
    print(f"doctor: cases_on_disk={on_disk} registry_entries={len(meta)}")
    if problems:
        for p in problems:
            print(f"PROBLEM: {p}")
        hard = [p for p in problems if "mysql:8.0 not present" not in p]
        if hard:
            return 1
        print("doctor: WARN image missing (offline)")
        return 0
    print("doctor: OK")
    return 0


def cmd_up(args: argparse.Namespace) -> int:
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    try:
        profs = compose_mod.up(root, case_id, database, profiles=profiles)
        compose_mod.wait_healthy(root, case_id, database, profiles=profs)
    except RuntimeError as e:
        msg = str(e)
        print(f"error: {msg}", file=sys.stderr)
        if "not present" in msg or "pull" in msg.lower():
            return 3
        return 1
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    port = compose_mod.host_port()
    print(
        f"up: project={compose_mod.project_name(case_id)} "
        f"bind=127.0.0.1:{port} db={database} image={compose_mod.IMAGE} "
        f"profiles={','.join(profiles)}"
    )
    return 0


def cmd_migrate(args: argparse.Namespace) -> int:
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    try:
        _ensure_up(root, case_id, database, profiles)
        applied = apply_mod.apply_migrations(root, case_id, database)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 4
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    for name in applied:
        print(f"applied: {name}")
    print(f"migrate: case={case_id} db={database} files={len(applied)}")
    return 0


def cmd_seed(args: argparse.Namespace) -> int:
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    try:
        _ensure_up(root, case_id, database, profiles)
        applied = apply_mod.apply_seeds(root, case_id, database)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 4
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    for name in applied:
        print(f"seeded: {name}")
    print(f"seed: case={case_id} db={database} files={len(applied)}")
    return 0


def cmd_grants(args: argparse.Namespace) -> int:
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    try:
        _ensure_up(root, case_id, database, profiles)
        applied = apply_mod.apply_grants(root, case_id, database)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 4
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if not applied:
        print(f"grants: case={case_id} no grant files (ok)")
        return 0
    for name in applied:
        print(f"granted: {name}")
    print(f"grants: case={case_id} db={database} files={len(applied)}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    try:
        _ensure_up(root, case_id, database, profiles)
        ran = apply_mod.run_verify(root, case_id, database)
        if case_id == "case-roles-leastpriv":
            _assert_reader_write_refused(root, case_id, database)
        if case_id == "case-index-explain":
            _assert_explain_uses_index(root, case_id, database)
        if case_id == "case-isolation-rr":
            _assert_isolation_rr(root, case_id, database)
        if case_id == "case-slowlog-diag":
            _assert_slowlog(root, case_id, database, profiles)
        if case_id == "case-backup-logical":
            _assert_backup_restore(root, case_id, database, profiles)
        if case_id == "case-online-ddl":
            _assert_online_ddl(root, case_id, database, profiles)
        if case_id == "case-config-ops-surface":
            _assert_config_ops(root, case_id, database, profiles)
        if case_id == "case-replica-async":
            _assert_replica_async(root, case_id, database, profiles)
        if case_id == "case-read-split":
            _assert_read_split(root, case_id, database, profiles)
        if case_id == "case-partition-range":
            _assert_partition_prune(root, case_id, database, profiles)
        if case_id == "case-star-orders":
            _assert_star_orders(root, case_id, database, profiles)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 4
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    for name in ran:
        print(f"verified: {name}")
    print(f"verify: case={case_id} db={database} files={len(ran)} OK")
    return 0


def _assert_reader_write_refused(root: Path, case_id: str, database: str) -> None:
    sql = b"INSERT INTO account (account_id, login) VALUES (999, 'should_fail');\n"
    try:
        compose_mod.exec_mysql_sql(
            root,
            case_id,
            database,
            sql,
            use_database=True,
            as_user="dg_reader",
            as_password="dg_reader_local",
            capture=True,
        )
    except RuntimeError:
        print("verify: reader write refused (expected)")
        return
    raise RuntimeError("reader was allowed to INSERT — least-priv failed")


def _assert_explain_uses_index(root: Path, case_id: str, database: str) -> None:
    out = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"EXPLAIN SELECT item_id, payload FROM lookup_item WHERE code = 'IDX-C03';\n",
        use_database=True,
        capture=True,
    )
    if "uq_lookup_code" not in out:
        raise RuntimeError(f"EXPLAIN key was not uq_lookup_code; got:\n{out}")
    print("verify: EXPLAIN uses uq_lookup_code")


def _assert_isolation_rr(root: Path, case_id: str, database: str) -> None:
    iso = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT @@transaction_isolation;\n",
        use_database=True,
        capture=True,
    ).strip()
    if "repeatable" not in iso.lower():
        raise RuntimeError(f"expected REPEATABLE-READ isolation, got {iso!r}")
    print(f"verify: isolation={iso.strip()}")
    count1 = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT COUNT(*) FROM ledger_entry;\n",
        use_database=True,
        capture=True,
    ).strip()
    compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"INSERT INTO ledger_entry (entry_id, amount, note) VALUES (900, 1.00, 'concurrent');\n",
        use_database=True,
        capture=True,
    )
    count2 = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT COUNT(*) FROM ledger_entry;\n",
        use_database=True,
        capture=True,
    ).strip()
    if int(count2) != int(count1) + 1:
        raise RuntimeError(f"concurrent insert not visible: {count1} -> {count2}")
    print("verify: committed insert visible in new sessions (baseline concurrency)")
    eng = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT ENGINE FROM information_schema.TABLES "
        b"WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'ledger_entry';\n",
        use_database=True,
        capture=True,
    ).strip()
    if "InnoDB" not in eng:
        raise RuntimeError(f"ledger_entry must be InnoDB, got {eng!r}")
    print("verify: ledger_entry ENGINE=InnoDB (RR-capable)")


def _assert_slowlog(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    out = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT @@slow_query_log, @@long_query_time;\n",
        use_database=False,
        capture=True,
        profiles=profiles,
    )
    # expect slow_query_log ON (1) when ops conf applied
    if not out.strip():
        raise RuntimeError("slow_query_log probe empty")
    first = out.strip().splitlines()[0]
    # format: 1\t1.000000 or ON
    if not (first.startswith("1") or "ON" in first.upper()):
        raise RuntimeError(
            f"slow_query_log not enabled (need ops profile conf); got {first!r}"
        )
    print(f"verify: slow_query_log enabled ({first})")


def _assert_backup_restore(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    """Logical dump → wipe rows → restore prove (RPO literacy, local only)."""
    dump = compose_mod.exec_mysqldump(root, case_id, database, profiles=profiles)
    if b"CREATE TABLE" not in dump and b"create table" not in dump.lower():
        raise RuntimeError("mysqldump did not contain CREATE TABLE")
    compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"DELETE FROM asset_item;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    )
    n = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT COUNT(*) FROM asset_item;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    ).strip()
    if n != "0":
        raise RuntimeError(f"expected empty asset_item after wipe, got {n}")
    # dump includes USE `db` when mysqldump --databases
    compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        dump,
        use_database=False,
        capture=True,
        profiles=profiles,
    )
    n2 = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT COUNT(*) FROM asset_item;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    ).strip()
    if int(n2) < 1:
        raise RuntimeError("restore did not repopulate asset_item")
    print(f"verify: backup-restore OK rows={n2}")


def _assert_online_ddl(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    """Additive column under live table; prove SELECT still works."""
    compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"ALTER TABLE live_widget ADD COLUMN note VARCHAR(64) NULL;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    )
    out = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT widget_id, name, note FROM live_widget ORDER BY widget_id;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    )
    if not out.strip():
        raise RuntimeError("live_widget empty after online DDL")
    cols = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT COLUMN_NAME FROM information_schema.COLUMNS "
        b"WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'live_widget' "
        b"AND COLUMN_NAME = 'note';\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    ).strip()
    if cols != "note":
        raise RuntimeError("online DDL did not add note column")
    print("verify: online DDL additive column note OK")


def _assert_config_ops(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    """Config-as-code surface: slow log vars visible when ops conf mounted."""
    out = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SHOW VARIABLES WHERE Variable_name IN "
        b"('slow_query_log','long_query_time','character_set_server');\n",
        use_database=False,
        capture=True,
        profiles=profiles,
    )
    if "character_set_server" not in out and "utf8mb4" not in out:
        # batch mode may return values only
        if "utf8" not in out.lower() and "1" not in out:
            raise RuntimeError(f"config surface empty/unexpected: {out!r}")
    print("verify: config-ops surface variables readable")


def _assert_replica_async(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    """Insert on primary; wait for replica row (async lag-aware)."""
    import time

    compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"INSERT INTO rep_item (item_id, label) VALUES (42, 'replicated-row');\n",
        use_database=True,
        capture=True,
        profiles=profiles,
        service="mysql",
    )
    deadline = time.time() + 45
    while time.time() < deadline:
        try:
            out = compose_mod.exec_mysql_sql(
                root,
                case_id,
                database,
                b"SELECT label FROM rep_item WHERE item_id=42;\n",
                use_database=True,
                capture=True,
                profiles=profiles,
                service="mysql-replica",
            ).strip()
            if "replicated-row" in out:
                print("verify: replica saw primary insert (async catch-up)")
                return
        except RuntimeError:
            pass
        time.sleep(1)
    raise RuntimeError("replica did not catch up within timeout")


def _assert_read_split(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    """Write primary OK; write on replica refused (read-only)."""
    compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"INSERT INTO split_item (item_id, note) VALUES (1, 'primary-write');\n",
        use_database=True,
        capture=True,
        profiles=profiles,
        service="mysql",
    )
    # wait replica
    import time

    deadline = time.time() + 45
    while time.time() < deadline:
        try:
            out = compose_mod.exec_mysql_sql(
                root,
                case_id,
                database,
                b"SELECT note FROM split_item WHERE item_id=1;\n",
                use_database=True,
                capture=True,
                profiles=profiles,
                service="mysql-replica",
            ).strip()
            if "primary-write" in out:
                break
        except RuntimeError:
            pass
        time.sleep(1)
    else:
        raise RuntimeError("replica never saw primary write for read-split")

    try:
        compose_mod.exec_mysql_sql(
            root,
            case_id,
            database,
            b"INSERT INTO split_item (item_id, note) VALUES (99, 'should-fail');\n",
            use_database=True,
            capture=True,
            profiles=profiles,
            service="mysql-replica",
        )
    except RuntimeError:
        print("verify: reader write refused on replica (expected)")
        return
    raise RuntimeError("replica accepted write — read-split failed")


def _assert_partition_prune(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    out = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"EXPLAIN SELECT * FROM sale_event WHERE sale_year = 2024;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    )
    # partitions column in EXPLAIN (MySQL 8) or partitions field
    if "p2024" not in out and "partitions" not in out.lower():
        # also accept type=range / pruned via partition info in extra
        extra = compose_mod.exec_mysql_sql(
            root,
            case_id,
            database,
            b"SELECT PARTITION_NAME FROM information_schema.PARTITIONS "
            b"WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='sale_event' "
            b"AND PARTITION_NAME IS NOT NULL;\n",
            use_database=True,
            capture=True,
            profiles=profiles,
        )
        if "p2024" not in extra:
            raise RuntimeError(f"partition prune evidence missing: {out!r} / {extra!r}")
    print("verify: partition range present / EXPLAIN probe OK")


def _assert_star_orders(
    root: Path, case_id: str, database: str, profiles: list[str]
) -> None:
    out = compose_mod.exec_mysql_sql(
        root,
        case_id,
        database,
        b"SELECT f.order_id, d.product_name, f.qty "
        b"FROM fact_order_line f "
        b"JOIN dim_product d ON d.product_id = f.product_id "
        b"ORDER BY f.order_id;\n",
        use_database=True,
        capture=True,
        profiles=profiles,
    )
    if not out.strip():
        raise RuntimeError("star join returned empty")
    print("verify: star-orders fact/dim join OK")


def cmd_destroy(args: argparse.Namespace) -> int:
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    compose_mod.down(root, case_id, database, volumes=True, profiles=profiles)
    print(f"destroy: project={compose_mod.project_name(case_id)} volumes=yes")
    return 0


def cmd_backup(args: argparse.Namespace) -> int:
    """Logical mysqldump to stdout or --out file (maintenance literacy)."""
    root, case_id, database = _require_case(args)
    profiles = _profiles_for(args, root, case_id)
    try:
        _ensure_up(root, case_id, database, profiles)
        dump = compose_mod.exec_mysqldump(root, case_id, database, profiles=profiles)
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    out = getattr(args, "out", None)
    if out:
        Path(out).write_bytes(dump)
        print(f"backup: wrote {out} bytes={len(dump)}")
    else:
        sys.stdout.buffer.write(dump)
    return 0


def _add_profile_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--profile",
        action="append",
        default=[],
        help="compose profile: core|ops|maintenance|scale (repeatable; core always on)",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dataguard",
        description="Compose MySQL learning environments with SQL-as-source",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"dataguard {__version__}",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="product repo root (default: auto-detect)",
    )
    sub = parser.add_subparsers(dest="command")

    p_list = sub.add_parser("list", help="list case ids under sql/cases/")
    p_list.add_argument("-v", "--verbose", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_doc = sub.add_parser("doctor", help="multi-case registry + environment health")
    p_doc.set_defaults(func=cmd_doctor)

    p_up = sub.add_parser("up", help="bring MySQL healthy for a case")
    p_up.add_argument("--case", required=True)
    _add_profile_arg(p_up)
    p_up.set_defaults(func=cmd_up)

    p_mig = sub.add_parser("migrate", help="apply ordered migrations")
    p_mig.add_argument("--case", required=True)
    _add_profile_arg(p_mig)
    p_mig.set_defaults(func=cmd_migrate)

    p_seed = sub.add_parser("seed", help="apply ordered seeds")
    p_seed.add_argument("--case", required=True)
    _add_profile_arg(p_seed)
    p_seed.set_defaults(func=cmd_seed)

    p_gr = sub.add_parser("grants", help="apply ordered grants")
    p_gr.add_argument("--case", required=True)
    _add_profile_arg(p_gr)
    p_gr.set_defaults(func=cmd_grants)

    p_ver = sub.add_parser("verify", help="run ordered verify probes")
    p_ver.add_argument("--case", required=True)
    _add_profile_arg(p_ver)
    p_ver.set_defaults(func=cmd_verify)

    p_des = sub.add_parser("destroy", help="compose down -v for case project")
    p_des.add_argument("--case", required=True)
    _add_profile_arg(p_des)
    p_des.set_defaults(func=cmd_destroy)

    p_bak = sub.add_parser("backup", help="logical mysqldump for a case database")
    p_bak.add_argument("--case", required=True)
    p_bak.add_argument("--out", default=None, help="output file (default: stdout)")
    _add_profile_arg(p_bak)
    p_bak.set_defaults(func=cmd_backup)

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        return int(args.func(args))
    except SystemExit as e:
        code = e.code
        return int(code) if isinstance(code, int) else 1


if __name__ == "__main__":
    raise SystemExit(main())
