import json

from db_inverted_index import InvertedIndex, decode_postings, encode_postings
from db_inverted_index.cli import main


def test_postings_roundtrip():
    encoded = encode_postings([1, 5, 9, 300])
    assert decode_postings(encoded) == [1, 5, 9, 300]
    assert len(encoded) < 8


def test_boolean_queries_and_persistence(tmp_path):
    index = InvertedIndex(tmp_path / "idx")
    index.add_many(
        [
            (1, "sqlite wal mode tuning"),
            (2, "sqlite fts search indexes text"),
            (3, "cooking pasta in salted water"),
        ]
    )
    assert index.search("sqlite") == [1, 2]
    assert index.search_all(["sqlite", "fts"]) == [2]
    assert index.search_any(["wal", "pasta"]) == [1, 3]
    assert index.search_not("sqlite", "wal") == [2]
    reopened = InvertedIndex(tmp_path / "idx")
    assert reopened.search("sqlite") == [1, 2]


def test_cli(tmp_path, capsys):
    db = str(tmp_path / "cli-idx")
    assert main(["--db", db, "sqlite", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == [1, 2]
