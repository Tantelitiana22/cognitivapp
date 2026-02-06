from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class MessageRequest(BaseModel):
    message: str = Field(..., min_length=1)
    context: Optional[Dict[str, Any]] = None


class PublishRequest(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)
    format: str = Field(..., pattern="^(markdown|pdf)$")
    email: Optional[str] = None
    email_subject: Optional[str] = None
    email_body: Optional[str] = None
