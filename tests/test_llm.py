from app.services.llm_service import LLMService


def test_llm_generation() -> None:
    service = LLMService()

    response = service.generate(
        "Explain what FastAPI is in one sentence."
    )

    assert isinstance(response, str)
    assert len(response) > 0