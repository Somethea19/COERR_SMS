#!/bin/bash
# Installs packages, updates the database tables, builds the website, and restarts Django.
# setup.sh and update.sh run this. You do not need to run it yourself.
set -euo pipefail
cd /srv/coerr/backend
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install --quiet --disable-pip-version-check -r requirements.txt
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput --clear -v0

cd /srv/coerr/frontend
npm ci --no-audit --no-fund --loglevel=error
# Built beside the live website, then swapped, so a failed build changes nothing.
npm run build -- --outDir dist.new --emptyOutDir
rm -rf dist.old
if [ -d dist ]; then mv dist dist.old; fi
mv dist.new dist
rm -rf dist.old

cp /srv/coerr/deploy/coerr.service /srv/coerr/deploy/coerr-backup.service \
   /srv/coerr/deploy/coerr-backup.timer /etc/systemd/system/
systemctl daemon-reload
systemctl restart coerr
