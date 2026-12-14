# EVA3 · Planner, brecha de commits y defensa

- Fecha: 2026-12-10
- Repo: `~/code/ina/backend/abstergo`, HEAD `edb2e3f`
- Fuentes: guía PDF del 28-11-2026 (base `e2ab667`), `docs/traceability/rtm.csv`, `docs/traceability/commits.csv`, `docs/traceability/tablero.json`, `PLAN.md`, `docs/verification/confirmacion-requisitos.md`.
- Fuente del Planner: export `Abstergo · P1-C1 · Kanban.xlsx` del 10-12-2026, 33 tarjetas, contrastado con 93 commits y la RTM.

## 1. Respuesta corta: ¿HU o requisitos?

- La rúbrica no pide tarjetas por RF: pide **"Planner con historia, tarea, responsable, WIP y revisión"**.
- La **historia de usuario es la tarjeta**; el requisito detallado es la **etiqueta de trazabilidad** y el **criterio de aceptación**.
- Cambiar todo a tarjetas por RF te haría perder la columna "historia" que evalúa la pauta.
- La estructura correcta es de dos niveles: **HU (por qué)** + **tareas y AC por RF (qué)** + **commit/prueba (evidencia)**.
- Si el docente pide "requisitos detallados", anexa `docs/traceability/tablero.html`; no reemplaces el Planner por ese tablero.
- Una HU sola es demasiado gruesa: el detalle va en el checklist y en los criterios Dado/Cuando/Entonces.

## 2. Diagnóstico del Planner real (export 10-12-2026)

- **33 tarjetas**: 30 en `Terminado`, 2 en `Pendiente`, 1 en `Revisión`, 0 en `En curso`.
- El tablero muestra un cementerio de trabajo, no flujo: 30 cerradas contra 1 en revisión y 0 en ejecución; los WIP 3/2 no se ejercitan.
- **0 tarjetas con fecha de inicio y 0 con fecha de vencimiento**; no se puede explicar el flujo con fechas.
- **3 tarjetas sin checklist**: HU-22, HU-25 y QA-01.
- Todas tienen notas, pero 31 citan solo `e2ab667` o `d58e31e`; no hay enlace al commit específico de cada cambio.
- **6 tarjetas en `Terminado` tienen requisito parcial o sin prueba**: HU-03, HU-09/11, HU-19, HU-23, HU-24 y HU-30.
- La tarjeta de demo de la guía, `HU-SEG-01 / T01`, ya está en `Terminado`, 3/3, cerrada por Sebastian el 30-11 y asignada a Gabriel; la guía dice Revisión, Demian y revisión pendiente.
- La tarjeta que sí está en `Revisión` y sirve para tu parte es `REV-01 / T01`, asignada a Sebastian, 1/3 y sin fechas.
- El formato HU + T01 es correcto para la rúbrica; el problema es que T01 es genérica y no tiene AC ni tareas por RF.
- Faltan tarjetas para **22 commits posteriores a `d58e31e`** y para los requisitos ausentes/divergentes.

## 3. Tablero propuesto

- Columnas: `KAN Pendiente`, `KAN Listo`, `KAN En curso WIP 3`, `KAN Revisión WIP 2`, `KAN Terminado`.
- Entrada a `Listo`: título con HU + RF, AC escritos, evidencia esperada y responsable asignado.
- Entrada a `En curso`: una tarea activa por persona; si el WIP está lleno, se revisa o se ayuda a cerrar antes de tomar otra.
- Entrada a `Revisión`: la revisa alguien distinto de quien implementó; se registra quién, qué comprobó y cuándo.
- Entrada a `Terminado`: AC positivos y negativos, prueba o CI en verde, documento actualizado y revisión registrada.
- Etiquetas: `EP-0x`, `RF-0xx`, `RNF-0xx`, `RN-0xx`, `DEV-0xx`, `DOC`, `CI`, `UI`, `RIESGO`.
- Campos: responsable, prioridad, fecha de inicio, fecha de vencimiento, estado general y depósito.
- No inventar fechas históricas: si la tarjeta se reconstruye, usa la fecha del commit y anota "reconstruida".

