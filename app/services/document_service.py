from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.document import Document
from app.repositories.document_repository import DocumentRepository
from app.services.chunking_service import ChunkingService
from app.services.embedding_service import EmbeddingService
from app.services.extraction_service import DocumentExtractionService
from app.services.vector_service import VectorService


class DocumentService:
    def __init__(self, vector_service: VectorService) -> None:
        self.extraction_service = DocumentExtractionService()
        self.chunking_service = ChunkingService()
        self.embedding_service = EmbeddingService()
        self.vector_service = vector_service
        self.document_repository = DocumentRepository()

    def process_document(
        self,
        db: Session,
        file_path: str,
        filename: str,
        chunking_strategy: str,
    ) -> tuple[str, list[str]]:

        # 1. Validate file type
        extension = Path(filename).suffix.lower()

        if extension not in {".pdf", ".txt"}:
            raise ValueError(
                "Unsupported file type. Only PDF and TXT files are allowed."
            )

        # 2. Extract text
        text = self.extraction_service.extract_text(file_path)

        # 3. Chunk the extracted text
        chunks = self.chunking_service.chunk_text(
            text=text,
            strategy=chunking_strategy,
        )

        if not chunks:
            raise ValueError(
                "No text could be extracted from the document."
            )

        # 4. Generate embeddings
        embeddings = self.embedding_service.generate_embeddings(chunks)

        # 5. Generate unique document ID
        document_id = str(uuid4())

        # 6. Store embeddings + chunks in Qdrant
        self.vector_service.store_chunks(
            embeddings=embeddings,
            chunks=chunks,
            document_id=document_id,
            filename=filename,
        )

        # 7. Create document metadata for PostgreSQL
        document = Document(
            id=document_id,
            filename=filename,
            file_type=extension,
            chunking_strategy=chunking_strategy,
            chunk_count=len(chunks),
        )

        # 8. Store metadata in PostgreSQL
        self.document_repository.create(
            db=db,
            document=document,
        )

        # 9. Return document ID and chunks
        return document_id, chunks