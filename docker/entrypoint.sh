#!/usr/bin/env bash
set -e

# Apply database migrations
python manage.py migrate --noinput

# Collect static files into STATIC_ROOT (no prompt)
python manage.py collectstatic --noinput

# Execute the container's main command (from CMD or passed args)
exec "$@"

