# Registro de pruebas — Segunda evaluación

Sistema Municipal de Gestión de Atención Ciudadana (Abstergo).
Acompaña a los requisitos del PDF de la segunda evaluación.

- Fecha de la corrida: 2026-10-19 · actualizado 2026-12-06 (153 pruebas)
- Responsable: equipo de desarrollo (Abstergo)
- Entorno funcional: SQLite temporal vía `scripts/verificar.sh` (Air/Dev).
- Entorno de carga: AWS (EC2 + Apache + gunicorn + MariaDB).

## 1. Pruebas automáticas (funcionales y unitarias)

Se ejecutan con `bash scripts/verificar.sh`, que corre `check`, migraciones,
`cargar_datos`, `ruff` y `pytest`. Cada caso es un test en el repositorio.

| # | Requisito | Módulo | Precondiciones | Resultado esperado | Estado | Evidencia |
|---|---|---|---|---|---|---|
| 1 | Login y recuperación | cuentas | Usuario activo con correo | Flujo completo cambia la contraseña; el código sirve una vez | Aprobado | `apps/cuentas/tests.py` |
| 2 | Recuperación — reenvío | cuentas | Código recién pedido | El reenvío respeta la espera; emite al vencer | Aprobado | `apps/cuentas/tests.py` |
| 3 | Permisos por rol | common | Roles del sistema | La matriz concede y niega como corresponde | Aprobado | `apps/common/tests.py` |
| 4 | Listados — alcance | ciudadanos | Usuario acotado a una delegación | Solo ve los registros de su delegación | Aprobado | `apps/common/test_web.py` |
| 5 | Listados — alcance global | ciudadanos | Rol admin/coordinador | Ve todas las delegaciones | Aprobado | `apps/common/test_web.py` |
| 6 | Listados — búsqueda | ciudadanos | Registros cargados | Coincidencia parcial, sin distinguir mayúsculas | Aprobado | `apps/common/test_web.py` |
| 7 | Listados — exportar Excel | ciudadanos | Registros y filtro `q` | El `.xlsx` respeta el filtro y no exporta campos internos | Aprobado | `apps/common/test_web.py` |
| 8 | CRUD — consultar | ciudadanos | Registro existente | La ficha muestra los datos del registro | Aprobado | `apps/common/test_web.py` |
| 9 | CRUD — crear con código/estado | catalogos | Rol con escritura | Guarda código y estado; el código es obligatorio | Aprobado | `apps/catalogos/tests.py` |
| 10 | CRUD — delegación autorizada | catalogos | Rol acotado a una delegación | Rechaza una delegación no autorizada en el servidor | Aprobado | `apps/catalogos/tests.py` |
| 11 | Ingreso de atención | atenciones | Vecino y catálogos | Registra la atención y muestra el identificador | Aprobado | `apps/atenciones/tests.py` |
| 12 | Tipo → Sub Atención | atenciones | Tipo y subatención de otro tipo | Rechaza la subatención que no pertenece al tipo | Aprobado | `apps/atenciones/tests.py` |
| 13 | Contexto de delegación | panel | Usuario con varias delegaciones | El cambio actualiza el alcance de los listados | Aprobado | `apps/panel/tests.py` |
| 14 | Contexto — rechazo | panel | Delegación no autorizada | El servidor no cambia el contexto | Aprobado | `apps/panel/tests.py` |
| 15 | Alta de usuario — sin contraseña | cuentas | Formulario de usuario | No pide contraseña; la cuenta nace pendiente e inactiva | Aprobado | `apps/cuentas/tests.py` |
| 16 | Alta de usuario — invitación | cuentas | Crear un usuario con correo | Se envía el correo con el enlace de activación | Aprobado | `apps/cuentas/tests.py` |
| 17 | Activar cuenta | cuentas | Enlace de activación válido | Fija la contraseña y deja la cuenta activa | Aprobado | `apps/cuentas/tests.py` |
| 18 | Enlace de un solo uso | cuentas | Enlace ya usado | El mismo enlace deja de valer | Aprobado | `apps/cuentas/tests.py` |
| 19 | Enlace inválido | cuentas | Token alterado | No cambia nada y avisa inválido | Aprobado | `apps/cuentas/tests.py` |
| 20 | Reenviar invitación | cuentas | Cuenta pendiente | Reenvía el correo desde el listado | Aprobado | `apps/cuentas/tests.py` |
| 21 | Permisos por cargo | organizacion / common | Rol + cargo | El cargo suma permisos al rol; no abre módulos de administración; la API reserva `positions` al admin | Aprobado | `apps/common/tests.py`, `apps/organizacion/tests.py` |

