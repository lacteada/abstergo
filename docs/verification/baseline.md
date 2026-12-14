# Fase 0 — Baseline de verificación

- Fecha: 2026-12-08
- Repositorio: `/home/lct/code/ina/backend/abstergo`
- Rama: `docs-sgr-reaudit`
- Commit base (main): `3f9761fac22c2eb2b2ef3e5063a4d07b35d041f6`
- Log completo: `docs/verification/logs/baseline_verificar.log`

## Entorno

| Componente | Valor |
|---|---|
| SO | Linux |
| Python | 3.14.10 (`./venv/bin/python`) |
| Django | 6.1.1 |
| Django REST Framework | 3.18.3 |
| pytest | 9.2.0 (instalado; el venv previo tenía 9.1.1) |
| ruff | 0.17.6 (instalado) |
| Base de datos productiva | MariaDB (`django.db.backends.mysql`) vía `mysqlclient` |
| Base de datos de verificación | SQLite temporal (`settings_verif`, creada por `scripts/verificar.sh`) |

## Comandos ejecutados y resultado

| # | Comando | Resultado | Evidencia |
|---|---|---|---|
| 1 | `./venv/bin/pip install -q -r requirements.txt -r requirements-dev.txt` | OK (`PIP_EXIT=0`) | terminal |
| 2 | `bash scripts/verificar.sh` | OK (`EXIT=0`, `VERIFICACIÓN OK`) | `logs/baseline_verificar.log` |
| 3 | `./venv/bin/python -m ruff check .` (incluido en el script) | `All checks passed!` | log, paso `== ruff ==` |
| 4 | `pytest -q` (incluido en el script) | **153 passed**, 6 warnings, 114.94 s | log, paso `== pytest ==` |
| 5 | `manage.py check` | 0 issues | log, paso `== check ==` |
| 6 | `makemigrations --check --dry-run` | `No changes detected` | log |
| 7 | `manage.py migrate` | Todas aplicadas (SQLite) | log |
| 8 | `manage.py cargar_datos` | OK | log |
| 9 | Smoke de rutas web + API | `SMOKE OK` | log, paso `== smoke ==` |

### Pasos internos que ejecuta `scripts/verificar.sh`
1. `manage.py check`
2. `makemigrations --check --dry-run`
3. `migrate --noinput`
4. `cargar_datos`
5. `ruff check .`
6. `pytest -q`
7. Smoke inline: ~35 rutas web (200 esperado), `/api/schema/` (200), login JWT + `/auth/me/`, 401 vs 200 en `/neighbors/`, matriz de roles, ciclo desactivar/reactivar/eliminar, registro público y recuperación de contraseña.
8. Imprime `VERIFICACIÓN OK`.

## Inventario

### Apps Django (`INSTALLED_APPS` propias)
`organizacion, cuentas, catalogos, ciudadanos, atenciones, cumplimiento, casos, comunidad, sgr, tubo, panel, iot, api`

### Migraciones por app
| App | Migraciones |
|---|---|
| atenciones | 3 |
| casos | 4 |
| catalogos | 6 |
| ciudadanos | 4 |
| comunidad | 4 |
| cuentas | 9 |
| cumplimiento | 1 |
| iot | 1 |
| organizacion | 7 |
| panel | 0 |
| sgr | 12 |
| tubo | 8 |

### Rutas web
- 216 declaraciones `path(` en `apps/*/urls.py`.
- Smoke cubre las pantallas críticas: `/`, delegaciones, cargos, territorios, usuarios, roles, metas, tipos/sub-atenciones, vecinos, atenciones, organizaciones, `sgr/*` (tableros y CRUD), `tubo/*`, `tablero/`, `periodo/`, `mi-ficha/`, `casos/*`, `admin/`.

### Comandos de gestión
- `generar_vecinos` (`apps/ciudadanos`)
- `importar_jjvv` (`apps/comunidad`)
- `sembrar_iot` (`apps/iot`)
- `cargar_datos` (`apps/panel`)
- `generar_alertas` (`apps/sgr`)

### Variables de entorno (solo nombres, sin valores)
`ALLOWED_HOSTS, API_PAGE_SIZE, CSRF_TRUSTED_ORIGINS, DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER, DEBUG, DEFAULT_FROM_EMAIL, EMAIL_HOST, EMAIL_HOST_PASSWORD, EMAIL_HOST_USER, EMAIL_PORT, EMAIL_USE_TLS, INVITACION_DIAS, IOT_DEVICE_TOKEN, JWT_ACCESS_MINUTES, JWT_REFRESH_DAYS, LANGUAGE_CODE, MAILER_BACKEND, MFA_ENCRYPTION_KEY, OTP_EXPIRY_MINUTES, OTP_REENVIO_SEGUNDOS, PASSWORD_MIN_LENGTH, QUALITY_REPORT_PATH, SECRET_KEY, TIME_ZONE, USUARIOS_PASSWORD_INICIAL`

## Conteo de pruebas
- Funciones `def test_` estáticas en `apps/*`: **148**.
- Casos recolectados/ejecutados por pytest: **153** (incluye parametrizaciones).
- Divergencia documental: `PLAN.md` declara 131 en un lugar y 153 en otro. **El baseline real es 153 passed.**
- Nombres de test no incluyen IDs RF/HU (ver Fase 1/4).

## Advertencias no bloqueantes observadas
- `drf-spectacular` no puede inferir serializer en tres `APIView` de IoT:
  `BarreraView`, `DispositivoBarreraView`, `DispositivoScanView` (`apps/api/iot_views.py`). El esquema las ignora; no rompe check ni tests.
- 6 warnings de pytest (no fallos).

## No ejecutado (declarado honestamente)
| Actividad | Motivo |
|---|---|
| Verificación contra MariaDB real | No hay MariaDB en el entorno local; el script usa SQLite temporal por diseño. |
| `manage.py check --deploy` | Requiere settings de producción (`PRODUCCION_SEGURA`, `DEBUG=False`, TLS). Se hará en Fase 6. |
| Despliegue AWS (`18.209.251.129`) y smoke en vivo | Fuera de alcance local; no se ejecutó. |
| Pruebas E2E de navegador / accesibilidad automatizada | No existe suite E2E; se propondrá en Fase 6. |
| `scripts/verificar_calidad.py` (pip-audit + reporte firmado) | Opcional en este baseline; no ejecutado. |

## Conclusión
El baseline está **en verde** con los comandos exactos anteriores. La aplicación arranca, migra, carga datos, pasa 153 pruebas automáticas y el smoke de rutas/API. Este documento es la evidencia de partida para la auditoría (Fase 1).

## Revisión 2026-12-13

- `bash scripts/verificar.sh` termina en **`VERIFICACIÓN OK`** con **216 pruebas**, `ruff` limpio, interfaz y trazabilidad en verde.
- Se agregaron pruebas de Metas por cargo, exportación Excel, resumen del tubo, auto-validación, API SGR y flujo de caso social.
- La migración `casos/0005` agrega los hitos del caso social (visita, informe, beneficio y cierre).
- El baseline histórico de 153 pruebas se conserva arriba como evidencia de la corrida anterior.
