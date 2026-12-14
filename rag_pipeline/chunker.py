
from pathlib import Path
import json

from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_document(
    pages: list,
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list:
    """
    Split extracted medical documents into chunks.

    Preserves page numbers, source filenames,
    and extraction metadata.
    """

    if not pages:
        return []

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be non-negative and smaller than chunk size."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    chunks = []

    for page in pages:
        text = page.get("text", "").strip()

        if not text:
            continue

        page_chunks = splitter.split_text(text)

        for index, chunk_text in enumerate(page_chunks):
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source_file": page.get(
                        "source_file", "unknown"
                    ),
                    "page_number": page.get("page_number"),
                    "domain": "medical",
                    "document_type": "healthcare",
                    "extraction_method": page.get(
                        "extraction_method", "unknown"
                    ),
                    "chunk_index": index,
                    "chunk_length": len(chunk_text),
                },
            })

    return chunks


def save_chunks(chunks: list, output_path: str) -> None:
    """Save medical document chunks in JSONL format."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )
