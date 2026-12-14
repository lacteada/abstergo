# Abstergo — SGR

Documentación del Sistema de Gestión de Resultados (SGR) para las Delegaciones Municipales de La Serena. Implementación Django en `/home/lct/code/ina/backend/abstergo`.

## Ruta corta para terminar
- `README.md` raíz y este índice.
- `requirements/00-fuente-requisitos.md` y `traceability/rtm.md`.
- `architecture/arquitectura.md`, `modelo-datos.md` y `diagrama-clases.md`.
- `manuals/manuales.md`, `operacion.md` y `tls.md`.
- `verification/baseline.md` y `entrega/plan-pruebas.md`.
- `entrega/informe-final.md`, `entrega/guion-demo.md` y `entrega/guion-capturas.md`.
- El resto es referencia, historia o material del cliente.

## Índice

**Fuente y requisitos**
- [Fuente de requisitos](requirements/00-fuente-requisitos.md)
- [Artefactos de requisitos y casos de uso](requirements/artefactos.md)
- [Descriptor de cargos y permisos](requirements/descriptor-cargos.md)
- [Material del cliente: planilla SGR](source/material/informe_matriz_SGR.md)
- [RTM · matriz de trazabilidad](traceability/rtm.md)
- [Confirmación de requisitos](verification/confirmacion-requisitos.md)
- [Decisiones abiertas](decisions/00-borrador-decisiones.md)
- [Decisión de alcance: multirrol y parámetros](decisions/01-alcance-multirrol-y-parametros.md)

**Arquitectura y operación**
- [Arquitectura](architecture/arquitectura.md)
- [Diagrama de clases](architecture/diagrama-clases.md)
- [Modelo de datos](architecture/modelo-datos.md)
- [Reglas y cálculo](architecture/reglas-calculo.md)
- [Documento técnico detallado](architecture/documento-tecnico.md)
- [Manuales](manuals/manuales.md)
- [TLS y certificado](manuals/tls.md)
- [Despliegue AWS](manuals/despliegue-aws.md)
- [Operación, disponibilidad y monitoreo](manuals/operacion.md)
- [Baseline de verificación](verification/baseline.md)
- [Pruebas históricas](verification/pruebas-historicas.md)
- [Seguridad y calidad](verification/seguridad-calidad.md)
- [Compatibilidad web](verification/compatibilidad.md)
- [Cierre de requisitos abiertos](verification/cierre-requisitos-2026-12-13.md)

**Diseño, entrega y defensa**
- [UX · Mapa de roles y navegación](ux/00-mapa-roles-y-navegacion.md)
- [UX · Árbol de casos de uso por niveles](ux/01-arbol-casos-uso.md)
- [UX · Contrato de pantallas](ux/02-contrato-pantallas.md)
- [UX · Criterios de aceptación y demo](ux/03-criterios-aceptacion-y-demo.md)
- [UX · Coherencia y brechas](ux/04-coherencia-y-brechas.md)
- [UX · Shells por rol y cargo](ux/05-shells-por-rol.md)
- [Checklist de requisitos faltantes](entrega/00-checklist-requisitos-faltantes.md)
- [Auditoría de calidad del sistema](entrega/01-auditoria-calidad.md)
- [Plan de pruebas y OWASP](entrega/plan-pruebas.md)
- [Informe final consolidado](entrega/informe-final.md)
- [Guion de demo de 10 minutos](entrega/guion-demo.md)
- [Guion de capturas manuales](entrega/guion-capturas.md)
- [Workflow de uso de IA](entrega/02-workflow-ia.md)
- [Verificación manual de la demo](entrega/verificacion-manual-demo.md)
- [Planner, brecha de commits y defensa EVA3](planning/eva3-planner-y-defensa.md)
- [Evidencia de uso de IA](planning/prompts.md)
- [Glosario](GLOSARIO.md)

**Fuente del cliente**
- [Informe de la matriz SGR](source/material/informe_matriz_SGR.md)
- [Resumen de la planilla SGR](source/material/Matriz_SGR_Resumen.md)
- [Planilla real del trimestre](source/material/Copia%20INACAP%203ER%20COMPA%C3%91IAS%20MATRIZ%20SGR%20TRIMESTRE%202026%20REV.xlsx)
- [Especificación funcional extendida](source/material/SGR_Especificacion_Funcional.md)
- [Nuevo requerimiento de matriz](source/material/Nuevo_Requerimiento_Matriz_SGR.md)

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

Resultado del baseline: `docs/verification/baseline.md` (153 pruebas históricas; **216 pruebas y `VERIFICACIÓN OK` al 2026-12-13**).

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

El cargo `delegado` no existe: `delegado` es un rol. La migración `sgr/0013` eliminó el cargo y limpió sus referencias. Los cargos operativos son seis: gestor social, apoyo administrativo, organizaciones comunitarias, coordinador de servicios, planificación y compras.

**Privacidad:** la semilla `datos_nuevos/usuarios.json` usa identidades sintéticas `@demo.cl` desde el 2026-12-13 (18 usuarios por rol y cargo). No contiene correos institucionales ni datos reales. La documentación no reproduce nombres, correos ni RUT de personas.

## Alcance implementado

