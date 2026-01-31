from fastapi import APIRouter, status, Depends
from app.schemas.user import User, CheckResponse
from app.schemas.loan import Loan
from app.api.utils import is_clear_loan_history, calculate_age, make_user_hash
from app.logger import logger
from app.dependencies import get_redis
from datetime import date
import json

router = APIRouter(prefix="/antifraud", tags=["Antifraud"])
STOP_FACTORS = {
    "birth_date": "age less 18",
    "phone_number": "incorrect phone",
    "loans_history": "not clean loan_history",
}


@router.post(
    path="/check",
    response_model=CheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Проверяет наличие стоп-факторов у заёмщика",
)
async def check_info(user: User, redis_client=Depends(get_redis)) -> CheckResponse:
    """
    Проверка наличия стоп-факторов

    - **birth_date**: дата рождения
    - **phone_number**: номер телефона
    - **loans_history**: история займов
    """
    key = make_user_hash(user)
    raw = await redis_client.get(key)
    stop_factors = json.loads(raw) if raw else None
    if stop_factors is None:
        logger.info(f"Значения {key} нет в кэше Redis")
        stop_factors = []
        if not user.phone_number.startswith("+7") and not user.phone_number.startswith(
            "8"
        ):
            stop_factors.append(STOP_FACTORS["phone_number"])
        if not is_clear_loan_history(user.loans_history):
            stop_factors.append(STOP_FACTORS["loans_history"])
        if calculate_age(user.birth_date) < 18:
            stop_factors.append(STOP_FACTORS["birth_date"])
        await redis_client.set(key, json.dumps(stop_factors))
    result = len(stop_factors) == 0  # True, если нет стоп-факторов
    return CheckResponse(stop_factors=stop_factors, result=result)
