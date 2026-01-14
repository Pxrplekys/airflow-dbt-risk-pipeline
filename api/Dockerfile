FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir .

COPY . /app

EXPOSE 8000
CMD ["bash", "-c", "python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
