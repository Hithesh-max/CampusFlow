#!/usr/bin/env bash
set -euo pipefail
pip install -r requirements-render.txt
export DJANGO_SETTINGS_MODULE=config.render_settings
python server/manage.py collectstatic --noinput
python server/manage.py migrate --noinput
