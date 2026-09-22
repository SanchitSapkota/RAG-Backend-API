from fastapi.testclient import TestClient

from app.main import app
from app.api.routes import chat as chat_route


class FakeRAGService:
    def generate_answer(self, session_id: str, question: str) -> str:
        return "FastAPI is a Python web framework."


def test_chat_endpoint() -> None:
    session_id = "pytest-api-chat-test"

    chat_route.memory_service.clear_messages(session_id)
    chat_route.memory_service.clear_booking_mode(session_id)

    with TestClient(app) as client:
        app.state.rag_service = FakeRAGService()

        response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": "What is FastAPI?",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["session_id"] == session_id
    assert data["answer"] == "FastAPI is a Python web framework."

    chat_route.memory_service.clear_messages(session_id)

def test_chat_multi_turn() -> None:
    class FakeRAGService:
        def generate_answer(
            self,
            session_id: str,
            question: str,
        ) -> str:
            if question == "What is FastAPI?":
                return "FastAPI is a Python web framework."

            if question == "What framework are you talking about?":
                history = chat_route.memory_service.get_messages(session_id)

                assert any(
                    message["content"] == "What is FastAPI?"
                    for message in history
                )

                return "I am talking about FastAPI."

            return "Unknown question."

    session_id = "pytest-multi-turn-test"

    chat_route.memory_service.clear_messages(session_id)
    chat_route.memory_service.clear_booking_mode(session_id)

    with TestClient(app) as client:
        app.state.rag_service = FakeRAGService()

        first_response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": "What is FastAPI?",
            },
        )

        assert first_response.status_code == 200
        assert (
            first_response.json()["answer"]
            == "FastAPI is a Python web framework."
        )

        second_response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": "What framework are you talking about?",
            },
        )

        assert second_response.status_code == 200
        assert (
            second_response.json()["answer"]
            == "I am talking about FastAPI."
        )

    chat_route.memory_service.clear_messages(session_id)

def test_chat_booking_flow(monkeypatch) -> None:
    class FakeBookingService:
        def __init__(self) -> None:
            self.booking_repository = None
            self.memory_service = chat_route.memory_service

        def get_conversation(self, session_id: str) -> str:
            return ""

        def detect_booking_intent(self, conversation: str) -> bool:
            return True

        def extract_booking_details(self, message: str):
            from app.schemas.booking import BookingExtraction
            from datetime import date, time

            if "Sanchit" in message:
                return BookingExtraction(
                    name="Sanchit",
                    email="sanchit@example.com",
                    date=None,
                    time=None,
                )

            if "September 25" in message:
                return BookingExtraction(
                    name=None,
                    email=None,
                    date=date(2026, 9, 25),
                    time=None,
                )

            if "2 PM" in message:
                return BookingExtraction(
                    name=None,
                    email=None,
                    date=None,
                    time=time(14, 0),
                )

            return BookingExtraction()

        def create_booking(self, db, booking_data):
            from app.models.booking import Booking

            booking = Booking(
                name=booking_data.name,
                email=booking_data.email,
                booking_date=booking_data.date,
                booking_time=booking_data.time,
            )

            db.add(booking)
            db.commit()
            db.refresh(booking)

            return booking


    session_id = "pytest-booking-api-test"

    chat_route.memory_service.clear_messages(session_id)
    chat_route.memory_service.clear_booking_mode(session_id)
    chat_route.memory_service.clear_booking_details(session_id)

    with TestClient(app) as client:

        app.state.booking_service = FakeBookingService()

        response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": "I want to book an interview.",
            },
        )

        assert response.status_code == 200
        assert "name" in response.json()["answer"].lower()

        response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": (
                    "My name is Sanchit and my email is "
                    "sanchit@example.com."
                ),
            },
        )

        assert response.status_code == 200
        assert "date" in response.json()["answer"].lower()

        response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": "September 25, 2026.",
            },
        )

        assert response.status_code == 200
        assert "time" in response.json()["answer"].lower()

        response = client.post(
            "/api/v1/chat",
            json={
                "session_id": session_id,
                "message": "2 PM.",
            },
        )

        assert response.status_code == 200
        assert "booked successfully" in response.json()["answer"].lower()

    chat_route.memory_service.clear_messages(session_id)
    chat_route.memory_service.clear_booking_mode(session_id)
    chat_route.memory_service.clear_booking_details(session_id)