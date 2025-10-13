from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    user_id: str = Field(serialization_alias="user_id")
    display_name: str | None = None
    picture_url: str | None = None
    subscribed: bool = False


class UserResponse(UserBase):
    jwt: str


class ExpenseCreate(BaseModel):
    amount: float
    currency: str = "THB"
    date: date | None = None
    bank: str | None = None
    merchant: str | None = None
    raw: dict[str, Any] | None = None


class ExpenseResponse(BaseModel):
    id: int
    amount: float
    currency: str
    date: date | None
    bank: str | None
    merchant: str | None
    raw: dict[str, Any] | None
    created_at: datetime

    class Config:
        from_attributes = True


class OCRResponse(BaseModel):
    text: str
    amount: Optional[float] = None
    date: Optional[date] = None
    bank: Optional[str] = None
    merchant: Optional[str] = None


class LinePayPackageProduct(BaseModel):
    name: str
    quantity: int = 1
    price: int


class LinePayPackage(BaseModel):
    id: str = Field(..., alias="id")
    amount: int
    products: list[LinePayPackageProduct]


class LinePayRedirectUrls(BaseModel):
    confirmUrl: str
    cancelUrl: str


class LinePayReserveRequest(BaseModel):
    amount: int
    currency: str = "THB"
    orderId: str
    packages: list[LinePayPackage]
    redirectUrls: LinePayRedirectUrls


class LinePayReserveResponse(BaseModel):
    transactionId: str
    paymentUrl: dict[str, str]


class LinePayConfirmRequest(BaseModel):
    transactionId: str
    amount: int
    currency: str = "THB"


class LinePayConfirmResponse(BaseModel):
    returnCode: str
    returnMessage: str
    subscription_expires_at: datetime | None = None

