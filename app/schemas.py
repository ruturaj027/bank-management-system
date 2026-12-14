from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CustomerCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    password: str = Field(min_length=12, max_length=128)


class CustomerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_number: str
    full_name: str
    email: EmailStr
    phone: str | None
    is_active: bool
    created_at: datetime


class AccountCreate(BaseModel):
    account_type: Literal["savings"] = "savings"
    currency: str = Field(default="INR", pattern=r"^[A-Z]{3}$")


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_number: str
    customer_id: int
    account_type: str
    balance: Decimal
    status: Literal["active", "inactive", "frozen"]
    currency: str
    created_at: datetime


class MoneyMovementCreate(BaseModel):
    amount: Decimal = Field(gt=Decimal("0"), max_digits=19, decimal_places=2)
    description: str | None = Field(default=None, max_length=500)


class TransferCreate(MoneyMovementCreate):
    recipient_account_number: str = Field(min_length=5, max_length=20)


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    counterparty_account_id: int | None
    transfer_reference: str | None
    transaction_type: Literal[
        "deposit",
        "withdrawal",
        "transfer_in",
        "transfer_out",
    ]
    amount: Decimal
    balance_after: Decimal
    description: str | None
    created_at: datetime

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"]