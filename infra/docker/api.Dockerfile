FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-writer libreoffice-calc libreoffice-impress fonts-dejavu fonts-liberation poppler-utils tesseract-ocr tesseract-ocr-vie \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv
WORKDIR /srv
COPY pyproject.toml uv.lock alembic.ini ./
COPY apps/api apps/api
RUN uv sync --frozen --all-packages --no-dev
ENV PATH="/srv/.venv/bin:$PATH" HOME=/tmp
RUN useradd --create-home app && mkdir -p /srv/.local/files && chown -R app /srv/.local
USER app
CMD ["uvicorn", "knowledgehub.app.main:create_app", "--factory", "--host", "127.0.0.1", "--port", "8100"]
