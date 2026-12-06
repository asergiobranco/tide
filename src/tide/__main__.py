# SPDX-FileCopyrightText: 2026-present asergio.branco <asergio.branco@localhost.local>
#
# SPDX-License-Identifier: MIT
"""CLI entry point for text-ide."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="textual-ide",
        description="A terminal-based IDE built with Textual.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Folder or file to open (default: current directory)",
    )
    args = parser.parse_args(argv)

    target = Path(args.path).resolve()
    if not target.exists():
        print(f"Error: path does not exist: {target}", file=sys.stderr)
        return 1

    from .app import TextIDE

    app = TextIDE(path=target)
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
