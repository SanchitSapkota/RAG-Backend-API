from datetime import date, time

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.booking import BookingCreate
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.memory_service import MemoryService


router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"],
)

memory_service = MemoryService()


@router.post("", response_model=ChatResponse)
async def chat(
    request: Request,
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
) -> ChatResponse:
    """Handle normal RAG conversations and interview bookings."""

    booking_service = request.app.state.booking_service
    rag_service = request.app.state.rag_service

    conversation = booking_service.get_conversation(
        session_id=chat_request.session_id
    )

    if conversation:
        conversation = (
            f"{conversation}\nUser: {chat_request.message}"
        )
    else:
        conversation = f"User: {chat_request.message}"

    if memory_service.is_booking_mode(chat_request.session_id):
        is_booking = True
    else:
        is_booking = booking_service.detect_booking_intent(
            conversation=conversation
        )

        if is_booking:
            memory_service.set_booking_mode(
                chat_request.session_id
            )

    if is_booking:
        new_details = booking_service.extract_booking_details(
            message=chat_request.message
        )

        details_to_save = {
            "name": new_details.name,
            "email": (
                str(new_details.email)
                if new_details.email
                else None
            ),
            "date": (
                new_details.date.isoformat()
                if new_details.date
                else None
            ),
            "time": (
                new_details.time.isoformat()
                if new_details.time
                else None
            ),
        }

        memory_service.save_booking_details(
            session_id=chat_request.session_id,
            details=details_to_save,
        )

        booking_details = memory_service.get_booking_details(
            chat_request.session_id
        )

        memory_service.save_message(
            session_id=chat_request.session_id,
            role="user",
            content=chat_request.message,
        )

        required_fields = [
            "name",
            "email",
            "date",
            "time",
        ]

        if all(
            booking_details[field] is not None
            for field in required_fields
        ):
            booking_data = BookingCreate(
                name=booking_details["name"],
                email=booking_details["email"],
                date=date.fromisoformat(
                    booking_details["date"]
                ),
                time=time.fromisoformat(
                    booking_details["time"]
                ),
            )

            booking = booking_service.create_booking(
                db=db,
                booking_data=booking_data,
            )

            answer = (
                "Your interview has been booked successfully. "
                f"The interview is scheduled for "
                f"{booking.booking_date} at "
                f"{booking.booking_time}."
            )

            memory_service.clear_booking_mode(
                chat_request.session_id
            )

            memory_service.clear_booking_details(
                chat_request.session_id
            )

        else:
            missing_fields: list[str] = []

            if booking_details["name"] is None:
                missing_fields.append("your name")

            if booking_details["email"] is None:
                missing_fields.append("your email")

            if booking_details["date"] is None:
                missing_fields.append("the interview date")

            if booking_details["time"] is None:
                missing_fields.append("the interview time")

            answer = (
                "Sure, I can help you book an interview. "
                "I still need "
                + ", ".join(missing_fields)
                + "."
            )

        memory_service.save_message(
            session_id=chat_request.session_id,
            role="assistant",
            content=answer,
        )

        return ChatResponse(
            session_id=chat_request.session_id,
            answer=answer,
        )

    memory_service.save_message(
        session_id=chat_request.session_id,
        role="user",
        content=chat_request.message,
    )

    answer = rag_service.generate_answer(
        session_id=chat_request.session_id,
        question=chat_request.message,
    )

    memory_service.save_message(
        session_id=chat_request.session_id,
        role="assistant",
        content=answer,
    )

    return ChatResponse(
        session_id=chat_request.session_id,
        answer=answer,
    )