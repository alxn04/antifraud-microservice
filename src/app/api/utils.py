from datetime import datetime, date
from app.schemas.loan import Loan
from app.schemas.user import User
import hashlib
import json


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


def make_user_hash(user: User) -> str:
    """Функция создания hash-ключа на основе данных о заёмщике"""
    payload = {
        "phone_number": user.phone_number,
        "birth_date": user.birth_date.isoformat(),
        "loans_history": len(user.loans_history),
    }
    raw = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()
