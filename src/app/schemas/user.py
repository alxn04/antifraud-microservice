from datetime import date, datetime
from typing import List
from app.schemas.loan import Loan
from pydantic import BaseModel, Field, field_validator


class User(BaseModel):
    """Схема для информации о заёмщике"""

    birth_date: date = Field(
        description="Дата рождения",
        examples=["25.10.2025"],
    )
    phone_number: str = Field(
        description="Номер телефона",
        examples=["+79133787215", "89037689975"],
        pattern=r"^\+?\d{7,15}$",
    )
    loans_history: List[Loan] = Field(
        default=[],
        description="История займов",
    )
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "birth_date": "15.10.2000",
                    "phone_number": "+79133787214",
                    "loans_history": [
                        {"amount": 10000, "loan_date": "15.10.2025", "is_closed": True}
                    ],
                }
            ]
        }
    }

    @field_validator("birth_date", mode="before")
    def parse_birth_date(cls, v):
        if isinstance(v, date):
            return v
        try:
            return datetime.strptime(v, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Дата должна быть в формате DD.MM.YYYY")


class CheckResponse(BaseModel):
    """Схема результата проверки заёмщика"""

    stop_factors: List[str] = Field(
        default=[],
        description="Стоп-факторы",
        examples=["incorrect_phone", "age less 18"],
    )
    result: bool = Field(description="Результат проверки", examples=[True, False])
