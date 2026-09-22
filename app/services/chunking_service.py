from typing import Literal

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    SentenceTransformersTokenTextSplitter,
)


ChunkingStrategy = Literal["recursive", "sentence"]


class ChunkingService:

    def chunk_text(
        self,
        text: str,
        strategy: ChunkingStrategy,
    ) -> list[str]:

        if not text.strip():
            return []

        if strategy == "recursive":
            return self._recursive_chunk(text)

        if strategy == "sentence":
            return self._sentence_chunk(text)

        raise ValueError(
            f"Unsupported chunking strategy: {strategy}"
        )

    @staticmethod
    def _recursive_chunk(text: str) -> list[str]:

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                "",
            ],
        )

        return splitter.split_text(text)

    @staticmethod
    def _sentence_chunk(text: str) -> list[str]:

        splitter = SentenceTransformersTokenTextSplitter(
            chunk_overlap=20,
            tokens_per_chunk=128,
        )

        return splitter.split_text(text)