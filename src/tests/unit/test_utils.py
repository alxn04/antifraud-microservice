import pytest
from datetime import date, timedelta
from app.api.utils import is_clear_loan_history, calculate_age
from app.schemas.loan import Loan


@pytest.mark.parametrize(
    "birth_date, expected",
    [
        (date.today(), 0),
        (date.today() + timedelta(20), -1),
        (date.today() - timedelta(365), 1),
        (date.today() - timedelta(365 * 18), 17),
        (date(date.today().year - 18, date.today().month, date.today().day), 18),
    ],
)
def test_age(birth_date, expected):
    assert calculate_age(birth_date) == expected


@pytest.mark.parametrize(
    "loan_history,expected",
    [
        ([Loan(amount=1000, loan_date="5.08.2024", is_closed=True)], True),
        ([], True),
        ([Loan(amount=1000, loan_date="10.10.2020", is_closed=False)], False),
        (
            [
                Loan(amount=1000, loan_date="10.12.2025", is_closed=True),
                Loan(amount=200000, loan_date="10.12.2000", is_closed=True),
            ],
            True,
        ),
        (
            [
                Loan(amount=1000, loan_date="10.12.2025", is_closed=True),
                Loan(amount=200000, loan_date="10.12.2000", is_closed=False),
            ],
            False,
        ),
    ],
)
def test_loan_histories(loan_history: list[Loan], expected):
    """Проверка разных вариантов кредитной истории."""
    assert is_clear_loan_history(loan_history) == expected
