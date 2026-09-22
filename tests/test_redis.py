from app.db.redis import redis_client


def test_redis_connection() -> None:
    redis_client.set("test_key", "Hello Redis")

    value = redis_client.get("test_key")

    assert value == "Hello Redis"