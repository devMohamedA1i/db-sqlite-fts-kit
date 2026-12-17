# db-sqlite-fts-kit

Ergonomic SQLite FTS5 wrapper with BM25 column weights, highlighted snippets, column-scoped search, and row management. Written in Python for storage engines, SQLite internals, and caching, it runs locally and its test suite is fully testable offline.

## Problem

FTS5 raw SQL is fiddly: quoting, bm25 weights, snippet markers. This kit wraps it with a small typed API over any column set.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Search the demo index:

```bash
db-sqlite-fts-kit sqlite --json
```

3. Python API:

```bash
python3 -c "from db_sqlite_fts_kit import FTSIndex; i=FTSIndex(); i.add(1, title='Hello', body='world'); print(i.search('hello'))"
```

## Architecture

Tables are virtual FTS5 tables created per column list. Search orders by `bm25(table, weights...)`, snippets use `<< >>` markers, and column search uses `column : query` MATCH syntax.

## Usage

```python
from db_sqlite_fts_kit import FTSIndex

with FTSIndex("docs.db") as index:
    index.add(1, title="Intro", body="sqlite search")
    print(index.search("sqlite"))
```

CLI flags: optional positional `query`, `--db PATH`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
