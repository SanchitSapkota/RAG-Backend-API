from app.services.chunking_service import ChunkingService


def test_recursive_chunking() -> None:
    service = ChunkingService()

    text = (
        "Python is a programming language. "
        "FastAPI is a web framework. "
        "PostgreSQL is a database system."
    )

    chunks = service.chunk_text(
        text=text,
        strategy="recursive",
    )

    assert len(chunks) > 0
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_sentence_chunking() -> None:
    service = ChunkingService()

    text = (
        "Python is a programming language. "
        "FastAPI is a web framework. "
        "PostgreSQL is a database system."
    )

    chunks = service.chunk_text(
        text=text,
        strategy="sentence",
    )

    assert len(chunks) > 0
    assert all(isinstance(chunk, str) for chunk in chunks)