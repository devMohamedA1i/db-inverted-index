"""Disk-backed inverted index with delta/varint posting lists and boolean queries."""

from __future__ import annotations

import json
import re
from pathlib import Path

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return _TOKEN.findall(str(text).lower())


def encode_postings(doc_ids):
    out = bytearray()
    prev = 0
    for doc_id in sorted(set(int(d) for d in doc_ids)):
        delta = doc_id - prev
        value = delta
        while True:
            byte = value & 0x7F
            value >>= 7
            if value:
                out.append(byte | 0x80)
            else:
                out.append(byte)
                break
        prev = doc_id
    return bytes(out)


def decode_postings(data):
    out = []
    current = 0
    shift = 0
    for byte in data or b"":
        current += (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
            continue
        out.append(current)
        shift = 0
        # delta decoding needs running total; handled below via rebuild
        current_delta = out[-1]
        out[-1] = (out[-2] if len(out) > 1 else 0) + current_delta if False else current_delta
    # Proper delta reconstruction:
    result = []
    total = 0
    raw = _decode_deltas(data)
    for delta in raw:
        total += delta
        result.append(total)
    return result


def _decode_deltas(data):
    out = []
    value = 0
    shift = 0
    for byte in data or b"":
        value |= (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
            continue
        out.append(value)
        value = 0
        shift = 0
    return out


class InvertedIndex:
    def __init__(self, directory=None):
        self.dir = Path(directory) if directory else None
        self.postings = {}
        self.docs = {}
        if self.dir:
            self.dir.mkdir(parents=True, exist_ok=True)
            self._load()

    def _load(self):
        meta = self.dir / "index.json"
        if meta.exists():
            data = json.loads(meta.read_text(encoding="utf-8"))
            self.docs = {int(k): v for k, v in data.get("docs", {}).items()}
            self.postings = {
                term: decode_postings(bytes.fromhex(blob))
                for term, blob in data.get("postings", {}).items()
            }

    def _save(self):
        if not self.dir:
            return
        data = {
            "docs": {str(k): v for k, v in self.docs.items()},
            "postings": {term: encode_postings(ids).hex() for term, ids in self.postings.items()},
        }
        (self.dir / "index.json").write_text(json.dumps(data), encoding="utf-8")

    def add_document(self, doc_id, text):
        doc_id = int(doc_id)
        self.docs[doc_id] = str(text)
        for term in set(tokenize(text)):
            ids = self.postings.setdefault(term, [])
            if doc_id not in ids:
                ids.append(doc_id)
                ids.sort()
        self._save()

    def add_many(self, documents):
        for doc_id, text in documents or []:
            self.add_document(doc_id, text)

    def search(self, term):
        return list(self.postings.get(str(term).lower(), []))

    def search_all(self, terms):
        result = None
        for term in terms or []:
            ids = set(self.search(term))
            result = ids if result is None else result & ids
        return sorted(result or [])

    def search_any(self, terms):
        found = set()
        for term in terms or []:
            found.update(self.search(term))
        return sorted(found)

    def search_not(self, include_term, exclude_term):
        return sorted(set(self.search(include_term)) - set(self.search(exclude_term)))

    def terms(self):
        return sorted(self.postings)

    def document_frequency(self, term):
        return len(self.search(term))
