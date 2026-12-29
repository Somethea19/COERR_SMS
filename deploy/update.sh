#!/bin/bash
# Puts the newest version from GitHub on the server. It makes a backup first.
#     sudo bash /srv/coerr/deploy/update.sh
set -euo pipefail
if [ "$(id -u)" != 0 ]; then echo "Run this with sudo."; exit 1; fi
bash /srv/coerr/deploy/backup.sh
cd /srv/coerr
git pull --ff-only
bash deploy/build.sh
echo "Updated."
