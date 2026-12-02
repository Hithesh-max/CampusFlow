# Render setup for Campusflow

These added files configure the original Campusflow project for Render. They do not replace the local settings.py or alter your database. If you have since changed the project, review compatibility before applying.

## Add to your repository

Extract the ZIP contents directly into the campusflow folder containing requirements.txt and run.py. Keep the server/config subfolder structure. Commit and push the added files to your connected Git repository.

The compiled frontend in server/static must be committed; it is already included in the original project. If you later edit React/CSS source, run npm ci and npm run build in frontend, then commit the updated server/static files too.

## Render settings

Create a Python Web Service, not a Static Site.

- Python version: pinned to 3.12.16 by the included .python-version file. Remove a conflicting PYTHON_VERSION override if present.
- Root Directory: leave blank if requirements.txt and run.py are at your Git repository root. If your repository wraps them inside campusflow/, use campusflow instead.
- Build Command: bash build-render.sh
- Start Command: gunicorn --chdir server config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120 --access-logfile -
- Environment: DJANGO_SETTINGS_MODULE=config.render_settings
- Environment: DEBUG=0 (render_settings also enforces this)
- Environment: SECRET_KEY=<a long randomly generated secret>
- Environment: DATABASE_URL=<Render PostgreSQL internal database URL>
- Health Check Path: /

Create the PostgreSQL database in the same Render region as the web service. Check the currently selected plan's retention and expiry terms. Do not select a database intended for temporary use for permanent school records.

Use Render's Generate option for SECRET_KEY, or generate it locally with Python secrets. Never commit the secret or DATABASE_URL. RENDER_EXTERNAL_HOSTNAME is supplied by Render; the settings automatically allow that host and its HTTPS CSRF origin. If you add a custom domain, add it to ALLOWED_HOSTS (comma-separated hostnames, without https://).

Build applies migrations to PostgreSQL. For later production rollout, move migrations into a dedicated release/pre-deploy step when available and review backward compatibility. The current command follows Render's simple Django setup for this single service.

## First login and data

A new hosted database starts empty. Use Register your school to create the initial school and its admin. Local SQLite data is not automatically uploaded or migrated. Development review credentials from local seed data will not exist on the hosted database unless you explicitly seed it; the build intentionally does not publish those known-password accounts.

Account provisioning UI remains a next-phase feature. The existing create_account management command creates additional roles if your Render plan offers a shell or you use a separately authorized management process. Do not put passwords into the start command.

## Uploaded files

PostgreSQL persists database records, not files. Render's normal filesystem is ephemeral. To retain uploaded assignments/materials with the current filesystem backend, attach a persistent disk on a plan that supports one, mount it at /var/data, and set MEDIA_ROOT=/var/data/private_uploads. Otherwise local uploads can disappear on restart or redeploy. Object storage is the longer-term alternative.

## Scope and verification

This patch configures process startup, static serving, PostgreSQL settings, HTTPS-aware cookies and CSRF. It does not complete the production security, privacy, concurrency or feature gaps listed in docs/IMPLEMENTATION_STATUS.md. Use fictional review data for this deployment until those gates are completed.

Verification performed locally: settings import, Django system checks, static collection and Gunicorn serving the index plus bundled CSS/JavaScript with DEBUG=False. A live Render PostgreSQL deployment was not performed here.

Official reference: https://render.com/docs/deploy-django
Filesystem persistence: https://render.com/docs/disks
