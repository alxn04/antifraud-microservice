from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

router = APIRouter(tags=["Observability"])


@router.get("/metrics", summary="Возвращает базовые метрики сервиса")
def get_metrics_endpoint() -> Response:
    """Эндпоинт для получения метрик сервиса"""
    try:
        metrics_output = generate_latest()
    except Exception as e:
        # Возвращаем 500 если не удаётся сгенерировать метрики
        from fastapi import HTTPException

        raise HTTPException(
            status_code=500, detail=f"Failed to generate metrics: {str(e)}"
        )

    return Response(content=metrics_output, media_type=CONTENT_TYPE_LATEST)
