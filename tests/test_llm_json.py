from app.services.llm_service import LLMService


def test_generate_json() -> None:
    service = LLMService()

    result = service.generate_json(
        prompt="""
Return ONLY valid JSON in exactly this format:

{
    "name": "Sanchit",
    "email": "sanchit@example.com"
}
"""
    )

    assert isinstance(result, dict)
    assert "name" in result
    assert "email" in result
    assert result["name"] == "Sanchit"
    assert result["email"] == "sanchit@example.com"