Comando:

```bash
cd ~/code/ina/backend/abstergo
bash scripts/verificar.sh        # espera VERIFICACIÓN OK
```

Resultado de la última corrida (2026-12-06): **153 pruebas, 0 fallos**; `ruff` limpio; `bash scripts/verificar.sh` termina en `VERIFICACIÓN OK`.

## 2. Pruebas manuales de interfaz

Complementan a las automáticas; se ejecutan en la URL AWS con acceso de
evaluación.

| Requisito | Precondición | Pasos | Esperado | Estado |
|---|---|---|---|---|
| SweetAlert2 | Sesión con escritura | Dar de baja un registro y cancelar; luego confirmar | Pide confirmación; avisa el resultado; no muestra éxito si falla | Aprobado |
| Modal del CRUD | Sesión con escritura | "Nuevo" en un mantenedor, guardar con error y luego corregir | El error se ve en el formulario; al guardar refresca el listado | Aprobado |
| Distintivo de delegación | Sesión con perfil | Abrir la cabecera | Muestra código, nombre, usuario y rol; icono y texto, no solo color | Aprobado |
| Selector de contexto | Perfil multi-delegación | Cambiar de delegación y editar con cambios sin guardar | Advierte antes de cambiar; actualiza listados y filtros | Aprobado |
| Estados de listado | Sesión con lectura | Buscar sin coincidencias y dejar vacío | Distingue "sin coincidencias" de "aún no hay registros" | Aprobado |
| Sub Atención dependiente | Sesión con escritura | Elegir tipo y ver la segunda lista; cambiar tipo | Solo muestra las subatenciones del tipo; limpia la no válida | Aprobado |

## 3. Pruebas de estrés

Herramienta: `scripts/estres.py` (biblioteca estándar, sin dependencias nuevas).
Entorno: AWS (EC2 + Apache + gunicorn + MariaDB).

Umbrales definidos de antemano (en el propio script):

- Latencia percentil 95 ≤ 1500 ms.
- Tasa de error ≤ 1 %.

Escenario: petición `GET /login/` (estática + render) subiendo la concurrencia.

```bash
python scripts/estres.py --url <URL_AWS> --ruta /login/ \
    --niveles 5,10,20,40 --duracion 20 --salida docs/verification/pruebas-historicas.md
```

_(la tabla de resultados se anexa al final de este documento al ejecutar el
script sobre el entorno desplegado)_

## 4. Defectos y correcciones

| # | Defecto | Corrección | Estado |
|---|---|---|---|
| 1 | El rol global quedaba acotado por su delegación principal | `activa()` devuelve "todas" salvo elección explícita | Corregido y probado |

## 5. Pendientes por falta de Backend

No quedan pantallas sin persistencia. Todos los mantenedores, el ingreso de
atención y el flujo de acceso persisten en MariaDB. Las tareas y metas
trimestrales **sí están dentro de alcance** (módulo SGR: períodos, indicadores,
metas, ponderadores y semáforo); ver `docs/requirements/historicos/vision.md` §2.

Nota (2026-11-24): esta corrida usa SQLite temporal (`scripts/verificar.sh`) y no
mide rendimiento; el rendimiento de los tableros consolidados (RNF-001) queda
como pendiente en `docs/planning/historicos/auditoria/ROADMAP_COMPLETITUD_ABSTERGO.md`.

### 2026-10-19 08:44 · http://18.209.251.129/login/

| Concurrencia | Solicitudes | RPS | Latencia prom. (ms) | P95 (ms) | Errores | Veredicto |
|---|---|---|---|---|---|---|
| 5 | 203 | 16.6 | 299 | 308 | 0.0% | APRUEBA |
| 10 | 420 | 34.6 | 288 | 300 | 0.0% | APRUEBA |
| 20 | 802 | 65.4 | 303 | 388 | 0.0% | APRUEBA |
| 40 | 1661 | 135.2 | 293 | 320 | 0.0% | APRUEBA |
