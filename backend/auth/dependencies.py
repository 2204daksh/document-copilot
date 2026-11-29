"""Auth dependencies — verify Supabase JWT and set the current user context."""

from typing import Any

import httpx
from fastapi import Header

from core.config import settings
from core.context import UserContext, set_current_user_context
from core.exceptions import UnauthorizedError


async def _verify_supabase_token(access_token: str) -> dict[str, Any]:
    """Call Supabase Auth /auth/v1/user to validate the JWT and return the user payload."""
    url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/user"
    headers = {"Authorization": f"Bearer {access_token}"}
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
    if response.status_code != 200:
        raise UnauthorizedError()
    return response.json()


async def get_user_context(
    authorization: str | None = Header(None),
) -> UserContext:
    """FastAPI dependency: verify the Supabase JWT, set context, return UserContext.

    Rejects missing, malformed, expired, or invalid tokens with 401 before
    any chat or retrieval work proceeds. Fills `id` and `email` from the
    verified Supabase user. After this runs, `get_current_user()` works.
    """
    if authorization is None or not authorization.startswith("Bearer "):
        raise UnauthorizedError()

    access_token = authorization.removeprefix("Bearer ")
    payload = await _verify_supabase_token(access_token)
    user_context = UserContext(
        id=payload["id"],
        email=payload.get("email") or "",
    )
    set_current_user_context(user_context)
    return user_context
