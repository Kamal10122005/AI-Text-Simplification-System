
from rag_pipeline.indexer import collection
from rag_pipeline.retriever import embedding_model


def retrieve_uploaded_documents(
    question: str,
    top_k: int = 3,
) -> list:
    """Retrieve relevant chunks from uploaded medical documents."""

    if not question.strip():
        return []

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if collection.count() == 0:
        return []

    query_embedding = embedding_model.encode(
        [question],
        max_length=8192,
    )["dense_vecs"][0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    retrieved = []

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        retrieved.append({
            "text": document,
            "metadata": metadata,
            "distance": distance,
        })

    return retrieved
