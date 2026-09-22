from app.services.embedding_service import EmbeddingService


def test_generate_embedding() -> None:
    service = EmbeddingService()

    embedding = service.generate_embedding(
        "FastAPI is a Python web framework."
    )

    assert isinstance(embedding, list)
    assert len(embedding) == 384
    assert all(isinstance(value, float) for value in embedding)