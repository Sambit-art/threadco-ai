from dataclasses import dataclass


@dataclass
class Record:
    chunk: str
    embed_texts: str
    chunk_hash: str
    embeddings: list[float]
    headings: list[str]
    pages: list[str]
    kinds: list[str]
