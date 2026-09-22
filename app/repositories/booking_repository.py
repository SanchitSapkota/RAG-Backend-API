
from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    """Handles database operations for interview bookings."""

    def create(
        self,
        db: Session,
        booking: Booking,
    ) -> Booking:
        """Save a booking to the database."""

        db.add(booking)
        db.commit()
        db.refresh(booking)

        return booking