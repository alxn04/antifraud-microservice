# Базовый образ: минимальный Debian (Trixie) + Python 3.12
FROM python:3.12-slim-trixie


COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Устанавливаем uv через официальный установочный скрипт.
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

# Копируем файлы зависимостей проекта.
# pyproject.toml — описание проекта и зависимостей.
# uv.lock — зафиксированные версии зависимостей.
COPY pyproject.toml uv.lock ./

# Устанавливаем зависимости проекта.
RUN uv sync --locked

# Копируем исходный код приложения.
COPY ./src ./src

# Команда запуска контейнера.
CMD ["uv", "run", "src/run.py"]