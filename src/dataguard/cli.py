"""dataguard CLI — list · up · migrate (MVP0)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dataguard import __version__
from dataguard import apply as apply_mod
from dataguard import compose as compose_mod
from dataguard import paths as paths_mod


def _root_from_args(args: argparse.Namespace) -> Path:
    if getattr(args, "root", None):
        return Path(args.root).resolve()
    return paths_mod.repo_root()


def cmd_list(args: argparse.Namespace) -> int:
    root = _root_from_args(args)
    cases = paths_mod.list_case_ids(root)
    if not cases:
        print("no cases under sql/cases/")
        return 0
    for c in cases:
        print(c)
    return 0


def cmd_up(args: argparse.Namespace) -> int:
    root = _root_from_args(args)
    case_id = args.case
    try:
        paths_mod.case_dir(case_id, root)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 4
    database = paths_mod.case_database(case_id)
    try:
        compose_mod.up(root, case_id, database)
        compose_mod.wait_healthy(root, case_id, database)
    except RuntimeError as e:
        msg = str(e)
        print(f"error: {msg}", file=sys.stderr)
        if "not present" in msg or "pull" in msg.lower():
            return 3
        return 1
    port = compose_mod.host_port()
    print(
        f"up: project={compose_mod.project_name(case_id)} "
        f"bind=127.0.0.1:{port} db={database} image={compose_mod.IMAGE}"
    )
    return 0


def cmd_migrate(args: argparse.Namespace) -> int:
    root = _root_from_args(args)
    case_id = args.case
    try:
        paths_mod.case_dir(case_id, root)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 4
    database = paths_mod.case_database(case_id)
    try:
        # ensure reachable
        if not compose_mod._select_one(root, case_id, database):
            compose_mod.wait_healthy(root, case_id, database)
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
    p_list.set_defaults(func=cmd_list)

    p_up = sub.add_parser("up", help="bring core MySQL healthy for a case")
    p_up.add_argument("--case", required=True, help="case id")
    p_up.set_defaults(func=cmd_up)

    p_mig = sub.add_parser("migrate", help="apply ordered migrations for a case")
    p_mig.add_argument("--case", required=True, help="case id")
    p_mig.set_defaults(func=cmd_migrate)

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
