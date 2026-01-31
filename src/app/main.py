from fastapi import FastAPI
from redis.asyncio import Redis
from contextlib import asynccontextmanager
from app.logger import logger
from app.api import antifraud
from app.config import get_settings

settings = get_settings()
logger.info(
    f"Starting {settings.app_name} v{settings.app_version} on {settings.host}:{settings.port}"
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
app.include_router(antifraud.router)
