from typing import Annotated, Any

import httpx
from fastapi import Depends, Header

from core.config import settings
from core.context import UserContext
from core.exceptions import AuthError


async def _verify_supabase_token(access_token: str) -> dict[str, Any]:
    """Call Supabase Auth /auth/v1/user to validate the JWT and return the user payload."""
    url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/user"
    headers = {"Authorization": f"Bearer {access_token}"}
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
    if response.status_code != 200:
        raise AuthError()
    return response.json()


async def get_user_context(
    authorization: str | None = Header(None),
) -> UserContext:
    """FastAPI dependency: verify the Supabase JWT and return a fixed-shape UserContext."""
    if authorization is None or not authorization.startswith("Bearer "):
        raise AuthError()

    access_token = authorization.removeprefix("Bearer ")
    payload = await _verify_supabase_token(access_token)
    return UserContext(
        id=payload["id"],
        email=payload.get("email") or "",
    )


UserContextDep = Annotated[UserContext, Depends(get_user_context)]
