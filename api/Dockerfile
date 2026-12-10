FROM python:3.12-slim

WORKDIR /app

COPY alembic.ini ./alembic.ini
COPY migrations ./migrations

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

COPY api/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY api/main.py ./main.py
COPY src/credit_risk ./credit_risk
COPY reports/models/default_model_v2.joblib ./reports/models/default_model_v2.joblib

RUN useradd --uid 10001 --no-create-home appuser

USER 10001

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
