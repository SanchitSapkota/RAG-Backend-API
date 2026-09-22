from app.services.booking_service import BookingService


def test_extract_booking_details() -> None:
    service = BookingService()

    message = (
        "My name is Sanchit. "
        "My email is sanchit@example.com. "
        "I want the interview on September 25, 2026 at 2 PM."
    )

    result = service.extract_booking_details(message)

    assert result.name == "Sanchit"
    assert str(result.email) == "sanchit@example.com"
    assert result.date is not None
    assert result.date.isoformat() == "2026-09-25"
    assert result.time is not None
    assert result.time.isoformat() == "14:00:00"