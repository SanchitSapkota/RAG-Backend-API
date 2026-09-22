from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService


def test_qdrant_search() -> None:
    embedding_service = EmbeddingService()
    vector_service = VectorService()

    query = "What is film?"

    query_embedding = embedding_service.generate_embedding(query)

    results = vector_service.search(
        query_embedding=query_embedding,
        limit=3,
    )

    assert len(results) > 0

    for result in results:
        print("\n--- Result ---")
        print("Score:", result["score"])
        print("Filename:", result["filename"])
        print("Text:", result["text"])