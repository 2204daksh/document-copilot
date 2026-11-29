import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel

from domain.enums import MessageRole


class CreateChatThreadRequest(BaseModel):
    title: str = "New chat"


class UpdateChatThreadRequest(BaseModel):
    title: str


class ChatThreadResponse(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ChatMessageResponse(BaseModel):
    id: uuid.UUID
    thread_id: uuid.UUID
    role: MessageRole
    content: str | None
    message_parts: list[dict[str, Any]] | None
    sequence: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class StreamChatRequest(BaseModel):
    thread_id: uuid.UUID
    messages: list[dict[str, Any]] = []


class StreamChatResponse(BaseModel):
    thread_id: uuid.UUID
    assistant_message_id: uuid.UUID
