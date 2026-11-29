import enum


class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ErrorCode(str, enum.Enum):
    UNAUTHORIZED = "unauthorized"
    FORBIDDEN = "forbidden"
    BAD_REQUEST = "bad_request"
    VALIDATION_ERROR = "validation_error"
    CHAT_THREAD_NOT_FOUND = "chat_thread_not_found"
    CHAT_MESSAGE_NOT_FOUND = "chat_message_not_found"
    CHAT_THREAD_FORBIDDEN = "chat_thread_forbidden"
    CHAT_STREAM_FAILED = "chat_stream_failed"
