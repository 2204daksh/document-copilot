from pydantic import BaseModel

from domain.enums import ErrorCode


class ErrorResponse(BaseModel):
    error_code: ErrorCode
    enum_message: str
