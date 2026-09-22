
import json
from typing import Any

import ollama


class LLMService:
    """Handles communication with the local LLM."""

    def __init__(self, model_name: str = "gemma3:4b") -> None:
        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        """Generate a text response from the local LLM."""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        return response["message"]["content"]

    def generate_json(self, prompt: str) -> dict[str, Any]:
        """Generate and parse a JSON response from the local LLM."""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            format="json",
        )

        content = response["message"]["content"]

        return json.loads(content)