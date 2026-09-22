from typing import Any

from app.services.embedding_service import EmbeddingService
from app.services.memory_service import MemoryService
from app.services.vector_service import VectorService
from app.services.llm_service import LLMService



class RAGService:
    """Handles retrieval and prompt construction for the RAG pipeline."""


    def __init__(self, vector_service: VectorService) -> None:
        self.embedding_service = EmbeddingService()
        self.vector_service = vector_service
        self.memory_service = MemoryService()
        self.llm_service = LLMService()

    

    def retrieve(
        self,
        question: str,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """Retrieve the most relevant document chunks for a question."""

        query_embedding = self.embedding_service.generate_embedding(
            question
        )

        return self.vector_service.search(
            query_embedding=query_embedding,
            limit=limit,
        )

    @staticmethod
    def build_context(
        results: list[dict[str, Any]],
    ) -> str:
        """Combine retrieved chunks into a context string."""

        context_parts: list[str] = []

        for index, result in enumerate(results, start=1):
            text = result.get("text", "")

            if text:
                context_parts.append(
                    f"[Context {index}]\n{text}"
                )

        return "\n\n".join(context_parts)

    def build_history(
        self,
        session_id: str,
    ) -> str:
        """Convert Redis conversation history into prompt text."""

        messages = self.memory_service.get_messages(session_id)

        history_parts: list[str] = []

        for message in messages:
            role = message["role"]
            content = message["content"]

            history_parts.append(
                f"{role.capitalize()}: {content}"
            )

        return "\n".join(history_parts)

    def build_prompt(
        self,
        question: str,
        context: str,
        history: str,
    ) -> str:
        """Build the prompt that will be sent to the LLM."""

        return f"""
You are a helpful assistant answering questions using the provided
document context.

Rules:
- Use the document context when answering.
- If the answer is not available in the context, say that you do not
  have enough information.
- Do not invent facts.
- Use the conversation history to understand follow-up questions.

Conversation history:
{history}

Document context:
{context}

Current question:
{question}

Answer:
""".strip()

    def generate_answer(
        self,
        session_id: str,
        question: str,
    ) -> str:
        """Generate an answer using retrieved context and conversation history."""

        results = self.retrieve(
            question=question,
            limit=5,
        )

        context = self.build_context(results)

        history = self.build_history(
            session_id=session_id,
        )

        prompt = self.build_prompt(
            question=question,
            context=context,
            history=history,
        )

        answer = self.llm_service.generate(
            prompt=prompt,
        )

        return answer