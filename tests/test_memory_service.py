from app.services.memory_service import MemoryService


def test_save_and_get_messages() -> None:
    service = MemoryService()

    session_id = "pytest-memory-test"

    service.clear_messages(session_id)

    service.save_message(
        session_id=session_id,
        role="user",
        content="Hello",
    )

    service.save_message(
        session_id=session_id,
        role="assistant",
        content="Hi! How can I help?",
    )

    messages = service.get_messages(session_id)

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello"
    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "Hi! How can I help?"

    service.clear_messages(session_id)


def test_booking_details() -> None:
    service = MemoryService()

    session_id = "pytest-booking-test"

    service.clear_booking_details(session_id)

    service.save_booking_details(
        session_id=session_id,
        details={
            "name": "Sanchit",
            "email": "sanchit@example.com",
            "date": None,
            "time": None,
        },
    )

    details = service.get_booking_details(session_id)

    assert details["name"] == "Sanchit"
    assert details["email"] == "sanchit@example.com"
    assert details["date"] is None
    assert details["time"] is None

    # Test that new information is merged
    # with the existing information.
    service.save_booking_details(
        session_id=session_id,
        details={
            "name": None,
            "email": None,
            "date": "2026-09-25",
            "time": "14:00:00",
        },
    )

    details = service.get_booking_details(session_id)

    assert details["name"] == "Sanchit"
    assert details["email"] == "sanchit@example.com"
    assert details["date"] == "2026-09-25"
    assert details["time"] == "14:00:00"

    service.clear_booking_details(session_id)