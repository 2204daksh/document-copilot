"""Chat business logic: threads, messages, ownership, stubbed streaming (Supabase)."""

import uuid
from collections.abc import AsyncGenerator
from typing import Any

from supabase import AsyncClient

from core.context import get_current_user
from database.supabase import get_service_role_client
from domain.enums import ErrorCode
from dto.error_response import ErrorResponse
from repo import chat as chat_repo

STUB_ASSISTANT_REPLY = "Stubbed assistant reply"


async def _supabase() -> AsyncClient:
    """Service-role Supabase client (shared singleton); called when needed."""
    return await get_service_role_client()


# --- ownership ---


async def get_owned_thread(thread_id: uuid.UUID) -> dict | ErrorResponse:
    """Return owned thread; ErrorResponse CHAT_THREAD_NOT_FOUND; CHAT_THREAD_FORBIDDEN."""
    current_user_id = get_current_user().id
    supabase = await _supabase()
    thread = await chat_repo.find_thread_by_id(supabase, thread_id)
    if thread is None:
        return ErrorResponse(
            error_code=ErrorCode.CHAT_THREAD_NOT_FOUND,
            enum_message="Chat thread not found",
        )
    if uuid.UUID(thread["user_id"]) != current_user_id:
        return ErrorResponse(
            error_code=ErrorCode.CHAT_THREAD_FORBIDDEN,
            enum_message="You do not have access to this chat thread",
        )
    return thread


# --- threads ---


async def list_threads_for_user() -> list[dict]:
    supabase = await _supabase()
    return await chat_repo.find_threads_for_user(
        supabase, get_current_user().id
    )


async def create_thread_for_user(title: str) -> dict:
    supabase = await _supabase()
    return await chat_repo.insert_thread(supabase, get_current_user().id, title)


async def update_thread_title(
    thread_id: uuid.UUID, title: str
) -> dict | ErrorResponse:
    owned = await get_owned_thread(thread_id)
    if isinstance(owned, ErrorResponse):
        return owned
    supabase = await _supabase()
    return await chat_repo.update_thread_title(supabase, thread_id, title)


async def delete_thread(thread_id: uuid.UUID) -> ErrorResponse | None:
    owned = await get_owned_thread(thread_id)
    if isinstance(owned, ErrorResponse):
        return owned
    supabase = await _supabase()
    await chat_repo.delete_thread(supabase, thread_id)
    return None


# --- messages ---


async def load_message_history(
    thread_id: uuid.UUID,
) -> list[dict] | ErrorResponse:
    owned = await get_owned_thread(thread_id)
    if isinstance(owned, ErrorResponse):
        return owned
    supabase = await _supabase()
    return await chat_repo.find_messages_for_thread_ordered_by_sequence(
        supabase, thread_id
    )


# --- streaming stub ---


def _extract_latest_user_text(messages: list[dict[str, Any]]) -> str:
    if not messages:
        return ""
    last_message = messages[-1]
    parts = last_message.get("parts")
    if isinstance(parts, list):
        text_parts = [
            part.get("text", "")
            for part in parts
            if isinstance(part, dict) and part.get("type") == "text"
        ]
        if text_parts:
            return " ".join(text_parts)
    content = last_message.get("content")
    return content if isinstance(content, str) else ""


async def stream_stubbed_chat_turn(
    thread_id: uuid.UUID,
    messages: list[dict[str, Any]],
) -> AsyncGenerator[str, None]:
    """Validate ownership, persist user message, stream stub, persist assistant only on success."""
    owned = await get_owned_thread(thread_id)
    if isinstance(owned, ErrorResponse):
        return

    supabase = await _supabase()
    user_text = _extract_latest_user_text(messages)
    user_sequence = await chat_repo.find_next_sequence(supabase, thread_id)
    await chat_repo.insert_user_message(
        supabase,
        thread_id,
        user_text,
        [{"type": "text", "text": user_text}],
        user_sequence,
    )

    streamed_chunks: list[str] = []
    stub_chunks = [
        STUB_ASSISTANT_REPLY[: len(STUB_ASSISTANT_REPLY) // 2],
        STUB_ASSISTANT_REPLY[len(STUB_ASSISTANT_REPLY) // 2 :],
    ]

    for streamed_chunk in stub_chunks:
        streamed_chunks.append(streamed_chunk)
        yield streamed_chunk

    # persist only after the assistant stream completes successfully
    assistant_text = "".join(streamed_chunks)
    await chat_repo.insert_assistant_message(
        supabase,
        thread_id,
        assistant_text,
        [{"type": "text", "text": assistant_text}],
        user_sequence + 1,
    )
