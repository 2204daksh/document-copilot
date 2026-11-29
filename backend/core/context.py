import uuid

from pydantic import BaseModel


class UserContext(BaseModel):
    id: uuid.UUID
    email: str
