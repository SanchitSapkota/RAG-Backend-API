from pathlib import Path

import fitz


class DocumentExtractionService:

    @staticmethod
    def extract_text(file_path: str) -> str:
        path = Path(file_path)

        if path.suffix.lower() == ".txt":
            return path.read_text(encoding="utf-8")

        if path.suffix.lower() == ".pdf":
            return DocumentExtractionService._extract_pdf(path)

        raise ValueError("Unsupported file type. Only PDF and TXT are allowed.")

    @staticmethod
    def _extract_pdf(path: Path) -> str:
        text_parts: list[str] = []

        with fitz.open(path) as document:
            for page in document:
                text_parts.append(page.get_text())

        return "\n".join(text_parts).strip()