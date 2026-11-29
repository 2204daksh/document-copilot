"""Chat threads + streaming chat router."""

import uuid

from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse

from auth.dependencies import get_user_context
from core.exceptions import AppError
from dto.chat import (
    ChatMessageResponse,
    ChatThreadResponse,
    CreateChatThreadRequest,
    StreamChatRequest,
    UpdateChatThreadRequest,
)
from dto.error_response import ErrorResponse
from service import chat as chat_service

router = APIRouter(
    prefix="/chat",
    tags=["chat"],
    dependencies=[Depends(get_user_context)],
)


def _raise_if_error(error_response: ErrorResponse) -> None:
    """Route maps a service ErrorResponse to a raised AppError (FastAPI handler renders it)."""
    raise AppError(error_response.enum_message, error_response.error_code)


@router.get("/threads", response_model=list[ChatThreadResponse])
async def list_chat_threads() -> list[ChatThreadResponse]:
    threads = await chat_service.list_threads_for_user()
    return [ChatThreadResponse.model_validate(thread) for thread in threads]


@router.post(
    "/threads",
    response_model=ChatThreadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_chat_thread(
    body: CreateChatThreadRequest,
) -> ChatThreadResponse:
    thread = await chat_service.create_thread_for_user(body.title)
    return ChatThreadResponse.model_validate(thread)


@router.get("/threads/{thread_id}", response_model=ChatThreadResponse)
async def get_chat_thread(thread_id: uuid.UUID) -> ChatThreadResponse:
    thread_or_error = await chat_service.get_owned_thread(thread_id)
    if isinstance(thread_or_error, ErrorResponse):
        _raise_if_error(thread_or_error)
    return ChatThreadResponse.model_validate(thread_or_error)


@router.get(
    "/threads/{thread_id}/messages",
    response_model=list[ChatMessageResponse],
)
async def load_chat_message_history(
    thread_id: uuid.UUID,
) -> list[ChatMessageResponse]:
    messages_or_error = await chat_service.load_message_history(thread_id)
    if isinstance(messages_or_error, ErrorResponse):
        _raise_if_error(messages_or_error)
    return [
        ChatMessageResponse.model_validate(message)
        for message in messages_or_error
    ]


@router.patch("/threads/{thread_id}", response_model=ChatThreadResponse)
async def update_chat_thread(
    thread_id: uuid.UUID,
    body: UpdateChatThreadRequest,
) -> ChatThreadResponse:
    thread_or_error = await chat_service.update_thread_title(
        thread_id, body.title
    )
    if isinstance(thread_or_error, ErrorResponse):
        _raise_if_error(thread_or_error)
    return ChatThreadResponse.model_validate(thread_or_error)


@router.delete("/threads/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_thread(thread_id: uuid.UUID) -> None:
    error_response = await chat_service.delete_thread(thread_id)
    if isinstance(error_response, ErrorResponse):
        _raise_if_error(error_response)


@router.post("/stream", response_model=None)
async def stream_chat(body: StreamChatRequest) -> StreamingResponse:
    # validate ownership BEFORE streaming starts
    thread_or_error = await chat_service.get_owned_thread(body.thread_id)
    if isinstance(thread_or_error, ErrorResponse):
        _raise_if_error(thread_or_error)

    async def event_generator():
        async for streamed_chunk in chat_service.stream_stubbed_chat_turn(
            body.thread_id, body.messages
        ):
            yield streamed_chunk

    return StreamingResponse(event_generator(), media_type="text/plain")
