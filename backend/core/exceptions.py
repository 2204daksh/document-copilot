from fastapi import HTTPException, status


class AuthError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing, expired, or invalid Supabase token",
            headers={"WWW-Authenticate": "Bearer"},
        )
