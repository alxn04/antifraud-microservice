from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator


class Loan(BaseModel):
    """Схема для информации о займе"""

    amount: int = Field(ge=0, description="Сумма займа", examples=[1000, 20000])
    loan_date: date = Field(
        description="Дата займа",
        examples=["15.10.2025"],
    )
    is_closed: bool = Field(description="Флаг закрытия займа", examples=[True, False])

    @field_validator("loan_date", mode="before")
    def parse_loan_date(cls, v):
        if isinstance(v, date):
            return v
        try:
            return datetime.strptime(v, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Дата должна быть в формате DD.MM.YYYY")
