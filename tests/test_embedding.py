from app.services.embedding_service import EmbeddingService


def test_embedding_generation() -> None:
    service = EmbeddingService()

    embedding = service.generate_embedding(
        "Python is a programming language."
    )

    assert len(embedding) == 384