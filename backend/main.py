from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from core.config import settings
from core.exceptions import AppError
from dto.error_response import ErrorResponse
from routes.chat import router as chat_router

app = FastAPI(title="Document Copilot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip() for origin in settings.ALLOWED_ORIGINS.split(",")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.exception_handler(AppError)
async def app_error_handler(
    _unused_request: Request, app_error: AppError
) -> JSONResponse:
    error = ErrorResponse(
        error_code=app_error.error_code, enum_message=app_error.enum_message
    )
    headers = app_error.headers if app_error.headers else None
    return JSONResponse(
        status_code=app_error.status_code,
        content=error.model_dump(mode="json"),
        headers=headers,
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
