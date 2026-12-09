# Abstergo — SGR

Documentación del Sistema de Gestión de Resultados (SGR) para las Delegaciones Municipales de La Serena. Implementación Django en `/home/lct/code/ina/backend/abstergo`.

## Índice

- [Arquitectura](architecture/arquitectura.md)
- [Modelo de datos](architecture/modelo-datos.md)
- [Reglas y cálculo](architecture/reglas-calculo.md)
- [Artefactos de requisitos y casos de uso](requirements/artefactos.md)
- [Confirmación de requisitos](verification/confirmacion-requisitos.md)
- [Manuales](manuals/manuales.md)
- [Glosario](GLOSARIO.md)

## Qué es

Aplicación web responsiva que centraliza el registro, seguimiento, validación y medición de la gestión de funcionarios y delegaciones. Persiste en base de datos, aplica reglas de negocio y expone una API para cliente móvil.

Fuente de requisitos: solo los cuatro PDF de `docs/source/` (ver `docs/requirements/00-fuente-requisitos.md`).

## Inicio rápido

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver
```

Verificación completa (SQLite temporal, sin MariaDB):

```bash
bash scripts/verificar.sh
```

Resultado del baseline: `docs/verification/baseline.md` (153 pruebas, `VERIFICACIÓN OK`).

## Roles del sistema

| Rol | Uso |
|---|---|
| `admin` | Configura usuarios, cargos, catálogos, períodos y parámetros. |
| `coordinador` | Supervisa todas las delegaciones, revisa indicadores y cierra períodos. |
| `delegado` | Gestiona su delegación, compromisos y ausencias. |
| `funcionario` | Registra actividades, evidencias y consulta su avance. |
| `verificador` | Aprueba, rechaza o solicita corrección de evidencias. |
| `consulta` | Solo lectura de tableros e informes de su ámbito. |

La contraseña inicial de las cuentas sembradas se toma de `USUARIOS_PASSWORD_INICIAL`.

**Privacidad:** la semilla `datos_nuevos/usuarios.json` contiene identidades institucionales. Antes de publicar el repositorio o desplegar, reemplazarlas por datos sintéticos (RNF-009). La documentación no reproduce nombres, correos ni RUT.

## Alcance implementado

- Administración de delegaciones, usuarios, roles, cargos, catálogos y territorios.
- Registro de atenciones, casos sociales y vecinos.
- Matriz SGR: períodos, áreas, indicadores, metas, registros, evidencias, validaciones, ausencias, reclamos y felicitaciones.
- Tubo de trabajo: compromisos, estados, plazos, cartas y agenda.
- Tableros por rol, semáforo, alertas y exportación.
- API v1 con JWT, MFA TOTP y esquema OpenAPI.
- Módulo IoT de control de acceso (extra, no obligatorio).

## Limitaciones conocidas

- Para el conjunto de requisitos de los PDF: **71 verificados, 27 parciales, 4 sin prueba, 4 ausentes y 4 divergentes** (detalle en la confirmación).
- Disponibilidad, respaldo y monitoreo no están implementados en el repositorio.
- Compatibilidad Chrome/Edge y móvil no verificada con matriz formal.
- Parámetros de reglas extra siguen en código (ver RNF-015).
- MariaDB no se usa en la verificación local; se prueba con SQLite temporal.

## Estado de la documentación

- Fase 0 (baseline): hecho.
- Fase 1 (RTM): hecho, `docs/traceability/rtm.md` y `rtm.csv`.
- Fase 2 (documentación): este árbol.
- Fase 3 (extras/desviaciones): pendiente.
- Fase 5 (diseño UX/UI): siguiente, tras aprobar la confirmación.
