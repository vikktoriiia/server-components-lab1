#!/bin/sh
set -e

echo "Applying database migrations..."
python -m flask --app app db upgrade

echo "Starting Flask application..."
exec python -m flask --app app run --host=0.0.0.0 --port=8080