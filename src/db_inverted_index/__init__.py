"""Disk-backed inverted index."""

from .core import InvertedIndex, decode_postings, encode_postings, tokenize

__version__ = "0.1.0"
__all__ = [
    "InvertedIndex",
    "decode_postings",
    "encode_postings",
    "tokenize",
]
