FROM python:3.11-slim AS base

COPY --from=ghcr.io/astral-sh/uv:0.12.23 /uv /uvx /bin/

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV UV_PYTHON_DOWNLOADS=never
ENV PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock README.md .python-version ./

RUN uv sync --locked --no-dev --no-install-project

COPY src/ src/

RUN uv sync --locked --no-dev


FROM base AS gateway

EXPOSE 8000

CMD ["uvicorn", "rskd.app.gateway:app", "--host", "0.0.0.0", "--port", "8000"]


FROM base AS processing

COPY scripts/download_model.py scripts/download_model.py

RUN python scripts/download_model.py

ENV RSKD_MODEL_PATH=/app/models/ssd_mobilenet_v1.onnx

EXPOSE 8001

CMD ["uvicorn", "rskd.app.service:app", "--host", "0.0.0.0", "--port", "8001"]
