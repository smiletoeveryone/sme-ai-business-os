FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY sme sme
RUN pip install --no-cache-dir uv && uv sync --locked --no-dev
COPY alembic alembic
COPY alembic.ini .
RUN useradd --create-home app
USER app
ENV PATH="/app/.venv/bin:$PATH"
CMD ["sh","-c","alembic upgrade head && exec uvicorn sme.api:app --host 0.0.0.0 --port 8000"]
