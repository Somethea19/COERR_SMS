#!/bin/bash
# Prepares a new Ubuntu 26.04 server. Run it once:
#     sudo bash /srv/coerr/deploy/setup.sh school.example.com
# Running it again is safe: it keeps the database, the passwords and .env.
set -euo pipefail

domain=${1:-}
if [ -z "$domain" ]; then echo "Add the web address, for example: setup.sh school.example.com"; exit 1; fi
if [ "$(id -u)" != 0 ]; then echo "Run this with sudo."; exit 1; fi
if [ ! -f /srv/coerr/backend/manage.py ]; then echo "The project must be in /srv/coerr."; exit 1; fi

echo "== 1/6 Installing programs"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -yq mysql-server python3-venv python3-dev build-essential pkg-config \
    default-libmysqlclient-dev nodejs npm git curl gnupg ufw openssl
if [ ! -f /etc/apt/sources.list.d/caddy-stable.list ]; then
    # The official Caddy packages. The ones in Ubuntu are old.
    curl -fsSL https://dl.cloudsmith.io/public/caddy/stable/gpg.key \
        | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
    curl -fsSL https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt \
        -o /etc/apt/sources.list.d/caddy-stable.list
    chmod o+r /usr/share/keyrings/caddy-stable-archive-keyring.gpg /etc/apt/sources.list.d/caddy-stable.list
    apt-get update -q
fi
apt-get install -yq caddy

echo "== 2/6 Database and settings"
id coerr >/dev/null 2>&1 || useradd --system --home-dir /srv/coerr --shell /usr/sbin/nologin coerr
systemctl enable --now mysql
env_file=/srv/coerr/backend/.env
if [ ! -f "$env_file" ]; then
    umask 077
    cat > "$env_file" <<SETTINGS
# Settings of the school server. Never share this file.
SECRET_KEY=$(openssl rand -hex 40)
DEBUG=0
ALLOWED_HOSTS=$domain
CSRF_TRUSTED_ORIGINS=https://$domain

DB_NAME=coerr
DB_USER=coerr_app
DB_PASSWORD=$(openssl rand -hex 24)
DB_HOST=127.0.0.1
DB_PORT=3306

TIME_ZONE=Asia/Phnom_Penh
CURRENCY=USD
SETTINGS
    umask 022
fi
chown root:coerr "$env_file"
chmod 640 "$env_file"
password=$(sed -n 's/^DB_PASSWORD=//p' "$env_file")
mysql <<SQL
CREATE DATABASE IF NOT EXISTS coerr CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'coerr_app'@'127.0.0.1' IDENTIFIED BY '$password';
CREATE USER IF NOT EXISTS 'coerr_app'@'localhost' IDENTIFIED BY '$password';
ALTER USER 'coerr_app'@'127.0.0.1' IDENTIFIED BY '$password';
ALTER USER 'coerr_app'@'localhost' IDENTIFIED BY '$password';
GRANT ALL PRIVILEGES ON coerr.* TO 'coerr_app'@'127.0.0.1';
GRANT ALL PRIVILEGES ON coerr.* TO 'coerr_app'@'localhost';
SQL

echo "== 3/6 Building the system"
timedatectl set-timezone Asia/Phnom_Penh || true
bash /srv/coerr/deploy/build.sh
systemctl enable coerr

echo "== 4/6 Website address"
sed "s/^DOMAIN {/$domain {/" /srv/coerr/deploy/Caddyfile > /etc/caddy/Caddyfile
systemctl enable caddy
systemctl restart caddy

echo "== 5/6 Nightly backup"
systemctl enable --now coerr-backup.timer
bash /srv/coerr/deploy/backup.sh

echo "== 6/6 Firewall: only SSH and the website are open"
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo
echo "Finished. Next, make the boss account:"
echo "    cd /srv/coerr/backend && sudo .venv/bin/python manage.py createsuperuser"
echo "Then open https://$domain"
