FROM python:3.12.8-slim
WORKDIR /app
COPY . .
ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1
CMD ["python", "-m", "safety_audit.cli", "--input", "sample_calls.jsonl", "--output", "artifacts/audit_events.jsonl"]
