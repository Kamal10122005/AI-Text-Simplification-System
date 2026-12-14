
from rag_pipeline.retriever import retrieve_documents
from rag_pipeline.uploaded_retriever import retrieve_uploaded_documents
from rag_pipeline.llm import generate_answer
from rag_pipeline.prompts import build_prompt


def build_unified_context(documents: list) -> tuple:
    """Build LLM context and page-level source references."""

    context_parts = []
    sources = []

    for index, document in enumerate(documents, start=1):
        metadata = document.get("metadata", {})
        text = document.get("text", "")

        label = f"S{index}"

        title = (
            metadata.get("title")
            or metadata.get("source_file")
            or "Unknown medical document"
        )

        organization = metadata.get(
            "organization",
            "Not specified",
        )

        page_number = metadata.get("page_number")

        url = (
            metadata.get("source_url")
            or metadata.get("document_url")
            or None
        )

        context_parts.append(
            f"""
[{label}]
Document: {title}
Organization: {organization}
Page: {page_number if page_number is not None else "Not available"}
Content:
{text}
"""
        )

        sources.append({
            "label": label,
            "title": title,
            "organization": organization,
            "page_number": page_number,
            "url": url,
            "source_file": metadata.get("source_file"),
            "extraction_method": metadata.get(
                "extraction_method"
            ),
        })

    return "\n".join(context_parts), sources


def answer_medical_question(
    question: str,
    top_k: int = 5,
    language: str = "english",
    reading_level: str = "plain",
) -> dict:
    """
    Unified medical RAG pipeline.

    Retrieves evidence from:
    1. Existing healthcare knowledge base.
    2. Newly uploaded medical documents.
    """

    question = question.strip()

    if not question:
        return {
            "answer": "Please enter a medical question.",
            "sources": [],
        }

    # Retrieve from existing healthcare knowledge base
    existing_results = retrieve_documents(
        question,
        top_k=top_k,
        min_chars=150,
    )

    # Retrieve from uploaded medical documents
    uploaded_results = retrieve_uploaded_documents(
        question,
        top_k=top_k,
    )

    # Keep only medical uploaded documents
    uploaded_results = [
        result for result in uploaded_results
        if result.get("metadata", {}).get("domain") == "medical"
    ]

    # Combine both retrieval results
    combined_results = existing_results + uploaded_results

    # Rank by cosine distance (smaller is more similar)
    combined_results.sort(
        key=lambda result: result.get("distance", float("inf"))
    )

    # Select the best overall results
    selected_results = combined_results[:top_k]

    if not selected_results:
        return {
            "answer": (
                "The available medical documents do not contain "
                "enough information to answer this question."
            ),
            "sources": [],
        }

    # Prepare grounded context and citations
    context, sources = build_unified_context(selected_results)

    # Build medical response prompt
    prompt = build_prompt(
        question=question,
        context=context,
        domain="medical",
        language=language,
        reading_level=reading_level,
    )

    # Generate answer using local LLM
    answer = generate_answer(prompt)

    return {
        "answer": answer,
        "sources": sources,
        "retrieved_documents": len(selected_results),
    }
