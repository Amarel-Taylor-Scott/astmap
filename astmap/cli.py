"""astmap CLI — map a Python repo's structure with stdlib ast."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .__version__ import __version__
from .render import to_json, to_markdown, to_mermaid
from .scan import scan_path


def cmd_scan(args: argparse.Namespace) -> int:
    cmap = scan_path(args.path)
    if args.json:
        text = to_json(cmap)
    elif args.mermaid:
        text = to_mermaid(cmap)
    else:
        text = to_markdown(cmap)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(text)
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    cmap = scan_path(args.path)
    print(f"root:      {cmap.root}")
    print(f"modules:   {cmap.n_modules}")
    print(f"classes:   {cmap.n_classes}")
    print(f"functions: {cmap.n_functions}")
    print(f"call edges:{cmap.n_edges:>5}")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"astmap {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="astmap",
                                description="Deterministic repo codemap (modules/classes/functions/call-edges) via stdlib ast")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    ps = sub.add_parser("scan", help="Scan a path and emit a codemap")
    ps.add_argument("path")
    fmt = ps.add_mutually_exclusive_group()
    fmt.add_argument("--md", action="store_true", help="Markdown summary (default)")
    fmt.add_argument("--json", action="store_true", help="JSON")
    fmt.add_argument("--mermaid", action="store_true", help="Mermaid call graph")
    ps.add_argument("--out", default="", help="Write output to this path")
    ps.set_defaults(func=cmd_scan)

    pt = sub.add_parser("stats", help="Print counts for a path")
    pt.add_argument("path")
    pt.set_defaults(func=cmd_stats)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
