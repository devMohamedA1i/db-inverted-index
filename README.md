# db-inverted-index

Disk-backed inverted index with delta/varint-encoded posting lists and AND/OR/NOT boolean queries. A Python package for storage engines, SQLite internals, and caching that runs locally, with a test suite designed to pass completely offline.

## Problem

Text search needs term→documents maps, not scans. Postings delta-encode sorted doc ids into varints; boolean set algebra answers composite queries.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Search the demo index:

```bash
db-inverted-index sqlite --json
```

3. AND semantics:

```bash
db-inverted-index sqlite fts --mode all --json
```

## Architecture

Documents tokenize to lowercase alphanumerics; postings store sorted unique ids delta-varint encoded (hex on disk JSON). Queries intersect/union/difference posting sets.

## Usage

```python
from db_inverted_index import InvertedIndex

index = InvertedIndex("./idx")
index.add_document(1, "sqlite wal")
print(index.search("sqlite"))
```

CLI flags: positional `terms...`, `--db DIR`, `--mode {all,any}`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
