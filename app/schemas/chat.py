from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(
        min_length=1,
        description="Unique ID for the conversation session.",
    )
    message: str = Field(
        min_length=1,
        description="User's message.",
    )


class ChatResponse(BaseModel):
    session_id: str
    answer: str