## 4. Plantilla de tarjeta

- Título: `[HU-13 · RF-018] Actualizar estado de un compromiso`.
- Necesidad: `Como <actor> quiero <objetivo> para <beneficio>`.
- Requisitos: RF, RNF y RN que toca; si no toca ninguno, `—` y el motivo.
- AC positivo: `Dado <contexto> cuando <acción> entonces <resultado observable>`.
- AC negativo: `Dado <contexto> cuando <acción inválida> entonces el servidor rechaza`.
- Checklist: modelo/migración, vista/API, permiso y alcance, prueba, documento, CI, revisión.
- Evidencia: hash de commit, ejecución de CI, archivo y nombre exacto de la prueba.
- Límite: qué no cubre la tarjeta, para no sobreafirmar en la defensa.
- Revisión: nombre, fecha y qué se comprobó.

### Ejemplo completo: CU-04

- Título: `[HU-13 · RF-018] Mover un compromiso de Pendiente a En proceso`.
- Necesidad: como gestor quiero actualizar el seguimiento de un compromiso para que el estado refleje la gestión real.
- Requisitos: RF-016, RF-017 y RF-018.
- AC positivo: dado un compromiso Pendiente visible para un usuario con permiso, cuando solicita A Proceso, entonces el servidor guarda En proceso, la tarjeta aparece en esa columna y el Historial identifica el cambio y su autor.
- AC negativo: dado un compromiso Pendiente, cuando se solicita un destino no permitido, entonces la vista Mover rechaza la operación y no crea historial.
- Checklist: `TareaTubo`, `TRANSICIONES`, `Mover.post`, `HistorialEstado`, prueba positiva, prueba negativa, documento.
- Evidencia: `apps/tubo/models.py`, `apps/tubo/views.py`, `apps/tubo/tests.py`, commit del bloque de compromisos.
- Límite: el Historial de estados no es una auditoría completa de todos los campos.
- Revisión: registrar quién revisó la transición y cuándo; si no se ha hecho, dejarla pendiente.
- Ojo: RF-053 (reasignar responsable) no existe en los cuatro PDF. Si se menciona, decir que es un identificador interno/EXTRA, no un requisito formal.

## 5. Catálogo de tarjetas contra commits

### Tarjeta 1 · Base de identidad y estructura

- Título: `[HU-26 · RF-001/002/003/004] Administrar delegaciones, usuarios, roles, cargos y catálogos`.
- Commits: `dc9e44f`, `3277bb1`, `9df416a`, `d5e5a89`, `9460198`, `2268ce7`, `6c737b0`, `2fb0d0a`, `728b0ea`.
- Estado RTM: RF-001, RF-002, RF-003 y RF-004 `VERIFIED`.
- Tareas: CRUD, borrado lógico, grupos espejo, matriz rol × cargo, permisos web/API, pruebas.
- Evidencia: `apps/organizacion/models.py`, `apps/common/permisos.py`, pruebas de roles.
- Responsable propuesto: rotar entre Gabriel y Demian.

### Tarjeta 2 · Acceso con segundo factor

- Título: `[HU-SEG-01 · RNF-004] Verificar acceso con segundo factor`.
- Commits: `29b4325`, `f544092`, `9b86770`, `f5e4570`, `e2ab667`.
- Estado RTM: RNF-004 `VERIFIED`; en el export la tarjeta está en `Terminado`, 3/3, cerrada por Sebastian el 30-11.
- Tareas: TOTP, recuperación, bloqueo, API, prueba y CI.
- Evidencia: `apps/cuentas/mfa.py`, `apps/cuentas/acceso.py`, pruebas y ejecución de CI.
- Responsable real en el export: Gabriel; la guía dice Demian y está desactualizada.

### Tarjeta 3 · Atenciones y actividades

