from typing import Literal

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    chunking_strategy: Literal["recursive", "sentence"]
    chunks: int
    status: str