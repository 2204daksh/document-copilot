"""Data access for chat_threads + chat_messages via Supabase async client."""

import uuid
from typing import Any

from supabase import AsyncClient

from domain.enums import MessageRole

CHAT_THREADS_TABLE = "chat_threads"
CHAT_MESSAGES_TABLE = "chat_messages"


# --- chat_threads ---


async def find_thread_by_id(
    client: AsyncClient,
    thread_id: uuid.UUID,
) -> dict | None:
    result = (
        await client.table(CHAT_THREADS_TABLE)
        .select("*")
        .match({"id": str(thread_id)})
        .execute()
    )
    rows = result.data or []
    return rows[0] if rows else None


async def find_threads_for_user(
    client: AsyncClient,
    user_id: uuid.UUID,
) -> list[dict]:
    result = (
        await client.table(CHAT_THREADS_TABLE)
        .select("*")
        .match({"user_id": str(user_id)})
        .order("updated_at", desc=True)
        .execute()
    )
    return result.data or []


async def insert_thread(
    client: AsyncClient,
    user_id: uuid.UUID,
    title: str,
) -> dict:
    result = (
        await client.table(CHAT_THREADS_TABLE)
        .insert({"user_id": str(user_id), "title": title})
        .execute()
    )
    return (result.data or [{}])[0]


async def update_thread_title(
    client: AsyncClient,
    thread_id: uuid.UUID,
    title: str,
) -> dict:
    result = (
        await client.table(CHAT_THREADS_TABLE)
        .update({"title": title})
        .match({"id": str(thread_id)})
        .execute()
    )
    return (result.data or [{}])[0]


async def delete_thread(client: AsyncClient, thread_id: uuid.UUID) -> None:
    await (
        client.table(CHAT_THREADS_TABLE)
        .delete()
        .match({"id": str(thread_id)})
        .execute()
    )


# --- chat_messages ---


async def find_messages_for_thread_ordered_by_sequence(
    client: AsyncClient,
    thread_id: uuid.UUID,
) -> list[dict]:
    result = (
        await client.table(CHAT_MESSAGES_TABLE)
        .select("*")
        .match({"thread_id": str(thread_id)})
        .order("sequence", desc=False)
        .execute()
    )
    return result.data or []


async def find_next_sequence(client: AsyncClient, thread_id: uuid.UUID) -> int:
    result = (
        await client.table(CHAT_MESSAGES_TABLE)
        .select("sequence")
        .match({"thread_id": str(thread_id)})
        .order("sequence", desc=True)
        .limit(1)
        .execute()
    )
    rows = result.data or []
    return (rows[0]["sequence"] + 1) if rows else 0


async def insert_user_message(
    client: AsyncClient,
    thread_id: uuid.UUID,
    content: str,
    message_parts: list[dict[str, Any]] | None,
    sequence: int,
) -> dict:
    return await _insert_message(
        client, thread_id, MessageRole.USER, content, message_parts, sequence
    )


async def insert_assistant_message(
    client: AsyncClient,
    thread_id: uuid.UUID,
    content: str,
    message_parts: list[dict[str, Any]] | None,
    sequence: int,
) -> dict:
    return await _insert_message(
        client,
        thread_id,
        MessageRole.ASSISTANT,
        content,
        message_parts,
        sequence,
    )


async def _insert_message(
    client: AsyncClient,
    thread_id: uuid.UUID,
    role: MessageRole,
    content: str,
    message_parts: list[dict[str, Any]] | None,
    sequence: int,
) -> dict:
    payload = {
        "thread_id": str(thread_id),
        "role": role.value,
        "content": content,
        "message_parts": message_parts,
        "sequence": sequence,
    }
    result = await client.table(CHAT_MESSAGES_TABLE).insert(payload).execute()
    return (result.data or [{}])[0]

