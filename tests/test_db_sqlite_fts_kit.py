import json

from db_sqlite_fts_kit import FTSIndex
from db_sqlite_fts_kit.cli import main


def make_index():
    index = FTSIndex()
    index.add_many(
        [
            {"rowid": 1, "title": "SQLite indexing", "body": "How sqlite fts5 indexes text"},
            {"rowid": 2, "title": "Cooking pasta", "body": "Boil water salt pasta"},
            {"rowid": 3, "title": "SQLite WAL mode", "body": "wal sqlite concurrency tuning"},
        ]
    )
    return index


def test_search_ranking_and_snippets():
    with make_index() as index:
        results = index.search("sqlite")
        assert {r["rowid"] for r in results} == {1, 3}
        assert any("<<" in r["snippet"] for r in results)
        assert index.count() == 3
        index.delete(2)
        assert index.count() == 2


def test_column_search_and_weights():
    with make_index() as index:
        results = index.search_column("title", "WAL")
        assert [r["rowid"] for r in results] == [3]
        weighted = index.search("sqlite", weights={"title": 10.0, "body": 1.0})
        assert weighted


def test_cli(capsys):
    assert main(["sqlite", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 2
