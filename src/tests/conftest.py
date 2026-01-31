import json
import httpx
import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport

from app.main import app
from app.dependencies import get_redis as real_get_redis


class FakeRedis:
    def __init__(self, initial=None):
        self.store = {} if initial is None else dict(initial)
        self.get_calls = []
        self.set_calls = []

    async def get(self, key):
        self.get_calls.append(key)
        val = self.store.get(key)
        return json.dumps(val) if val is not None else None

    async def set(self, key, value):
        self.set_calls.append((key, value))
        try:
            self.store[key] = json.loads(value)
        except Exception:
            self.store[key] = value


@pytest_asyncio.fixture
def fake_redis():
    return FakeRedis()


@pytest_asyncio.fixture
async def async_client(fake_redis):
    """Асинхронный клиент для тестирования с переопределённой зависимостью get_redis."""

    async def _get_redis_override():
        return fake_redis

    app.dependency_overrides[real_get_redis] = _get_redis_override
    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            yield client
    app.dependency_overrides.pop(real_get_redis, None)
