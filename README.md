# Antifraud Service

Небольшой сервис для проверки наличия стоп-факторов у заёмщика.

* сервис написан на FastAPI с использованием Pydantic
* для функционала сервиса написаны тесты с использованием Pytest
* сервис инструментирован Prometheus-метриками
* сервис обёрнут в Docker
* сервис использует Redis
* метрики сервиса отрисованы в Grafana
* сервис реализует базовые метрики:
    * количество запросов (с разбивкой по HTTP-статусам ответов)
    * время ответа на запрос (с разбивкой по HTTP-статусам ответов)


## 📌 Описание
Сервис принимает набор данных клиента (дата рождения, номер телефона, история займов) и выполняет следующие проверки:
- телефон должен начинаться с `+7` или `8`
- возраст должен быть >= 18 лет
- все займы в `loans_history` должны быть закрыты (`is_closed == True`)

Если хотя бы одна проверка не пройдена — в ответе возвращается список стоп-факторов и `result: false`. Результаты кэшируются в Redis по хэшу данных клиента.


## API
### POST /antifraud/check
Проверка наличия стоп-факторов у заёмщика 

Request JSON:
```json
{
  "birth_date": "DD.MM.YYYY",
  "phone_number": "+79131234567",
  "loans_history": [
    {"amount": 10000, "loan_date": "22.10.2025", "is_closed": true}
  ]
}
```

Response JSON:
```json
{
  "stop_factors": ["age less 18", "incorrect phone", "not clean loan_history"],
  "result": false
}
```

Примеры:
- Успешный кейс (нет стоп-факторов) — `stop_factors: []`, `result: true`.
- Если есть незакрытый займ — `stop_factors` содержит `not clean loan_history`.

## Логика и кеширование

1. При запросе сервис рассчитывает `key = sha256(payload)` (по `phone_number`, `birth_date` и длине `loans_history`).
2. Если результат есть в Redis — возвращается кэшированный ответ.
3. Если нет — выполняются проверки (см. выше), результат сохраняется в Redis и возвращается клиенту.

## Метрики и мониторинг
- Endpoint `/metrics` отдаёт Prometheus-метрики (формат `text/plain; version=0.0.4`).
- Отслеживаем:
  - `http_requests_total{method,path,status}` — количество запросов (по статусам/пути)
  - `http_request_duration_seconds_bucket` → используем `histogram_quantile(0.95, ...)` в Grafana для p95



## Инструкция по запуску

### 1) Быстрый запуск с Docker Compose 
- Собрать и поднять весь стек (app + redis + prometheus + grafana):

```bash
docker compose up -d --build app
```


Проверки после поднятия:
- Приложение: http://localhost:8080
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (логин: **admin**, пароль: **admin**)

Пример запроса к API:

```bash
curl -s -X POST http://localhost:8080/antifraud/check \
  -H "Content-Type: application/json" \
  -d '{"birth_date":"15.10.2000","phone_number":"+79131234567","loans_history":[]}'
```


Grafana: откройте дашборд `Antifraud Service Metrics` (UID: `antifraud-metrics`). Панели:
- Requests — increase (за 5m)
- Request latency p95 (5m)
- HTTP 422 errors (5m)

---

### 2) Тестирование
- Через Docker Compose:

```bash
docker compose run --rm test
```

- С покрытием:

```bash
docker compose run --rm test-cov
```

