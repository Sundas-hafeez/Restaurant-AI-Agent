"""Pydantic models that reject bad input."""
from datetime import date, time
from typing import Literal

from pydantic import BaseModel, Field

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class OrderItem(BaseModel):
    code: str  # menu code, e.g. M3
    quantity: int = Field(ge=1, le=20)


class OrderRequest(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(pattern=EMAIL)
    address: str = Field(min_length=5)
    area: Literal["Clifton", "DHA", "Saddar", "PECHS"]
    items: list[OrderItem] = Field(min_length=1)


class ReservationRequest(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(pattern=EMAIL)
    date: date
    start_time: time
    party_size: int = Field(ge=1, le=10)


class ComplaintRequest(BaseModel):
    order_id: str
    description: str = Field(min_length=5)
