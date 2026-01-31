from fastapi import FastAPI, Request
import time
from redis.asyncio import Redis
from contextlib import asynccontextmanager
from app.logger import logger
from app.api import antifraud as antifraud_router
from app.config import get_settings
from prometheus_client import Counter, Histogram
from app.api import metrics as metrics_router

settings = get_settings()
logger.info(
    f"Starting {settings.app_name} v{settings.app_version} on {settings.host}:{settings.port}"
)

# Prometheus metrics (global default registry)
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path", "status"],
)


def get_redis():
    return app.state.redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = Redis(host="redis", port=6379)
    yield
    await app.state.redis.aclose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description="Сервис для проверки наличия стоп-факторов у заёмщика",
    lifespan=lifespan,
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    elapsed = time.time() - start
    status = str(response.status_code)
    path = request.url.path

    # Record metrics (labels: method, path, status)
    REQUEST_COUNT.labels(method=request.method, path=path, status=status).inc()
    REQUEST_LATENCY.labels(method=request.method, path=path, status=status).observe(
        elapsed
    )

    return response


app.include_router(antifraud_router.router)
app.include_router(metrics_router.router)
