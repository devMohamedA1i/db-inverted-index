"""CLI for db-inverted-index."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import InvertedIndex


def build_parser():
    p = argparse.ArgumentParser(prog="db-inverted-index", description="Inverted index demo.")
    p.add_argument("--db", default=None)
    p.add_argument("terms", nargs="+", default=["sqlite"])
    p.add_argument("--mode", choices=["all", "any"], default="all")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


DEMO = [
    (1, "sqlite wal mode tuning"),
    (2, "sqlite fts search indexes text"),
    (3, "cooking pasta in salted water"),
]


def main(argv=None):
    args = build_parser().parse_args(argv)
    index = InvertedIndex(args.db)
    if not index.docs:
        index.add_many(DEMO)
    results = index.search_all(args.terms) if args.mode == "all" else index.search_any(args.terms)
    print(json.dumps(results, indent=2) if args.json else results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
