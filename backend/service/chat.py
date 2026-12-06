import uuid
from collections.abc import AsyncGenerator
from typing import Any

from supabase import AsyncClient

from core.context import get_current_user
from database.supabase import get_service_role_client
from domain.enums import ErrorCode
from dto.error_response import ErrorResponse
from repo import chat as chat_repo

PLACEHOLDER_ASSISTANT_TEXT = "Placeholder assistant reply"


async def _supabase() -> AsyncClient:
    return await get_service_role_client()


async def get_owned_thread(thread_id: uuid.UUID) -> dict | ErrorResponse:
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


def extract_user_message_text(messages: list[dict[str, Any]]) -> str:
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


async def run_placeholder_chat_turn(
    thread_id: uuid.UUID,
    messages: list[dict[str, Any]],
) -> AsyncGenerator[str, None]:
    owned = await get_owned_thread(thread_id)
    if isinstance(owned, ErrorResponse):
        return

    supabase = await _supabase()
    user_message_text = extract_user_message_text(messages)
    next_message_sequence = await chat_repo.find_next_sequence(
        supabase, thread_id
    )
    await chat_repo.insert_user_message(
        supabase,
        thread_id,
        user_message_text,
        [{"type": "text", "text": user_message_text}],
        next_message_sequence,
    )

    reply_segments: list[str] = []
    placeholder_segments = [
        PLACEHOLDER_ASSISTANT_TEXT[: len(PLACEHOLDER_ASSISTANT_TEXT) // 2],
        PLACEHOLDER_ASSISTANT_TEXT[len(PLACEHOLDER_ASSISTANT_TEXT) // 2 :],
    ]

    for reply_segment in placeholder_segments:
        reply_segments.append(reply_segment)
        yield reply_segment

    assistant_reply_text = "".join(reply_segments)
    await chat_repo.insert_assistant_message(
        supabase,
        thread_id,
        assistant_reply_text,
        [{"type": "text", "text": assistant_reply_text}],
        next_message_sequence + 1,
    )
