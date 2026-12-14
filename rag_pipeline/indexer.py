
import hashlib

import chromadb

from rag_pipeline.retriever import DB_PATH, embedding_model


COLLECTION_NAME = "uploaded_medical_documents"
BATCH_SIZE = 16


client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"},
)


def generate_chunk_id(chunk: dict) -> str:
    """Generate a deterministic ID for each document chunk."""

    metadata = chunk.get("metadata", {})

    unique_content = (
        f"{metadata.get('source_file', 'unknown')}"
        f"|{metadata.get('page_number', 0)}"
        f"|{metadata.get('chunk_index', 0)}"
        f"|{chunk['text']}"
    )

    return hashlib.sha256(
        unique_content.encode("utf-8")
    ).hexdigest()


def index_chunks(chunks: list) -> dict:
    """Generate BGE-M3 embeddings and index medical chunks."""

    if not chunks:
        return {
            "indexed": 0,
            "collection": COLLECTION_NAME,
            "message": "No chunks available.",
        }

    valid_chunks = [
        chunk for chunk in chunks
        if chunk.get("text", "").strip()
    ]

    if not valid_chunks:
        return {
            "indexed": 0,
            "collection": COLLECTION_NAME,
            "message": "No valid text chunks found.",
        }

    for chunk in valid_chunks:
        if chunk.get("metadata", {}).get("domain") != "medical":
            raise ValueError(
                "Only medical document chunks can be indexed."
            )

    indexed_count = 0

    for start in range(0, len(valid_chunks), BATCH_SIZE):
        batch = valid_chunks[start:start + BATCH_SIZE]

        texts = [chunk["text"] for chunk in batch]

        embeddings = embedding_model.encode(
            texts,
            batch_size=BATCH_SIZE,
            max_length=8192,
        )["dense_vecs"]

        ids = [
            generate_chunk_id(chunk)
            for chunk in batch
        ]

        metadatas = []

        for chunk in batch:
            metadata = chunk.get("metadata", {})

            clean_metadata = {
                key: value
                for key, value in metadata.items()
                if value is not None
                and isinstance(value, (str, int, float, bool))
            }

            clean_metadata["domain"] = "medical"

            metadatas.append(clean_metadata)

        collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
        )

        indexed_count += len(batch)

    return {
        "indexed": indexed_count,
        "collection": COLLECTION_NAME,
        "total_vectors": collection.count(),
        "message": "Medical document indexing completed.",
    }


def get_collection_stats() -> dict:
    """Return uploaded medical collection statistics."""

    return {
        "collection": COLLECTION_NAME,
        "total_vectors": collection.count(),
    }
