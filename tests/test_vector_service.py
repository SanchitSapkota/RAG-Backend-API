from app.services.vector_service import VectorService


def test_vector_storage() -> None:
    service = VectorService()

    embeddings = [
        [0.1] * 384,
        [0.2] * 384,
    ]

    chunks = [
        "Python is a programming language.",
        "FastAPI is a Python web framework.",
    ]

    service.store_chunks(
        embeddings=embeddings,
        chunks=chunks,
        document_id="test-document",
        filename="test.txt",
    )

    collection = service.client.get_collection(
        service.COLLECTION_NAME
    )

    assert collection.points_count >= 2