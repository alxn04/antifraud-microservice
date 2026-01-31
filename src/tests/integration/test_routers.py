from fastapi import HTTPException
from app.schemas.user import User, CheckResponse
from app.schemas.loan import Loan
from app.api.antifraud import STOP_FACTORS
import pytest

# ===== /check =====


@pytest.mark.asyncio
async def test_check_returns_true(async_client):
    """Нет стоп-факторов"""
    payload = {"birth_date": "10.10.2000", "phone_number": "89133765676"}
    response = await async_client.post("antifraud/check", json=payload)
    assert response.status_code == 200
    assert response.json() == {"stop_factors": [], "result": True}


@pytest.mark.asyncio
async def test_check_returns_false_birthdate(async_client):
    """Есть стоп-фактор: дата рождения"""
    payload = {
        "birth_date": "10.10.2010",
        "phone_number": "89133765676",
        "loans_history": [
            {
                "amount": 10000,
                "loan_date": "10.10.2025",
                "is_closed": True,
            }
        ],
    }

    response = await async_client.post("/antifraud/check", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "stop_factors": [STOP_FACTORS["birth_date"]],
        "result": False,
    }


@pytest.mark.asyncio
async def test_check_returns_false_phone(async_client):
    """Есть стоп-фактор: телефон"""
    payload = {
        "birth_date": "10.10.2002",
        "phone_number": "39133765676",
        "loans_history": [
            {
                "amount": 10000,
                "loan_date": "10.10.2025",
                "is_closed": True,
            }
        ],
    }

    response = await async_client.post("/antifraud/check", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "stop_factors": [STOP_FACTORS["phone_number"]],
        "result": False,
    }


@pytest.mark.asyncio
async def test_check_returns_false_loans(async_client):
    """Есть стоп-фактор: история займов"""
    payload = {
        "birth_date": "10.10.2002",
        "phone_number": "+79133765676",
        "loans_history": [
            {
                "amount": 10000,
                "loan_date": "10.10.2025",
                "is_closed": False,
            }
        ],
    }

    response = await async_client.post("/antifraud/check", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "stop_factors": [STOP_FACTORS["loans_history"]],
        "result": False,
    }


@pytest.mark.asyncio
async def test_check_returns_false_few_factors(async_client):
    """Есть несколько стоп-факторов"""
    payload = {
        "birth_date": "10.10.2012",
        "phone_number": "+89133765676",
        "loans_history": [
            {
                "amount": 10000,
                "loan_date": "10.10.2025",
                "is_closed": False,
            }
        ],
    }

    response = await async_client.post("/antifraud/check", json=payload)
    assert response.status_code == 200
    assert response.json() == {
        "stop_factors": [
            STOP_FACTORS["phone_number"],
            STOP_FACTORS["loans_history"],
            STOP_FACTORS["birth_date"],
        ],
        "result": False,
    }


@pytest.mark.asyncio
async def test_check_incorrect_date(async_client):
    """Некорректная дата рождения"""
    payload = {"birth_date": "10-10-2000", "phone_number": "89133765676"}

    response = await async_client.post("/antifraud/check", json=payload)

    assert response.status_code == 422

    detail = response.json()["detail"]
    assert detail[0]["loc"] == ["body", "birth_date"]


@pytest.mark.asyncio
async def test_check_incorrect_phone(async_client):
    """Некорректный номер телефона"""
    payload = {"birth_date": "10.10.2000", "phone_number": "a89133765676"}

    response = await async_client.post("/antifraud/check", json=payload)

    assert response.status_code == 422

    detail = response.json()["detail"]
    assert detail[0]["loc"] == ["body", "phone_number"]


@pytest.mark.asyncio
async def test_check_incorrect_loans(async_client):
    """Некорректная история займов"""
    payload = {
        "birth_date": "10.10.2000",
        "phone_number": "89133765676",
        "loans_history": [
            {
                "amount": -10000,
                "loan_date": "10.10.2025",
                "is_closed": True,
            }
        ],
    }

    response = await async_client.post("/antifraud/check", json=payload)

    assert response.status_code == 422
