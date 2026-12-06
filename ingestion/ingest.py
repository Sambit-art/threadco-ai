from ingestion.heading_aware_chunker import HeadingAwareIngestion

src = "./ingestion/What_is_a_planet_final.doc.pdf"


def ingest():
    chunking = HeadingAwareIngestion(src)
    print(f" chunk created :  {len(chunking.embed_texts)}")
    chunking.create_embeddings()
    chunking.create_record()
    chunking.save_to_pg()


if __name__ == "__main__":
    ingest()
