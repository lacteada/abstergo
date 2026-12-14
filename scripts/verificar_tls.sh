#!/usr/bin/env bash
# Verifica que el certificado presentado por un host no sea autofirmado.
# Uso: scripts/verificar_tls.sh sgr.ejemplo.cl[:443]
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "uso: $0 dominio[:puerto]" >&2
  exit 2
fi

ORIGEN="$1"
HOST="${ORIGEN%%:*}"
PUERTO="${ORIGEN##*:}"
if [[ "$PUERTO" == "$ORIGEN" ]]; then
  PUERTO=443
fi

SALIDA="$(openssl s_client -connect "$HOST:$PUERTO" -servername "$HOST" \
  </dev/null 2>/dev/null | openssl x509 -noout -issuer -subject -dates)"

printf '%s\n' "$SALIDA"

if ! printf '%s' "$SALIDA" | grep -q 'issuer='; then
  echo "ERROR: no se pudo leer el certificado de $HOST:$PUERTO" >&2
  exit 1
fi

if printf '%s' "$SALIDA" | grep -qiE "issuer=.*(self.signed|CN *= *${HOST})"; then
  echo "ERROR: el certificado es autofirmado; no sirve para la entrega." >&2
  exit 1
fi

echo "TLS OK: el certificado de $HOST:$PUERTO tiene un emisor distinto del host."
