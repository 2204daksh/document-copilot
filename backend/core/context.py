import uuid
from contextvars import ContextVar

from pydantic import BaseModel

from core.exceptions import UnauthorizedError


class UserContext(BaseModel):
    """Fixed-shape user context, filled from Supabase Auth after login."""

    id: uuid.UUID
    email: str


_current_user_context: ContextVar[UserContext | None] = ContextVar(
    "current_user_context", default=None
)


def set_current_user_context(user_context: UserContext) -> None:
    """Store the authenticated user context for the current request."""
    _current_user_context.set(user_context)


def clear_current_user_context() -> None:
    """Clear the authenticated user context for the current request."""
    _current_user_context.set(None)


def get_current_user() -> UserContext:
    """Return the currently authenticated user; 401 if none is set."""
    user_context = _current_user_context.get()
    if user_context is None:
        raise UnauthorizedError()
    return user_context
