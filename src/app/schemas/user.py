from datetime import datetime
from typing import List

from pydantic import BaseModel, Field, field_validator


class Loan(BaseModel):
    """Схема для информации о займе"""

    amount: int = Field(ge=0, description="Сумма займа", examples=[1000, 20000])
    loan_date: datetime.date = Field(
        description="Дата займа",
        examples=["15.10.2025"],
    )
    is_closed: bool = Field(description="Флаг закрытия займа", example=[True, False])

    @field_validator("loan_date", mode="before")
    def parse_loan_date(cls, v):
        if isinstance(v, datetime.date):
            return v
        try:
            return datetime.strptime(v, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Дата должна быть в формате DD.MM.YYYY")


class User(BaseModel):
    """Схема для информации о заёмщике"""

    birth_date: datetime.date = Field(
        description="Дата рождения",
        examples=["15.10.2025"],
    )
    phone_number: str = Field(
        description="Номер телефона",
        example=["+79133787214", "89037689975"],
        pattern=r"^\+?\d{7,15}$",
    )
    loans_history: List[Loan] = Field(default=[], description="История займов")

    @field_validator("birth_date", mode="before")
    def parse_birth_date(cls, v):
        if isinstance(v, datetime.date):
            return v
        try:
            return datetime.strptime(v, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Дата должна быть в формате DD.MM.YYYY")
