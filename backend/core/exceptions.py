from fastapi import HTTPException, status

from domain.enums import ErrorCode


class AppError(HTTPException):
    """Base custom exception carrying an ErrorCode and human-readable message."""

    error_code: ErrorCode = ErrorCode.BAD_REQUEST

    def __init__(
        self, message: str, error_code: ErrorCode | None = None
    ) -> None:
        code = error_code or self.error_code
        super().__init__(status_code=self.http_status(), detail=message)
        self.error_code = code
        self.enum_message = message

    def http_status(self) -> int:
        if self.error_code is ErrorCode.UNAUTHORIZED:
            return status.HTTP_401_UNAUTHORIZED
        if self.error_code in (
            ErrorCode.FORBIDDEN,
            ErrorCode.CHAT_THREAD_FORBIDDEN,
        ):
            return status.HTTP_403_FORBIDDEN
        return status.HTTP_400_BAD_REQUEST


class UnauthorizedError(AppError):
    error_code = ErrorCode.UNAUTHORIZED

    def __init__(
        self, message: str = "Missing, expired, or invalid token"
    ) -> None:
        super().__init__(message, ErrorCode.UNAUTHORIZED)
        self.headers = {"WWW-Authenticate": "Bearer"}

    def http_status(self) -> int:
        return status.HTTP_401_UNAUTHORIZED


class ForbiddenError(AppError):
    error_code = ErrorCode.FORBIDDEN

    def __init__(
        self, message: str = "You do not have access to this resource"
    ) -> None:
        super().__init__(message, ErrorCode.FORBIDDEN)

    def http_status(self) -> int:
        return status.HTTP_403_FORBIDDEN


class BadRequestError(AppError):
    error_code = ErrorCode.BAD_REQUEST

    def __init__(
        self,
        error_code: ErrorCode = ErrorCode.BAD_REQUEST,
        error_message: str = "Bad request",
    ) -> None:
        super().__init__(error_message, error_code)
        self.error_message = error_message

    def http_status(self) -> int:
        return status.HTTP_400_BAD_REQUEST
