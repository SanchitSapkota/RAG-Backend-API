from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router
from app.core.config import settings
from app.db.database import Base, engine
from app.models.booking import Booking
from app.models.document import Document
from app.services.booking_service import BookingService
from app.services.document_service import DocumentService
from app.services.rag_service import RAGService
from app.services.vector_service import VectorService


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    vector_service = VectorService()

    app.state.vector_service = vector_service
    app.state.document_service = DocumentService(
        vector_service=vector_service
    )
    app.state.rag_service = RAGService(
        vector_service=vector_service
    )
    app.state.booking_service = BookingService()

    yield

    vector_service.client.close()


app = FastAPI(
    title=settings.app_name,
    description="Document ingestion and conversational RAG backend",
    version=settings.app_version,
    lifespan=lifespan,
)

app.include_router(documents_router)
app.include_router(chat_router)