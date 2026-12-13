FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias primero en capa cacheable antes de copiar el código fuente
COPY src/backend/pyproject.toml ./backend/pyproject.toml
RUN mkdir -p ./backend/backend \
    && touch ./backend/backend/__init__.py \
    && pip install --no-cache-dir ./backend \
    && rm -rf ./backend/backend

COPY src/backend ./backend
RUN pip install --no-cache-dir --no-deps ./backend

EXPOSE 8000
CMD ["sh", "-c", "alembic -c backend/alembic.ini upgrade head && uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
