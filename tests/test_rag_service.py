from app.services.rag_service import RAGService


def test_build_context() -> None:
    class FakeVectorService:
        pass

    service = RAGService(vector_service=FakeVectorService())

    results = [
        {
            "text": "Python is a programming language.",
            "score": 0.95,
        },
        {
            "text": "FastAPI is a Python web framework.",
            "score": 0.90,
        },
    ]

    context = service.build_context(results)

    assert "Context 1" in context
    assert "Context 2" in context
    assert "Python is a programming language." in context
    assert "FastAPI is a Python web framework." in context