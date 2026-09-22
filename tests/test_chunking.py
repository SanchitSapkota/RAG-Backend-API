from app.services.chunking_service import ChunkingService


def test_recursive_chunking() -> None:
    service = ChunkingService()

    text = "This is sentence one. " * 100

    chunks = service.chunk_text(
        text=text,
        strategy="recursive",
    )

    assert len(chunks) > 1


def test_sentence_chunking() -> None:
    service = ChunkingService()

    text = "This is sentence one. " * 100

    chunks = service.chunk_text(
        text=text,
        strategy="sentence",
    )

    assert len(chunks) > 1