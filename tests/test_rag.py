from app.services.rag_service import RAGService
from app.services.vector_service import VectorService


def test_retrieve() -> None:
    service = RAGService(vector_service=VectorService())

    results = service.retrieve(
        question="What is FastAPI?",
        limit=3,
    )

    assert isinstance(results, list)

def test_build_context() -> None:
    service = RAGService(vector_service=VectorService())

    results = [
        {"text": "FastAPI is a Python web framework."},
        {"text": "FastAPI is commonly used to build APIs."},
    ]

    context = service.build_context(results)

    assert "FastAPI is a Python web framework." in context
    assert "FastAPI is commonly used to build APIs." in context

def test_build_prompt() -> None:
    

    service = RAGService(vector_service=VectorService())

    prompt = service.build_prompt(
        question="What are the advantages?",
        context="FastAPI is a modern Python web framework.",
        history="User: What is FastAPI?\n"
                 "Assistant: FastAPI is a Python web framework.",
    )

    assert "What are the advantages?" in prompt
    assert "FastAPI is a modern Python web framework." in prompt
    assert "What is FastAPI?" in prompt