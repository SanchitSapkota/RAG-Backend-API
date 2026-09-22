from app.services.llm_service import LLMService


def test_generate() -> None:
    service = LLMService()

    response = service.generate(
        prompt="Reply with exactly: Hello"
    )

    assert isinstance(response, str)
    assert response.strip()