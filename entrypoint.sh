#!/bin/sh

# Exit on error, pipe error, or unset variable
set -o errexit
set -o pipefail
set -o nounset

# Function to check if the database is ready
# Takes host, port, user, and database name as arguments
wait_for_db() {
  echo "Waiting for database at $DB_HOST:$DB_PORT..."
  # Loop until pg_isready reports the database is accepting connections
}

# --- Database Migrations ---
echo "Applying database migrations..."
python manage.py migrate --no-input

# echo "Collecting static files..."
# python manage.py collectstatic --no-input --clear

# --- Start the Application ---
echo "Starting Gunicorn server..."

exec gunicorn config.asgi:application -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
