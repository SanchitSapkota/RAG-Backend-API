import json

from app.db.redis import redis_client


class MemoryService:
    """Manages conversational history using Redis."""

    def __init__(self) -> None:
        self.redis = redis_client
        self.expiration_seconds = 3600

    def _get_key(self, session_id: str) -> str:
        return f"chat:{session_id}"

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
    ) -> None:
        key = self._get_key(session_id)

        message = {
            "role": role,
            "content": content,
        }

        self.redis.rpush(
            key,
            json.dumps(message),
        )

        self.redis.expire(
            key,
            self.expiration_seconds,
        )

    def get_messages(
        self,
        session_id: str,
    ) -> list[dict[str, str]]:
        key = self._get_key(session_id)

        messages = self.redis.lrange(
            key,
            0,
            -1,
        )

        return [
            json.loads(message)
            for message in messages
        ]

    def clear_messages(
        self,
        session_id: str,
    ) -> None:
        key = self._get_key(session_id)

        self.redis.delete(key)

    def set_booking_mode(
        self,
        session_id: str,
    ) -> None:
        """Mark a conversation as being in booking mode."""

        key = f"booking:{session_id}"

        self.redis.set(
            key,
            "true",
            ex=self.expiration_seconds,
        )

    def is_booking_mode(
        self,
        session_id: str,
    ) -> bool:
        """Check whether the conversation is currently in booking mode."""

        key = f"booking:{session_id}"

        return self.redis.get(key) == "true"

    def clear_booking_mode(
        self,
        session_id: str,
    ) -> None:
        """Remove booking mode from a conversation."""

        key = f"booking:{session_id}"

        self.redis.delete(key)

    def save_booking_details(
        self,
        session_id: str,
        details: dict[str, str | None],
    ) -> None:
        """Save or update booking details in Redis."""

        key = f"booking_details:{session_id}"

        existing_data = self.redis.get(key)

        if existing_data:
            booking_data = json.loads(existing_data)
        else:
            booking_data = {
                "name": None,
                "email": None,
                "date": None,
                "time": None,
            }

        for field, value in details.items():
            if value is not None:
                booking_data[field] = value

        self.redis.set( 
            key,
            json.dumps(booking_data),
            ex=self.expiration_seconds,
        )


    def get_booking_details(
        self,
        session_id: str,
    ) -> dict[str, str | None]:
        """Retrieve accumulated booking details from Redis."""

        key = f"booking_details:{session_id}"

        data  = self.redis.get(key)

        if data is None:
            return {
                "name": None,
                "email": None,
                "date": None,
                "time": None,
            }

        return json.loads(data)


    def clear_booking_details(
        self,
        session_id: str,
    ) -> None:
        """Remove stored booking details."""

        key = f"booking_details:{session_id}"

        self.redis.delete(key)