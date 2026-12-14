
from rag_pipeline.retriever import retrieve_documents
from rag_pipeline.llm import generate_answer
from rag_pipeline.prompts import build_prompt
from rag_pipeline.citations import build_context, format_sources


def answer_question(
    question: str,
    top_k: int = 3,
    domain: str = "medical",
    language: str = "english",
    reading_level: str = "plain",
) -> dict:

    question = question.strip()

    if not question:
        return {
            "answer": "Please enter a question.",
            "sources": [],
        }

    domain = domain.lower()

    if domain not in ("medical", "technical"):
        raise ValueError("Domain must be medical or technical.")

    # Current indexed collection contains healthcare documents.
    # Do not use medical evidence to answer technical questions.
    if domain == "technical":
        return {
            "answer": (
                "Technical knowledge base is not indexed yet. "
                "Please upload technical documents first."
            ),
            "sources": [],
        }

    retrieved_documents = retrieve_documents(
        question,
        top_k=top_k,
        min_chars=150,
    )

    if not retrieved_documents:
        return {
            "answer": (
                "The available indexed documents do not contain "
                "enough information to answer this question."
            ),
            "sources": [],
        }

    context = build_context(retrieved_documents)
    sources = format_sources(retrieved_documents)

    prompt = build_prompt(
        question=question,
        context=context,
        domain=domain,
        language=language,
        reading_level=reading_level,
    )

    answer = generate_answer(prompt)

    return {
        "answer": answer,
        "sources": sources,
    }
