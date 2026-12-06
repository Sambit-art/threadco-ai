from docling.chunking import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from transformers import AutoTokenizer
from docling.document_converter import DocumentConverter
from sentence_transformers import SentenceTransformer
from pgvector.psycopg import register_vector
from ingestion.ingestion_schema import Record
import psycopg
from dotenv import load_dotenv
import hashlib


load_dotenv()

EMBED_MODEL_ID = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class HeadingAwareIngestion:
    def __init__(self, path):
        self.src = path
        self.converter = DocumentConverter()
        self.tokenizer = HuggingFaceTokenizer(
            tokenizer=AutoTokenizer.from_pretrained(EMBED_MODEL_ID),
            max_tokens=500,  # your budget (~500 as baseline)
        )
        self.chunker = HybridChunker(
            tokenizer=self.tokenizer,
            merge_peers=True,  # ← merge tiny sibling chunks
            # repeat_table_header=True,     # re-attach table headers when tables split
        )
        self.result = self.converter.convert(self.src)
        self.doc = self.result.document
        self.chunks = list(self.chunker.chunk(dl_doc=self.doc))
        self.embed_texts = [self.chunker.contextualize(chunk=c) for c in self.chunks]
        self.embeddings = None
        self.records = []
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
                        (source_file, embed_text, embedding, headings, page_numbers, element_kinds, chunk_hash)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                    [
                        (
                            source_file,
                            r.embed_texts,
                            r.embeddings,
                            r.headings,
                            r.pages,
                            r.kinds,
                            r.chunk_hash,
                        )
                        for r in self.records
                    ],
                )
                print(cur._last_query)
            conn.commit()
        self.is_written = True
        print(f"Inserted {len(self.records)} chunks")
