#!/bin/sh
set -e

echo "Applying Expense Service database migrations..."
python -m flask --app app db upgrade

echo "Starting Expense Service REST and JSON-RPC API..."
exec python -m flask --app app run --host=0.0.0.0 --port=8080
