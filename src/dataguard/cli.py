"""CLI entry — subcommands land fully in feature/003."""

from __future__ import annotations

import argparse
import sys

from dataguard import __version__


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
    sub = parser.add_subparsers(dest="command")

    # Placeholders until feature/003 wires real handlers
    sub.add_parser("list", help="list case ids under sql/cases/")
    p_up = sub.add_parser("up", help="bring core MySQL healthy for a case")
    p_up.add_argument("--case", required=True, help="case id")
    p_mig = sub.add_parser("migrate", help="apply ordered migrations for a case")
    p_mig.add_argument("--case", required=True, help="case id")

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    print(
        f"dataguard: command '{args.command}' not implemented until feature/003",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
