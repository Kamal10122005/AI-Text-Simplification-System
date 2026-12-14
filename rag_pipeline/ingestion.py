
from pathlib import Path

from rag_pipeline.document_processor import process_document
from rag_pipeline.chunker import chunk_document
from rag_pipeline.indexer import index_chunks


def ingest_document(
    file_path: str,
    language: str = "english",
) -> dict:
    """
    Complete medical document ingestion pipeline.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {path}"
        )

    # Step 1: Extract text and page metadata
    pages = process_document(
        str(path),
        language=language,
    )

    if not pages:
        raise ValueError(
            "No readable text found in the document."
        )

    # Step 2: Split extracted text into chunks
    chunks = chunk_document(pages)

    if not chunks:
        raise ValueError(
            "No chunks generated from the document."
        )

    # Step 3: Generate embeddings and index chunks
    indexing_result = index_chunks(chunks)

    return {
        "status": "success",
        "document": path.name,
        "pages_processed": len(pages),
        "chunks_created": len(chunks),
        "indexed_chunks": indexing_result["indexed"],
        "collection": indexing_result["collection"],
        "total_vectors": indexing_result["total_vectors"],
    }
