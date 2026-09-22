from typing import Any
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams


class VectorService:
    COLLECTION_NAME = "documents"
    VECTOR_SIZE = 384

    def __init__(self) -> None:
        self.client = QdrantClient(path="./qdrant_storage")
        self._create_collection()

    def _create_collection(self) -> None:
        collections = self.client.get_collections().collections

        collection_names = {
            collection.name
            for collection in collections
        }

        if self.COLLECTION_NAME not in collection_names:
            self.client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=self.VECTOR_SIZE,
                    distance=Distance.COSINE,
                ),
            )

    def store_chunks(
        self,
        embeddings: list[list[float]],
        chunks: list[str],
        document_id: str,
        filename: str,
    ) -> None:
        points: list[PointStruct] = []

        for index, (embedding, chunk) in enumerate(
            zip(embeddings, chunks)
        ):
            points.append(
                PointStruct(
                    id=str(uuid4()),
                    vector=embedding,
                    payload={
                        "document_id": document_id,
                        "filename": filename,
                        "chunk_index": index,
                        "text": chunk,
                    },
                )
            )

        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points,
        )

    def search(
        self,
        query_embedding: list[float],
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        results = self.client.query_points(
            collection_name=self.COLLECTION_NAME,
            query=query_embedding,
            limit=limit,
            with_payload=True,
        ).points

        return [
            {
                "score": result.score,
                "text": result.payload.get("text", ""),
                "document_id": result.payload.get("document_id"),
                "filename": result.payload.get("filename"),
                "chunk_index": result.payload.get("chunk_index"),
            }
            for result in results
        ]