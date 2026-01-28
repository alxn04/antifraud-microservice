from fastapi import APIRouter, Response, status


router = APIRouter(
    prefix="/antifraud",
)


@router.get(path="/check")
def check_info():
    pass
