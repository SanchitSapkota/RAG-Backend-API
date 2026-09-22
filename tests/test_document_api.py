from fastapi.testclient import TestClient

from app.main import app


class FakeDocumentService:
    def process_document(
        self,
        db,
        file_path: str,
        filename: str,
        chunking_strategy: str,
    ) -> tuple[str, list[str]]:
        return (
            "test-document-id",
            [
                "Python is a programming language.",
                "FastAPI is a Python web framework.",
            ],
        )


def test_document_upload() -> None:
    with TestClient(app) as client:
        app.state.document_service = FakeDocumentService()

        response = client.post(
            "/api/v1/documents/upload",
            files={
                "file": (
                    "test.txt",
                    b"Python is a programming language.",
                    "text/plain",
                )
            },
            data={
                "chunking_strategy": "recursive",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["document_id"] == "test-document-id"
    assert data["filename"] == "test.txt"
    assert data["chunking_strategy"] == "recursive"
    assert data["chunks"] == 2
    assert data["status"] == "processed"


def test_document_upload_rejects_invalid_file() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/documents/upload",
            files={
                "file": (
                    "test.jpg",
                    b"fake image data",
                    "image/jpeg",
                )
            },
            data={
                "chunking_strategy": "recursive",
            },
        )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Only PDF and TXT files are allowed."
    )


def test_document_upload_rejects_invalid_chunking_strategy() -> None:
    class FakeDocumentService:
        def process_document(
            self,
            db,
            file_path: str,
            filename: str,
            chunking_strategy: str,
        ) -> tuple[str, list[str]]:
            raise AssertionError(
                "DocumentService should not be called."
            )

    with TestClient(app) as client:
        app.state.document_service = FakeDocumentService()

        response = client.post(
            "/api/v1/documents/upload",
            files={
                "file": (
                    "test.txt",
                    b"Python is a programming language.",
                    "text/plain",
                )
            },
            data={
                "chunking_strategy": "invalid",
            },
        )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Chunking strategy must be 'recursive' or 'sentence'."
    )