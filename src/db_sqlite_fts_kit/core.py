"""Ergonomic SQLite FTS5 wrapper with BM25 weights and snippets."""

from __future__ import annotations

import sqlite3


def _quote(identifier):
    return '"' + str(identifier).replace('"', '""') + '"'


class FTSIndex:
    def __init__(self, path=":memory:", table="docs", columns=("title", "body")):
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.table = str(table)
        self.columns = [str(c) for c in columns]
        cols = ", ".join(_quote(c) for c in self.columns)
        self.conn.execute(
            f"CREATE VIRTUAL TABLE IF NOT EXISTS {_quote(self.table)} USING fts5({cols})"
        )
        self.conn.commit()

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def add(self, rowid, **fields):
        cols = [c for c in self.columns if c in fields]
        if not cols:
            raise ValueError("no indexed fields provided")
        marks = ", ".join("?" for _ in cols)
        col_sql = ", ".join(_quote(c) for c in cols)
        with self.conn:
            self.conn.execute(
                f"INSERT INTO {_quote(self.table)}(rowid, {col_sql}) VALUES (?, {marks})",
                (int(rowid), *[str(fields[c]) for c in cols]),
            )

    def add_many(self, rows):
        for row in rows or []:
            row = dict(row)
            rowid = row.pop("rowid") if "rowid" in row else row.pop("id")
            cols = [c for c in self.columns if c in row]
            marks = ", ".join("?" for _ in cols)
            col_sql = ", ".join(_quote(c) for c in cols)
            with self.conn:
                self.conn.execute(
                    f"INSERT INTO {_quote(self.table)}(rowid, {col_sql}) VALUES (?, {marks})",
                    (int(rowid), *[str(row[c]) for c in cols]),
                )

    def search(self, query, limit=10, weights=None):
        weights = weights or {}
        weight_sql = ", ".join(str(float(weights.get(c, 1.0))) for c in self.columns)
        sql = (
            f"SELECT rowid, "
            f"snippet({_quote(self.table)}, 0, '<<', '>>', '...', 8) AS title_snippet, "
            f"bm25({_quote(self.table)}, {weight_sql}) AS score "
            f"FROM {_quote(self.table)} "
            f"WHERE {_quote(self.table)} MATCH ? "
            f"ORDER BY score LIMIT ?"
        )
        rows = self.conn.execute(sql, (str(query), int(limit))).fetchall()
        return [
            {"rowid": r["rowid"], "score": r["score"], "snippet": r["title_snippet"]} for r in rows
        ]

    def search_column(self, column, query, limit=10):
        if column not in self.columns:
            raise ValueError(f"unknown column: {column}")
        idx = self.columns.index(column)
        sql = (
            f"SELECT rowid, snippet({_quote(self.table)}, {idx}, '<<', '>>', '...', 8) AS snippet, "
            f"bm25({_quote(self.table)}) AS score "
            f"FROM {_quote(self.table)} WHERE {_quote(self.table)} MATCH ? ORDER BY score LIMIT ?"
        )
        # column-scoped MATCH syntax: column : query
        rows = self.conn.execute(
            sql.replace("MATCH ?", "MATCH ?"), (f"{column} : {query}", int(limit))
        ).fetchall()
        return [{"rowid": r["rowid"], "score": r["score"], "snippet": r["snippet"]} for r in rows]

    def delete(self, rowid):
        with self.conn:
            self.conn.execute(f"DELETE FROM {_quote(self.table)} WHERE rowid = ?", (int(rowid),))

    def rebuild(self):
        with self.conn:
            self.conn.execute(
                f"INSERT INTO {_quote(self.table)}({_quote(self.table)}) VALUES('rebuild')"
            )

    def count(self):
        return int(self.conn.execute(f"SELECT COUNT(*) FROM {_quote(self.table)}").fetchone()[0])
