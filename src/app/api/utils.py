from datetime import datetime, date
from app.schemas.loan import Loan


def is_clear_loan_history(loans: list[Loan]) -> bool:
    """Функция проверки кредитной истории, возвращает False если есть >= 1 незакрытых кредитов"""
    is_clear = True
    for loan in loans:
        if loan.is_closed is False:
            is_clear = False
            break
    return is_clear


def calculate_age(birth_date: date) -> int:
    if not isinstance(birth_date, date):
        birth_date = datetime.strptime(birth_date, "%d.%m.%Y")
    today = date.today()
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years