- Título: `[HU-01 · RF-009/010/011/015] Registrar atenciones y actividades`.
- Commits: `08d674a`, `93a7098`, `1d5cc1a`, `c0f66ee`, `d173065`.
- Estado RTM: RF-009, RF-010, RF-011 y RF-015 `VERIFIED`.
- Tareas: formulario, validación, código único, límite de tres gestiones, modal, prueba.
- Evidencia: `apps/atenciones`, `apps/sgr`, pruebas de registro.

### Tarjeta 4 · Períodos, metas y cálculo

- Título: `[HU-05/06/07 · RF-005/006/007/022/023/025/038] Configurar metas y calcular cumplimiento`.
- Commits: `8618fe6`, `1473ae1`, `44ad65a`, `4d6ab77`, `3f9761f`.
- Estado RTM: RF-005 `VERIFIED`; RF-006 `DIVERGENT`; RF-007 `PARTIAL`; RF-023 `DIVERGENT`; RF-025 y RF-038 `PARTIAL`.
- Tareas: bloquear la suma de ponderadores, versionar por vigencia, snapshot, parametrizar topes, prueba de bloqueo, documento.
- Evidencia: `apps/sgr/models.py`, `apps/sgr/servicios.py`, migraciones 0011 y 0012.
- Regla: esta tarjeta no puede estar en `Terminado`.

### Tarjeta 5 · Evidencias y validación

- Título: `[HU-09/10/11 · RF-012/013/014/020] Adjuntar y validar evidencia`.
- Commits: `b9a6965`, `1473ae1`, `08d674a`.
- Estado RTM: RF-012 `PARTIAL`; RF-013 y RF-014 `VERIFIED`; RF-020 `PARTIAL`.
- Tareas: adjuntar al cerrar, validación por otro usuario, `falta_evidencia`, enlace ítem → compromiso, pruebas.
- Evidencia: `apps/sgr/validaciones.py`, `apps/sgr/servicios.py`, pruebas de validación.
- Regla: la evidencia se adjunta al cerrar el compromiso, no al registrar la actividad.

### Tarjeta 6 · Compromisos y estados, CU-04

- Título: `[HU-13/14 · RF-016/017/018/019] Gestionar compromisos y transiciones`.
- Commits: `8618fe6`, `b9a6965`, `d33a645`, `aec901d`, `6b8d711`, `7ffe21c`, `1a3ed76`.
- Estado RTM: RF-016, RF-017, RF-018 y RF-019 `VERIFIED`; RF-021 `PARTIAL`.
- Tareas: `TareaTubo`, `TRANSICIONES`, `Mover`, `Historial`, `Reasignar`, tablero, prueba positiva y negativa.
- Evidencia: `apps/tubo/models.py`, `apps/tubo/views.py`, `apps/tubo/tests.py`.
- Límite: el historial no es auditoría completa.
- Responsable de la demo: Gabriel, según la guía.

### Tarjeta 7 · Tableros, semáforo y alertas

- Título: `[HU-16/17/18 · RF-026/027/028/030/031/037] Tableros por rol, semáforo y alertas`.
- Commits: `1473ae1`, `5dc04d4`, `90e4380`, `2ac261d`.
- Estado RTM: RF-026, RF-027, RF-028, RF-031 y RF-037 `VERIFIED`; RF-030 `IMPLEMENTED-UNTESTED`.
- Tareas: ficha personal, tablero por rol, semáforo, alertas y prueba de RF-030.

### Tarjeta 8 · Informes y filtros

- Título: `[HU-20/21 · RF-032/033/036] Informes, filtros y exportación`.
- Commits: `2ac261d`, `d173065`, `2e8261c`.
- Estado RTM: RF-032 y RF-033 `VERIFIED`; RF-036 `PARTIAL`.
- Tareas: filtros, exportación, encabezados, auditoría parcial y pruebas.

### Tarjeta 9 · Auditoría y versionado

- Título: `[HU-30 · RF-036/038 · RNF-008] Auditoría y versionado`.
- Commits: `1473ae1`, `44ad65a`.
- Estado RTM: `PARTIAL`.
- Tareas: cubrir altas, modificaciones, validaciones y ajustes; registrar usuario, fecha, origen, valor anterior y nuevo; snapshot por vigencia.

