# TLS para la entrega

- Estado actual: el servidor responde por `https://18.209.251.129` con un certificado autofirmado. El navegador y la app release no lo aceptan como confiable.
- Objetivo: un certificado emitido por una CA pública, un dominio estable y `PRODUCCION_SEGURA=1`.
- Este documento no ejecuta `sudo`; los comandos se entregan para que los corra el responsable de AWS.

## Opción A · Certbot sobre Apache

1. Crear un dominio o subdominio que apunte a la IP elástica, por ejemplo `sgr.ejemplo.cl`.
2. Instalar Certbot:
   - `sudo apt update`
   - `sudo apt install certbot python3-certbot-apache`
3. Emitir el certificado:
   - `sudo certbot --apache -d sgr.ejemplo.cl`
4. Renovación:
   - `sudo systemctl status certbot.timer`
   - `sudo certbot renew --dry-run`
5. Apache debe reenviar `X-Forwarded-Proto: https` a Gunicorn.
6. Configurar `.env`:
   - `ALLOWED_HOSTS=sgr.ejemplo.cl`
   - `CSRF_TRUSTED_ORIGINS=https://sgr.ejemplo.cl`
   - `PRODUCCION_SEGURA=1`
   - `BASE_URL=https://sgr.ejemplo.cl` para la app Android.
7. Verificar:
   - `scripts/verificar_tls.sh sgr.ejemplo.cl`
   - `openssl s_client -connect sgr.ejemplo.cl:443 -servername sgr.ejemplo.cl`
   - `python manage.py check --deploy` con el `.env` de producción.

## Opción B · AWS Certificate Manager + ALB

1. Solicitar certificado en ACM para `sgr.ejemplo.cl` y validar por DNS.
2. Crear un ALB con listener 443 usando el certificado de ACM.
3. Enviar `X-Forwarded-Proto: https` al target group de Apache/Gunicorn.
4. Mantener el puerto 80 solo para redirección a 443.
5. Configurar `.env` con el dominio y `PRODUCCION_SEGURA=1`.
6. Verificar con `scripts/verificar_tls.sh` y `check --deploy`.

## App Android release

- Cambiar `BASE_URL` a `https://sgr.ejemplo.cl/`.
- No incluir confianza en certificados de desarrollo en release.
- Recompilar: `./gradlew :app:assembleRelease`.
- Probar login, dashboard del tubo, cierre con evidencia y descarga de evidencia.

## Criterio de cierre

- `scripts/verificar_tls.sh` termina en 0.
- `check --deploy` sin advertencias críticas.
- La app release conecta sin instalar certificados manuales.
- La captura del candado del navegador queda en `docs/entrega/capturas/` (manual).
