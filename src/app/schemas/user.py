from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field, field_validator


class Loan(BaseModel):
    amount: int = Field(ge=0)
    loan_date: datetime.date
    is_closed: bool

    @field_validator("loan_date", mode="before")
    def parse_loan_date(cls, v):
        if isinstance(v, datetime.date):
            return v
        try:
            return datetime.strptime(v, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Дата должна быть в формате DD.MM.YYYY")


class User(BaseModel):
    birth_date: datetime.date
    phone_number: str
    loans_history: List[Loan]

    @field_validator("birth_date", mode="before")
    def parse_birth_date(cls, v):
        if isinstance(v, datetime.date):
            return v
        try:
            return datetime.strptime(v, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Дата должна быть в формате DD.MM.YYYY")