### Tarjeta 10 · Calidad, CI y MariaDB

- Título: `[DEV-009 · RNF-003/016] Verificación reproducible y CI`.
- Commits: `e6ad35a`, `2c708d7`, `d58e31e`, `5669566`.
- Estado RTM: RNF-003 `PARTIAL`; RNF-016 `VERIFIED`; DEV-009 es EXTRA.
- Tareas: script, JUnit, firma, panel, CI, MariaDB dedicada y barrido de UI.

### Tarjeta 11 · IoT RFID

- Título: `[DEV-008] Control de acceso RFID`.
- Commits: `d369763`, `517eb9c`, `4d99538`, `23959bc`, `a44a86b`, `ace1c05`, `6414198`, `edb2e3f`.
- Estado RTM: EXTRA; no es requisito de los cuatro PDF.
- Tareas: endpoint, `last-scan`, barrera, cierre a los 10 s, bloqueo por baja de usuario y pruebas.
- Regla: no presentarlo como requisito formal.

### Tarjeta 12 · Interfaz

- Título: `[RNF-011/012 · RF-032/033] Base visual, formularios y barrido de interfaz`.
- Commits: `2e8261c`, `d173065`, `5669566`.
- Estado RTM: RNF-011 y RNF-012 `PARTIAL`.
- Tareas: tokens, componentes, galería, formularios, barrido y pruebas de UI.

### Tarjeta 13 · Documentación y trazabilidad

- Título: `[DOC] RTM, fuente de requisitos, decisiones, arquitectura y manuales`.
- Commits: `0e8640e`, `abf3c93`, `355373e`, `62ce4fd`, `d627722`, `a16732e`, `3c286dc`.
- Estado RTM: entregable, no requisito.
- Tareas: RTM, fuente oficial, decisiones, arquitectura, manuales y confirmación.

### Tarjeta 14 · Deuda y requisitos ausentes

- Título: `[DEUDA] RNF-001/010/013/018 y divergentes`.
- Commits: ninguno.
- Estado RTM: `MISSING` y `DIVERGENT`.
- Tareas: disponibilidad, respaldo, compatibilidad Chrome/Edge, monitoreo, bloquear ponderadores, parametrizar reglas fijas y alinear el porcentaje.
- Regla: debe estar en `Pendiente`, nunca en `Terminado`.

### Tarjeta 15 · Trabajo sin commit

- Título: `[EN CURSO] Trazabilidad commit ↔ requisito y mejoras de UI`.
- Archivos: `docs/traceability/commits.csv`, `docs/traceability/tablero.html`, `docs/traceability/tablero.json`, `scripts/trazabilidad.py`, `apps/panel`, `static/js/mensajes.js`, `templates/`.
- Estado: sin commit al cierre de este documento.
- Tareas: revisar, probar, commit y actualizar la tarjeta.

## 6. Brecha exacta entre Planner y commits

- Export del 10-12-2026; la referencia más nueva en las notas es `d58e31e` (29-11).
- `git log d58e31e..HEAD` deja **22 commits sin tarjeta**:
  - IoT RFID: `d369763`, `517eb9c`, `4d99538`, `23959bc`, `a44a86b`, `ace1c05`, `6414198`, `edb2e3f`.
  - SGR y metas: `1473ae1`, `44ad65a`, `4d6ab77`, `3f9761f`.
  - Documentación y RTM: `0e8640e`, `abf3c93`, `355373e`, `62ce4fd`, `d627722`, `a16732e`, `3c286dc`.
  - UI del 10-12: `2e8261c`, `d173065`, `5669566`.
