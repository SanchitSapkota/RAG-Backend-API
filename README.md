# RAG Backend API

A modular backend system built with **FastAPI** that provides document ingestion and conversational Retrieval-Augmented Generation (RAG).

The system allows users to upload PDF/TXT documents, extract and chunk their content, generate vector embeddings, store them in Qdrant, and ask questions using a local LLM. It also supports multi-turn conversations through Redis and can detect and process interview-booking requests.

---

## Features

### Document Ingestion

- Upload `.pdf` and `.txt` documents
- Extract text from documents
- Two selectable chunking strategies:
  - Recursive character chunking
  - Sentence-transformer token-based chunking
- Generate embeddings using `all-MiniLM-L6-v2`
- Store embeddings in Qdrant
- Store document metadata in PostgreSQL
- Configurable chunking strategy through the API

### Conversational RAG

- Custom RAG implementation
- Semantic similarity search using Qdrant
- Document-context-based answer generation
- Local LLM inference using Ollama and Gemma 3
- Multi-turn conversation support
- Redis-based conversation memory
- Prevents the LLM from inventing information outside the retrieved document context

### Interview Booking

The conversational API can detect interview-booking intent and collect:

- Name
- Email
- Interview date
- Interview time

The information is collected across multiple conversation turns and stored in PostgreSQL after all required fields have been provided.

### Testing

The project includes automated tests covering:

- Database connectivity
- Redis connectivity
- Document chunking
- Embedding generation
- Qdrant storage and retrieval
- RAG functionality
- LLM generation
- JSON extraction
- Conversation memory
- Booking extraction
- Booking repository
- Chat API
- Document API

---

## Architecture

```text
                    ┌─────────────────────┐
                    │      FastAPI        │
                    │      REST API       │
                    └──────────┬──────────┘
                               │
                ┌──────────────┴──────────────┐
                │                             │
        Document API                     Chat API
                │                             │
                ▼                             ▼
       Document Service                 RAG Service
                │                             │
       ┌────────┼────────┐              ┌─────┼─────────┐
       │        │        │              │     │         │
       ▼        ▼        ▼              ▼     ▼         ▼
   Extract   Chunking  Embedding    Memory  Vector     LLM
       │        │        │              │     │         │
       │        │        │              ▼     ▼         ▼
       │        │        │            Redis Qdrant    Ollama
       │        │        │                             │
       └────────┴────────┘                             │
                │                                      │
                ▼                                      │
             Qdrant                                    │
                                                      │
                PostgreSQL ◄──── Booking Service ─────┘