- Administración de delegaciones, usuarios, roles, cargos, catálogos y territorios.
- Registro de atenciones, casos sociales y vecinos.
- Matriz SGR: períodos, áreas, indicadores, metas, registros, evidencias, validaciones, ausencias, reclamos y felicitaciones.
- Tubo de trabajo: compromisos, estados, plazos, cartas y agenda.
- Tableros por rol, semáforo, alertas y exportación.
- API v1 con JWT, MFA TOTP y esquema OpenAPI.
- Módulo IoT de control de acceso (extra, no obligatorio).

## Limitaciones conocidas

- Para el conjunto de requisitos de los PDF: **100 verificados, 0 parciales y 10 declarados** al 2026-12-14 (detalle en `docs/verification/cierre-requisitos-2026-12-14.md`).
- Disponibilidad, respaldo y monitoreo tienen healthcheck, script y runbook; falta ejecutarlos en AWS y registrar historial.
- Compatibilidad Chrome/Edge y móvil tiene matriz declarada; falta la captura manual.
- Parámetros de reglas extra siguen en código (ver RNF-015).
- MariaDB no se usa en la verificación local; se prueba con SQLite temporal.

## Estado de la documentación

- Fase 0 (baseline): hecho; **216 pruebas y `VERIFICACIÓN OK` al 2026-12-13**; el baseline histórico de 153 queda en `docs/verification/baseline.md`.
- Fase 1 (RTM): hecho; `docs/traceability/rtm.md` y `rtm.csv`.
- Fase 2 (documentación): hecho; este árbol y la migración de `documentacion/` a `docs/`.
- Fase 3 (extras/desviaciones): en curso; 12 extras documentados en `docs/decisions/`.
- Fase 4 (entrega): en curso; checklist, auditoría, demo y evidencias en `docs/entrega/`.
- Fase 5 (diseño UX/UI): hecho; `docs/ux/00` a `04`.
- Fase 6 (operación): pendiente; respaldo, monitoreo y TLS válido.

## Cambios 2026-12-13

- Nueva pantalla `sgr/metas-por-cargo/`: pestañas por cargo y por funcionario, ponderación, semáforo, resumen de la delegación, resumen del tubo y exportación Excel.
- Shells por rol y cargo con las hojas y columnas del Excel del cliente: `AP ADM.`, `G. SOCIAL`, `T. OO.CC.`, `COOR. DISERCO`, `PLAN y CON`, `G. COMPRAS`, `RESUMEN`, `SEMAFORO`, `TUBO` y `CARTAS` (ver `docs/ux/05-shells-por-rol.md`).
- Permisos: la validación de evidencias queda en verificador y admin; el coordinador supervisa la cola en lectura. El verificador lee el contexto de la actividad.
- Caso social: campos de visita, informe, beneficio y cierre; la atención se registra desde el caso con un máximo de tres gestiones.
- API: `GET /api/v1/sgr/summary/` entrega el tablero calculado para la app, sin recálculo en el cliente.
- El tablero de compromisos filtra “Mis compromisos” por responsable para el funcionario; el equipo se ve con `?mios=0`.
- La semilla crea casos con hitos de visita, informe y beneficio, y compromisos en `por_verificar` con evidencia.
- **Semilla sintética:** 18 usuarios `@demo.cl` por rol y cargo; la semilla carga 74 objetos y no usa identidades institucionales.
- **Android:** dashboard del tubo del funcionario con conteos por estado y próximos compromisos; `assembleDebug` compila. La verificación y los tableros quedan en web por alcance.
- **Cierre de requisitos:** 100/110 verificados y 10 declarados, sin parciales; evidencia en `docs/verification/cierre-requisitos-2026-12-14.md`.
- **Parciales sociales:** evidencia adjunta a la actividad, historial de llamadas del caso y resumen del tubo por colaborador/estado.
- **TLS:** `docs/manuals/tls.md` y `scripts/verificar_tls.sh`; configuración lista, certificado público pendiente.
- **Refactor:** `sgr/forms/` y `sgr/views_metas.py`; sin gate de tope de líneas.
- **Evidencia visual:** guion y carpeta en `docs/entrega/guion-capturas.md` y `docs/entrega/capturas/`; se completa manualmente al final.
- Documentación migrada de `documentacion/` a `docs/`; los históricos quedaron en `docs/*/historicos/`.
- Refactor modular: `lenguaje.py`, paquetes `permisos/`, `shells/` e `informes/`; la serialización SGR salió de `api/views.py`. El detalle histórico quedó en `docs/historicos/modularidad.md`.
- Entregables nuevos: plan de pruebas y OWASP, diagrama de clases, borrador del informe final y guion de capturas manuales.
- **Cierre de requisitos abiertos:** ponderadores, avance, actividad reciente, comentarios y rendimiento quedaron cerrados con prueba; disponibilidad, respaldo, compatibilidad y monitoreo quedaron declarados operativos; RF-002 se declaró fuera de alcance.
- Se agregaron `GET /health/`, `scripts/respaldar.sh`, el runbook de operación y la matriz de compatibilidad.
- La evidencia visual se produce **manualmente al final**; el guion y la carpeta `docs/entrega/capturas/` ya están preparados.
- Gate: 216 pruebas, `ruff` limpio, `MODULARIDAD OK`, interfaz y trazabilidad en verde.

**Roles:** el sistema tiene seis roles técnicos. El diseño de experiencia cubre cinco roles operativos (`admin`, `coordinador`, `delegado`, `funcionario`, `verificador`); `consulta` se conserva como rol de solo lectura fuera de la demo.