- No hay tarjeta para los ausentes RNF-001, RNF-010, RNF-013 y RNF-018.
- No hay tarjeta para los divergentes RF-006/RN-001, RF-023 y RNF-015.
- No hay tarjeta separada para HU-09; la combinada HU-09/11 oculta que HU-09 es `PARTIAL`.
- `QA-01` está en `Terminado` como registro histórico, pero el CI de `d58e31e` falló en Evidencia de calidad; falta `HU-CAL-01 / T01`.
- `HU-CAL-01 / T02` está en `Terminado` por implementar MariaDB, pero sus notas dicen que no hay ejecución MariaDB nueva.
- **6 tarjetas deben salir de `Terminado`**: HU-03, HU-09/11, HU-19, HU-23, HU-24 y HU-30.
- HU-22 y HU-25 están bien en `Pendiente`; sus notas ya declaran la brecha.
- La tarjeta HU-12 cita RF-055, que no existe en los cuatro PDF; usa RF-032/033.
- Cobertura: 33 tarjetas para 31 HU; el problema no es cantidad, sino que 22 commits y los requisitos abiertos no tienen tarjeta.
- Trabajo sin commit que no puede presentarse como evidencia: los archivos listados en la tarjeta 15.

## 7. Guion de dos minutos para Planner

- Abre el plan del equipo y muestra una sola tarjeta, no recorras todo el tablero.
- Di: "Elegimos Kanban para visualizar y limitar el trabajo de un equipo pequeño".
- Señala las columnas y los WIP: tres en curso, dos en revisión.
- Abre `[REV-01 / T01] Revisar trazabilidad RF ↔ UML ↔ prototipo`: está en `Revisión`, asignada a Sebastian, con 1/3 comprobaciones.
- Muestra el checklist: actores/RF/siete CU, observaciones del revisor y CU-04 con estados e historial.
- Despliega las notas: alcance de siete CU, criterios de aceptación y enlaces a Canva, `permisos.py` y `tubo/models.py`.
- Di: "La revisión está en curso; por eso no está terminada. Falta contrastar los criterios y registrar quién revisó".
- Si quieres mostrar seguridad, abre `HU-SEG-01 / T01`, pero di que ya está cerrada, asignada a Gabriel y con evidencia histórica `e2ab667`; no repitas que sigue en Revisión.
- Cierra: "El tablero de Planner sigue el trabajo del equipo; el tubo de Abstergo sigue gestiones municipales. Son objetos distintos".

## 8. Resumen de estudio: Planner

- Qué evalúa la pauta: historia, tarea, responsable, WIP y revisión.
- Kanban no es Scrum: no hay sprint, Product Owner ni Scrum Master formales.
- Kanban sí es flujo, políticas, límites y revisión.
- `Pendiente`: trabajo identificado.
- `Listo`: trabajo suficientemente definido para tomarlo.
- `En curso`: ejecución.
- `Revisión`: comprobación por otra persona.
- `Terminado`: política de cierre cumplida.
- WIP 3/2: límites elegidos por el equipo; Planner no los bloquea automáticamente.
- Una tarjeta puede estar `En curso` en el campo general y en `Revisión` en el depósito.
- `Terminado` no es lo mismo que "implementado".
- El tablero de Planner no es el tubo municipal de Abstergo.
- No inventes velocidad, lead time ni porcentajes históricos.
- Preguntas probables:
  - ¿Kanban es lo mismo que Planner? No: Planner es la herramienta; Kanban es la forma de gestionar el flujo.
  - ¿Los WIP están automatizados? No; son políticas visibles.
  - ¿Por qué no marcan todo como terminado? Porque falta revisión o un AC.
  - ¿Por qué la tarjeta está En curso y en Revisión? Son dos niveles distintos.
  - ¿Por qué eligieron Kanban? Flujo continuo, equipo pequeño y necesidad de limitar trabajo abierto.
  - ¿Qué harían si Revisión se llena? Revisar o ayudar a cerrar antes de tomar más trabajo.

## 9. Resumen de estudio: caso de uso general

