from fastapi import APIRouter, Response, status
from app.schemas.user import User, CheckResponse
from app.schemas.loan import Loan
from datetime import date


def is_clear_loan_history(loans: list[Loan]) -> bool:
    """Функция проверки кредитной истории, возвращает False если есть >= 1 незакрытых кредитов"""
    is_clear = True
    for loan in loans:
        if loan.is_closed is False:
            is_clear = False
            break
    return is_clear


def calculate_age(birth_date: date) -> int:
    today = date.today()
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years


router = APIRouter(prefix="/antifraud", tags=["Antifraud"])


@router.post(
    path="/check",
    response_model=CheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Проверяет наличие стоп-факторов у заёмщика",
)
def check_info(user: User) -> CheckResponse:
    """
    Проверка наличия стоп-факторов

    - **birth_date**: дата рождения
    - **phone_number**: номер телефона
    - **loans_history**: история займов
    """
    stop_factors = []
    if not user.phone_number.startswith("+7") and not user.phone_number.startswith("8"):
        stop_factors.append("incorrect phone")
    if not is_clear_loan_history(user.loans_history):
        stop_factors.append("not clean loan history")
    if calculate_age(user.birth_date) < 18:
        stop_factors.append("age less 18")
    result = len(stop_factors) == 0  # True, если нет стоп-факторов
    return CheckResponse(stop_factors=stop_factors, result=result)
