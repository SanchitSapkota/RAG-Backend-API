from datetime import date, time

from sqlalchemy.orm import Session

from app.schemas.booking import BookingCreate
from app.services.booking_service import BookingService


def test_create_booking(db: Session) -> None:
    service = BookingService()

    booking_data = BookingCreate(
        name="Test User",
        email="test@example.com",
        date=date(2026, 9, 25),
        time=time(14, 0),
    )

    booking = service.create_booking(
        db=db,
        booking_data=booking_data,
    )

    assert booking.id is not None
    assert booking.name == "Test User"
    assert booking.email == "test@example.com"
    assert booking.booking_date == date(2026, 9, 25)
    assert booking.booking_time == time(14, 0)