# Arquitectura

## Capas (guía §14.1)

| Capa | Responsabilidad | Implementación |
|---|---|---|
| Interfaz | Pantallas web responsivas | Plantillas Django en `templates/`, estáticos en `static/` |
| API y aplicación | Controladores, formularios, serializers, permisos | `apps/*/views.py`, `apps/*/forms.py`, `apps/api/` |
| Dominio | Reglas y cálculos puros | `apps/sgr/calculos.py`, `apps/sgr/validaciones.py`, `apps/sgr/servicios.py` |
| Datos y archivos | Persistencia y evidencias | MariaDB en producción, SQLite en verificación, `media/evidencias/` |

## Stack

- Python 3.14, Django 6.1.
- MariaDB (`mysqlclient`) en producción; SQLite temporal para pruebas.
- Django REST Framework + SimpleJWT + drf-spectacular para la API.
- Gunicorn detrás de Apache en producción.
- openpyxl para exportación.
- pyotp, cryptography y qrcode para MFA TOTP.

## Apps

| App | Responsabilidad |
|---|---|
| `organizacion` | Delegaciones, cargos y territorios. |
| `cuentas` | Usuario propio, roles, invitaciones, recuperación y MFA. |
| `catalogos` | Metas, tipos y subatenciones. |
| `ciudadanos` | Vecinos. |
| `atenciones` | Atención entregada y su historial. |
| `casos` | Casos sociales y llamadas preventivas. |
| `comunidad` | Organizaciones comunitarias (OROC). |
| `sgr` | Períodos, áreas, indicadores, metas, registros, evidencias, validaciones, ausencias y tableros. |
| `tubo` | Compromisos, kanban, cartas y agenda. |
| `panel` | Inicio por rol, tableros, consola de período y calidad. |
| `cumplimiento` | Tablas Ley 21.719 (ARCOP, incidentes, auditoría). |
| `iot` | Control de acceso RFID (extra). |
| `api` | Contrato REST v1. |

## Flujo de una actividad

1. El funcionario registra en `RegistroGestion` (fecha, ítem, contacto, etapa).
2. El sistema asigna un código visible e inmutable (`ConReferencia`).
3. Se adjunta evidencia (archivo o vínculo) a la actividad o al cierre del compromiso.
4. El verificador decide en `Validacion` (aprobada, rechazada o corrección).
5. Solo la validación aprobada suma al avance; el tablero recalcula.

## Despliegue

- Servidor AWS EC2 (detalle en `docs/manuals/despliegue-aws.md`).
- `systemd` ejecuta Gunicorn en `127.0.0.1:8000`.
- Apache actúa como proxy inverso y sirve estáticos desde `/var/www/abstergo-static/`.
- Variables en `.env`; nunca en el repositorio. `PRODUCCION_SEGURA=1` activa HSTS, cookies seguras y límite de intentos.
- `check --deploy` debe ejecutarse con la configuración del destino.

## Seguridad (guía §14.2)

- Identidad: contraseñas con hash de Django, sesiones protegidas, cierre de sesión, MFA TOTP opcional.
- Autorización: servidor-side por rol, cargo y delegación (`apps/common/permisos.py`, `AcotadoMixin`). Ocultar botones no reemplaza el control.
- Entradas: validadores de campo, `clean()` de modelo, serializers y ORM parametrizado.
- Archivos: extensiones permitidas, 25 MB máximo, nombres seguros; falta antivirus y retención.
- Errores: páginas 403/404/500 y respuestas de API sin trazas internas.
- Auditoría: `RegistroAuditoria` append-only e historial de estados del tubo.
- Secretos: `.env`, excluido de git.
- Datos de prueba: deben ser sintéticos.

## Pruebas (guía §14.3)

| Tipo | Cobertura |
|---|---|
| Unitarias | Fórmulas en `apps/sgr/tests.py`, umbrales, transiciones y validadores. |
| Integración | Persistencia, login, permisos, evidencias y recálculo. |
| Aceptación | Escenarios Dado/Cuando/Entonces en `tests.py` por app. |
| Seguridad | Matriz de roles, acceso horizontal/vertical, MFA, upload y errores. |
| Usabilidad | Pendiente de matriz formal; el rediseño UX/UI la cubre en Fase 5. |

Comando: `bash scripts/verificar.sh`. Resultado actual: **216 pruebas, 0 fallos** (revisión 2026-12-13).
