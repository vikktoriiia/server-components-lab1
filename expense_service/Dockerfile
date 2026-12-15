FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY expense_service/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY expense_service/ ./expense_service/
COPY proto/ ./proto/

WORKDIR /app/expense_service

RUN chmod +x entrypoint.sh

USER appuser

EXPOSE 8080

CMD ["/bin/sh", "/app/expense_service/entrypoint.sh"]
