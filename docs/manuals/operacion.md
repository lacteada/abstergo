# Operación, disponibilidad y monitoreo

- Fecha: 2026-12-13.
- Alcance: RNF-001, RNF-010 y RNF-018.
- Principio: el sistema entrega el mecanismo; la meta de 99,5 % y el RPO/RTO se validan en operación.

## 1. Healthcheck

- Ruta pública: `GET /health/`.
- Respuesta 200: `{"estado":"ok","base":"ok"}`.
- Respuesta 503: base o aplicación no disponible.
- No expone datos de negocio ni credenciales.
- Prueba automatizada: `apps/common/test_health.py`.

## 2. Disponibilidad (RNF-001)

- Monitoreo externo cada 60 segundos contra `/health/`.
- Alerta al correo del equipo y al canal de operación tras 3 fallos consecutivos.
- Registro de indisponibilidades: hora de inicio, hora de fin, causa, servicio afectado y acción.
- Meta propuesta: 99,5 % mensual, sujeta a validación con el cliente.
- Estado: **mecanismo implementado; historial mensual pendiente de operación**.

## 3. Respaldo y recuperación (RNF-010)

- Script: `scripts/respaldar.sh`.
- Variables: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
- Respalda la base con `mysqldump` y `media/evidencias` con `tar`.
- Retención local: 7 días; copia externa pendiente de configurar en AWS.
- Frecuencia propuesta: diaria a las 02:00.
- RPO propuesto: 24 horas. RTO propuesto: 4 horas.
- Restauración de prueba: cargar el `.sql.gz` en una base temporal y verificar login + tablero.
- Cron sugerido, ejecutado por el usuario, no por el agente:
  `0 2 * * * cd /ruta/abstergo && DB_NAME=... DB_USER=... DB_PASSWORD=... ./scripts/respaldar.sh /var/backups/abstergo`

## 4. Monitoreo (RNF-018)

- Errores: revisar el log de Gunicorn/Apache y el correo de `ADMINS`.
- Integración: el healthcheck cubre base; los endpoints críticos tienen smoke en `verificar.sh`.
- Capacidad: CPU, memoria y disco del host; alerta al 80 %.
- Tareas automáticas: respaldo diario y cierre de evidencias; alerta si no corre.
- Estado: **healthcheck y smoke implementados; paneles de CloudWatch pendientes**.

## 5. Incidente y continuidad

1. Confirmar el fallo con `/health/` y el log.
2. Si es base: revisar conexión, disco y MariaDB; reiniciar el servicio con el procedimiento institucional.
3. Si es aplicación: revisar Gunicorn, Apache y el último despliegue; rollback al tag anterior.
4. Si es dato: restaurar el último respaldo y registrar el incidente.
5. Comunicar al cliente el estado y el tiempo estimado.

## 6. Declaraciones de alcance

- RNF-001: mecanismo y runbook; la meta de 99,5 % se mide en operación.
- RNF-010: script y procedimiento; la copia externa y el cron se configuran en AWS.
- RNF-018: healthcheck, logs y alertas propuestas; los paneles se configuran en AWS.
- No se afirma un histórico de disponibilidad que no exista.
