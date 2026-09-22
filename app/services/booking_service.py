
from datetime import date, time
from typing import Any

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.repositories.booking_repository import BookingRepository
from app.schemas.booking import BookingCreate, BookingExtraction
from app.services.llm_service import LLMService
from app.services.memory_service import MemoryService


class BookingService:
    """Handles interview booking business logic."""

    def __init__(self) -> None:
        self.booking_repository = BookingRepository()
        self.llm_service = LLMService()
        self.memory_service = MemoryService()

    def create_booking(
        self,
        db: Session,
        booking_data: BookingCreate,
    ) -> Booking:
        """Create and store a new interview booking."""

        booking = Booking(
            name=booking_data.name,
            email=booking_data.email,
            booking_date=booking_data.date,
            booking_time=booking_data.time,
        )

        return self.booking_repository.create(
            db=db,
            booking=booking,
        )

    def detect_booking_intent(
        self,
        conversation: str,
    ) -> bool:
        """Determine whether the conversation is about interview booking."""

        prompt = f"""
Determine whether the following conversation is about
booking or scheduling an interview.

Return ONLY valid JSON in this exact format:

{{
    "booking_intent": true
}}

or:

{{
    "booking_intent": false
}}

Conversation:
{conversation}

Return true if the user wants to:
- book an interview
- schedule an interview
- arrange an interview
- change or discuss an interview appointment

Return false for normal questions unrelated to interview scheduling.
""".strip()

        result = self.llm_service.generate_json(
            prompt=prompt,
        )

        return bool(result.get("booking_intent", False))

    def extract_booking_details(
        self,
        message: str,
    ) -> BookingExtraction:
        """Extract booking details from the current user message."""

        prompt = f"""
You are an information extraction system.

Extract interview booking information from this user message:

{message}

Return ONLY valid JSON with exactly these fields:

{{
    "name": null,
    "email": null,
    "date": null,
    "time": null
}}

Rules:

- Extract the name if it is present.
- Extract the email if it is present.
- Extract the interview date if it is present.
- Convert the date to YYYY-MM-DD.
- Extract the interview time if it is present.
- Convert the time to HH:MM:SS.
- If a field is not present in this message, return null.
- Never invent information.

Examples:

User message:
"My name is Sanchit and my email is sanchit@example.com."

Output:
{{
    "name": "Sanchit",
    "email": "sanchit@example.com",
    "date": null,
    "time": null
}}

User message:
"September 25, 2026."

Output:
{{
    "name": null,
    "email": null,
    "date": "2026-09-25",
    "time": null
}}

User message:
"2 PM."

Output:
{{
    "name": null,
    "email": null,
    "date": null,
    "time": "14:00:00"
}}

Return ONLY JSON.
""".strip()

        data = self.llm_service.generate_json(
            prompt=prompt,
        )

        print("\nCURRENT MESSAGE:")
        print(message)

        print("\nNEW BOOKING DETAILS:")
        print(data)

        return BookingExtraction(
            name=data.get("name"),
            email=data.get("email"),
            date=self._parse_date(data.get("date")),
            time=self._parse_time(data.get("time")),
        )

    def get_conversation(
        self,
        session_id: str,
    ) -> str:
        """Get the conversation history for a session."""

        messages = self.memory_service.get_messages(
            session_id=session_id,
        )

        conversation_parts: list[str] = []

        for message in messages:
            role = message["role"].capitalize()
            content = message["content"]

            conversation_parts.append(
                f"{role}: {content}"
            )

        return "\n".join(conversation_parts)

    @staticmethod
    def _parse_date(
        value: str | None,
    ) -> date | None:
        """Convert an ISO date string into a date object."""

        if not value:
            return None

        return date.fromisoformat(value)

    @staticmethod
    def _parse_time(
        value: str | None,
    ) -> time | None:
        """Convert an ISO time string into a time object."""

        if not value:
            return None

        return time.fromisoformat(value)

    def test_date_extraction(self) -> None:
        """Temporarily test whether the LLM can extract a date."""

        message = "September 25, 2026."

        prompt = f"""
Extract the date from this message:

{message}

Return ONLY this JSON format:

{{
    "date": "2026-09-25"
}}

If there is no date, return:

{{
    "date": null
}}
""".strip()

        result = self.llm_service.generate_json(
            prompt=prompt,
        )

        print("\n========== DATE TEST ==========")
        print("Message:", message)
        print("LLM result:", result)
        print("================================")
