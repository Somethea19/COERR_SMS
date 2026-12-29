#!/bin/bash
# Saves the database to /var/backups/coerr and keeps the last 30 days.
set -euo pipefail
umask 077
folder=/var/backups/coerr
mkdir -p "$folder"
file="$folder/coerr-$(date +%Y-%m-%d-%H%M%S).sql.gz"

# Written under another name first, so a broken backup never looks like a good one.
mysqldump --single-transaction --set-gtid-purged=OFF coerr | gzip > "$file.part"
mv "$file.part" "$file"
find "$folder" -name 'coerr-*.sql.gz*' -mtime +30 -delete
echo "Backup saved: $file"
