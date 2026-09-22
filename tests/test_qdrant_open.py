from qdrant_client import QdrantClient


def test_qdrant_can_open() -> None:
    client = QdrantClient(path="./qdrant_storage")

    collections = client.get_collections()

    assert collections is not None

    client.close()