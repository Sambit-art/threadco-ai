import hashlib
import json
import psycopg
from docling.chunking import HierarchicalChunker
from docling.document_converter import DocumentConverter
from sentence_transformers import SentenceTransformer
from dataclasses import dataclass
from pgvector.psycopg import register_vector
from dotenv import load_dotenv

from ingestion.ingestion_schema import Record

load_dotenv()
EMBED_MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class HierarchicalIngestion:
    def __init__(self, path: str):
        self.src = path
        self.converter = DocumentConverter()
        self.result = self.converter.convert(path)
        self.doc = self.result.document
        self.chunker = HierarchicalChunker()
        self.chunks = list(self.chunker.chunk(self.doc))
        self.embed_texts = [self.chunker.contextualize(chunk=c) for c in self.chunks]
        self.records: list[Record] = []
        self.is_written = False

    def create_embeddings(self):
        self.embedding_model = SentenceTransformer(EMBED_MODEL_ID)
        self.embeddings = self.embedding_model.encode(
            self.embed_texts, normalize_embeddings=True
        )
        print(
            f"embedding count {len(self.embeddings)}, embedding dimention {len(self.embeddings[0])}"
        )

    def create_record(self):
        self.records.clear()

        def chunk_metadata(c):
            pages, kinds = [], []
            for it in c.meta.doc_items:
                if it.prov:
                    pages.append(it.prov[0].page_no)
                kinds.append(str(it.label))
            headings = list(c.meta.headings) if c.meta.headings else []
            return headings, sorted(set(pages)), kinds

        for c, et, emb in zip(self.chunks, self.embed_texts, self.embeddings):
            headings, pages, kinds = chunk_metadata(c)
            self.records.append(
                Record(
                    chunk=c,
                    embed_texts=et,
                    embeddings=emb,
                    headings=headings,
                    pages=pages,
                    kinds=kinds,
                    chunk_hash=hashlib.sha256(et.encode("utf-8")).hexdigest(),
                )
            )

        return self.records

    def save_to_pg(self):
        if self.is_written:
            raise ValueError("Data already written to db")
        source_file = self.src.split("/")[-1]
        self.create_record()
        with psycopg.connect(
            "postgresql://app:localpassword@localhost:5433/appdb"
        ) as conn:
            register_vector(conn)
            with conn.cursor() as cur:
                cur.executemany(
                    """
                        INSERT INTO doc_chunks
                            (source_file, embed_text, embedding, headings, page_numbers, element_kinds)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    [
                        (
                            source_file,
                            r.embed_texts,
                            r.embeddings,
                            r.headings,
                            r.pages,
                            r.kinds,
                        )
                        for r in self.records
                    ],
                )
            conn.commit()
        self.is_written = True
        print(f"Inserted {len(self.records)} chunks")

    def display_chunks(self):
        for index, chunk in enumerate(self.chunks):
            print(f"\n{'=' * 60}")
            print(f"CHUNK: {index + 1}")

            # Section hierarchy
            print("Headings:", chunk.meta.headings)

            # Actual content
            print("Content:", chunk.text)

            # Source page
            if chunk.meta.origin:
                print("Origin:", chunk.meta.origin)

    def write_to_jsonl(self):
        with open("chunks.jsonl", "w", encoding="utf-8") as file:
            for index, chunk in enumerate(self.chunks):
                embedding_text = self.chunker.contextualize(chunk)

                page_numbers = set()

                for item in chunk.meta.doc_items:
                    for provenance in item.prov:
                        page_numbers.add(provenance.page_no)

                record = {
                    "chunk_id": index,
                    "text": embedding_text,
                    "raw_text": chunk.text,
                    "metadata": {
                        "headings": chunk.meta.headings or [],
                        "page_numbers": sorted(page_numbers),
                    },
                }

                file.write(json.dumps(record, ensure_ascii=False) + "\n")

        print("Chunking completed!")
