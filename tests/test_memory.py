from uuid import uuid4

from app.services.memory_service import MemoryService


def test_chat_memory() -> None:
    service = MemoryService()

    session_id = str(uuid4())

    service.save_message(
        session_id=session_id,
        role="user",
        content="What is FastAPI?",
    )

    service.save_message(
        session_id=session_id,
        role="assistant",
        content="FastAPI is a Python web framework.",
    )

    messages = service.get_messages(session_id)

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "What is FastAPI?"
    assert messages[1]["role"] == "assistant"

    service.clear_messages(session_id)

    assert service.get_messages(session_id) == []