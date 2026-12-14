#!/usr/bin/env bash
# Respaldo de base y evidencias para RNF-010.
# Uso: DB_NAME=... DB_USER=... DB_PASSWORD=... ./scripts/respaldar.sh [destino]
# No usa sudo y no imprime la contraseña.
set -euo pipefail

DESTINO="${1:-/var/backups/abstergo}"
SELLO="$(date +%Y%m%d-%H%M)"
: "${DB_NAME:?Falta DB_NAME}"
: "${DB_USER:?Falta DB_USER}"
: "${DB_PASSWORD:?Falta DB_PASSWORD}"
DB_HOST="${DB_HOST:-127.0.0.1}"
DB_PORT="${DB_PORT:-3306}"

mkdir -p "$DESTINO"
MYSQL_PWD="$DB_PASSWORD" mysqldump \
    --single-transaction --routines --triggers \
    -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" "$DB_NAME" \
    | gzip > "$DESTINO/db-$SELLO.sql.gz"

if [ -d media/evidencias ]; then
    tar -czf "$DESTINO/media-$SELLO.tar.gz" media/evidencias
fi

find "$DESTINO" -type f -mtime +7 -delete
echo "Respaldo listo en $DESTINO (db-$SELLO.sql.gz)"
