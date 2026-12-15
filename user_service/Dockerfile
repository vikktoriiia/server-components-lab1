FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY user_service/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY user_service/ ./user_service/
COPY proto/ ./proto/

WORKDIR /app/user_service

RUN chmod +x entrypoint.sh

USER appuser

EXPOSE 8080 50051

CMD ["/bin/sh", "/app/user_service/entrypoint.sh"]
