"""Shared response schemas used across API blueprints."""

from pydantic import BaseModel, Field


class MessageOut(BaseModel):
    """Simple message payload."""

    message: str


class ErrorOut(BaseModel):
    """Error detail payload."""

    detail: str


class UploadResult(BaseModel):
    """Result returned after uploading a product image."""

    sku: str
    filename: str
    notes: str | None = None
    message: str = Field(default='Image uploaded')
