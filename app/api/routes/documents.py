
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.document import DocumentUploadResponse


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    chunking_strategy: str = Form("recursive"),
    db: Session = Depends(get_db),
) -> DocumentUploadResponse:
    """Upload and process a PDF or TXT document."""

    document_service = request.app.state.document_service

    allowed_extensions = {".pdf", ".txt"}

    extension = Path(file.filename or "").suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed.",
        )

    if chunking_strategy not in {"recursive", "sentence"}:
        raise HTTPException(
            status_code=400,
            detail="Chunking strategy must be 'recursive' or 'sentence'.",
        )

    temporary_file_path: str | None = None

    try:
        with NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temporary_file:
            temporary_file.write(await file.read())
            temporary_file_path = temporary_file.name

        document_id, chunks = document_service.process_document(
            db=db,
            file_path=temporary_file_path,
            filename=file.filename or "unknown",
            chunking_strategy=chunking_strategy,
        )

        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename or "unknown",
            chunking_strategy=chunking_strategy,
            chunks=len(chunks),
            status="processed",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        if temporary_file_path is not None:
            Path(temporary_file_path).unlink(missing_ok=True)

