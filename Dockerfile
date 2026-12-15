FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home appuser

COPY app.py auth.py config.py extensions.py models.py views.py schemas.py .
COPY migrations/ ./migrations/
COPY entrypoint.sh .

RUN chmod +x entrypoint.sh

USER appuser

EXPOSE 8080

CMD ["/bin/sh", "/app/entrypoint.sh"]