"""Pydantic schemas for inventory API contracts."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductCreate(BaseModel):
    """Payload to create a product."""

    sku: str = Field(min_length=3, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    quantity: int = Field(default=0, ge=0)
    unit_price: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=80)
    is_active: bool = True


class ProductUpdate(BaseModel):
    """Partial payload to update a product."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    quantity: int | None = Field(default=None, ge=0)
    unit_price: float | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    is_active: bool | None = None


class ProductReplace(ProductCreate):
    """Full payload to replace a product."""


class ProductOut(BaseModel):
    """Public product representation returned by the API."""

    id: uuid.UUID
    sku: str
    name: str
    description: str | None
    quantity: int
    unit_price: float
    category: str
    is_active: bool
    image_filename: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {'from_attributes': True}


class StockAdjust(BaseModel):
    """Payload to adjust product stock."""

    delta: int
    reason: str = Field(min_length=1, max_length=255)


class ExportAccepted(BaseModel):
    """Response when an export job is accepted."""

    job: str
    file: str
    message: str


class ProductListQuery(BaseModel):
    """Query string filters for listing products."""

    model_config = ConfigDict(extra='ignore')

    q: str | None = Field(default=None, min_length=1)
    category: str | None = None
    min_qty: int | None = Field(default=None, ge=0)
    max_qty: int | None = Field(default=None, ge=0)
    is_active: bool | None = None
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=200)

    @field_validator('q', 'category', mode='before')
    @classmethod
    def empty_str_to_none(cls, value: object) -> object:
        """Normalize empty query strings to None.

        Args:
            value: Raw query value.

        Returns:
            object: None when empty, otherwise the original value.
        """
        if value == '':
            return None
        return value

    @field_validator('min_qty', 'max_qty', 'is_active', mode='before')
    @classmethod
    def blank_to_none(cls, value: object) -> object:
        """Normalize blank optional fields to None.

        Args:
            value: Raw query value.

        Returns:
            object: None when blank, otherwise the original value.
        """
        if value == '' or value is None:
            return None
        return value
