import re
import pytest


@pytest.mark.asyncio
async def test_metrics_exposed(async_client):
    """Тест успешной генерации метрик"""
    payload = {
        "birth_date": "15.10.2000",
        "phone_number": "+79133787214",
        "loans_history": [
            {"amount": 10000, "loan_date": "15.10.2025", "is_closed": True}
        ],
    }

    r = await async_client.post("/antifraud/check", json=payload)
    assert r.status_code == 200

    m = await async_client.get("/metrics")
    assert m.status_code == 200
    body = m.text

    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body
    assert 'path="/antifraud/check"' in body
    assert 'status="200"' in body

    match = re.search(
        r'http_requests_total\{[^}]*path="/antifraud/check"[^}]*\}\s([0-9\.e+-]+)', body
    )
    assert match is not None
    value = float(match.group(1))
    assert value >= 1.0


@pytest.mark.asyncio
async def test_metrics_generation_failure(async_client, monkeypatch):
    """Тест ошибки генерации метрик"""

    def fail(*args, **kwargs):
        raise RuntimeError("test failure")

    # Патчим функцию прямо в модуле эндпоинта, потому что она там импортирована
    monkeypatch.setattr("app.api.metrics.generate_latest", fail)

    r = await async_client.get("/metrics")
    assert r.status_code == 500
    body = r.json()
    assert "Failed to generate metrics" in body.get("detail", "")
