#!/usr/bin/env sh
set -eu
python -m pip install -r requirements-deploy.txt
python manage.py collectstatic --noinput