- El rectángulo delimita Abstergo; los actores van fuera.
- Los óvalos son objetivos, no botones ni pasos.
- Las líneas son asociaciones; no indican orden temporal.
- `Gestor municipal` agrupa a Funcionario y Delegado solo para las operaciones compartidas del alcance.
- `Verificador` participa en Validar evidencia.
- `Coordinador` participa en Consultar resultados y Configurar metas.
- `Administrador` administra usuarios y tiene acceso transversal, indicado aparte.
- El general es un resumen de funciones principales, no el inventario completo del sistema.
- No se usan `include` ni `extend`: relacionar funciones no basta para justificarlos.
- La sesión es una precondición, no un login repetido dentro de cada caso.
- El diagrama se ajustó al código: las vistas SGR exigen permiso, por eso consulta el Coordinador.
- La ficha de CU-04 explica el detalle que el general no muestra.
- Preguntas probables:
  - ¿Qué diferencia hay entre el general y CU-04? El general da alcance; CU-04 da flujo, precondiciones, alternativas y postcondición.
  - ¿Por qué no hay include/extend? Porque no se justifican con la semántica UML.
  - ¿Gestor municipal es un rol nuevo? No; es una agrupación de presentación.
  - ¿Por qué Administrador no está conectado a cada óvalo? Porque tiene acceso transversal y se indica en una nota.
  - ¿Por qué usa una cuenta administradora en la demo? Porque permite recorrer todos los bloques; los rechazos se defienden con la matriz y las pruebas.
  - ¿Mover la tarjeta garantiza persistencia? No; hay que recargar y consultar el Historial.
  - ¿El historial registra cualquier cambio? No; registra transiciones de estado.
  - ¿Dos pasos son dos factores? No; deben ser factores distintos, como contraseña y posesión del autenticador.

## 10. Inconsistencias que debes corregir antes de exponer

- La guía usa `CU-04 = Gestionar compromisos`; `docs/requirements/artefactos.md` usa `CU-09 = Gestionar compromisos`. En la defensa manda el Canva/guía; corrige el documento después.
- La guía cita RF-053 para reasignar responsable, pero RF-053 no existe en los cuatro PDF. Trátalo como interno/EXTRA o no lo cites.
- La guía fija 148 pruebas y `e2ab667`; el repo ya está en `edb2e3f`. Vuelve a ejecutar `bash scripts/verificar.sh` y usa el conteo real.
- La guía dice `HU-SEG-01 / T01` en Revisión, con Demian y revisión pendiente; el export dice Terminado, con Gabriel, 3/3 y cierre de Sebastian el 30-11. Actualiza el guion o usa `REV-01 / T01`.
- La tarjeta `HU-12 / T01` cita RF-055; ese identificador no existe en los cuatro PDF. Usa RF-032/033.
- Hay trabajo sin commit; no lo presentes como evidencia hasta commitearlo.
- La distribución de la guía asigna el general y CU-04 a Gabriel y Planner a Sebastian; si tu parte cambió, alinearlo con el equipo.

## 11. Checklist antes de presentar

- Ejecutar `bash scripts/verificar.sh` y anotar fecha, commit y número real de pruebas.
- Commitear o descartar el trabajo pendiente de la tarjeta 15.
- Sacar de `Terminado` las 6 tarjetas con requisito parcial o sin prueba: HU-03, HU-09/11, HU-19, HU-23, HU-24 y HU-30.
- Crear tarjetas para los 22 commits posteriores a `d58e31e`: metas/topes, migraciones, RTM/docs, IoT y UI.
- Crear tarjeta para RNF-001/010/013/018, para RF-006/RN-001, RF-023 y RNF-015, y para `HU-CAL-01 / T01`.
- Agregar fechas y checklist a HU-22, HU-25 y QA-01.
- Completar en cada tarjeta: responsable, AC, checklist, commit, CI y revisión.
- Verificar que ningún `PARTIAL` o `DIVERGENT` esté en `Terminado`.
- Revisar que los WIP reales no superen 3 en curso y 2 en revisión.
- Usar `REV-01 / T01` como tarjeta de demo: está en Revisión, 1/3, sin fechas.
- Confirmar antes de la clase el estado real de `HU-SEG-01 / T01`; no repetir la guía vieja.
- Llevar capturas de respaldo del Planner por si falla la conexión.
