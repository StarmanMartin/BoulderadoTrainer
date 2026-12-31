#!/bin/bash
# Entrypoint of the image built by Dockerfile.p2d (Push2Deploy). Redis runs as a separate service.
set -e
cd /app

python manage.py migrate --no-input

# The exercises, stretches and climbing exercises of this version. They overwrite the entries with the same id, so
# changes made in the admin are lost: export them with create_exercise_seed, or set LOAD_EXERCISES=0.
if [ "${LOAD_EXERCISES:-1}" = "1" ]; then
  python manage.py pattern_seed
fi

# Creates the first admin; the password comes from DJANGO_SUPERUSER_PASSWORD. An existing user is not changed.
if [ -n "${DJANGO_SUPERUSER_EMAIL}" ]; then
  python manage.py createsuperuser --no-input --email "${DJANGO_SUPERUSER_EMAIL}" \
    || echo "No admin created (see above); this is fine if the user already exists." >&2
fi

nginx

exec daphne -b 127.0.0.1 -p 8000 BoulderadoTrainer.asgi:application
