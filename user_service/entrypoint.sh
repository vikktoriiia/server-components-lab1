#!/bin/sh
set -e

echo "Applying User Service database migrations..."
python -m flask --app app db upgrade

echo "Starting User Service gRPC server..."
python grpc_server.py &
GRPC_PID=$!

echo "Starting User Service REST API..."
python -m flask --app app run --host=0.0.0.0 --port=8080 &
HTTP_PID=$!

cleanup() {
    kill "$GRPC_PID" "$HTTP_PID" 2>/dev/null || true
}

trap 'cleanup; exit 0' TERM INT
trap cleanup EXIT

while kill -0 "$GRPC_PID" 2>/dev/null && \
      kill -0 "$HTTP_PID" 2>/dev/null; do
    sleep 1
done

echo "One of the User Service processes has stopped."
exit 1
