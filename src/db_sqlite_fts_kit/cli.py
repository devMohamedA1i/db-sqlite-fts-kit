"""CLI for db-sqlite-fts-kit."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import FTSIndex


def build_parser():
    p = argparse.ArgumentParser(prog="db-sqlite-fts-kit", description="FTS5 demo search.")
    p.add_argument("--db", default=":memory:")
    p.add_argument("query", nargs="?", default="sqlite")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


DEMO_DOCS = [
    {"rowid": 1, "title": "SQLite indexing", "body": "How sqlite fts5 indexes text"},
    {"rowid": 2, "title": "Cooking pasta", "body": "Boil water salt pasta"},
    {"rowid": 3, "title": "SQLite WAL mode", "body": "wal sqlite concurrency tuning"},
]


def main(argv=None):
    args = build_parser().parse_args(argv)
    with FTSIndex(args.db) as index:
        if index.count() == 0:
            index.add_many(DEMO_DOCS)
        results = index.search(args.query)
    print(
        json.dumps(results, indent=2)
        if args.json
        else "\n".join(f"{r['rowid']}: {r['snippet']}" for r in results) or "(none)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
