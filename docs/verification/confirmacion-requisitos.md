# Confirmación de estado de requisitos

- Fecha: 2026-12-08
- Base de código: `abstergo`, commit `3f9761f` (rama `main`).
- Fuente: solo los cuatro PDF de `docs/source/`.
- Evidencia: `docs/traceability/rtm.md`, `rtm.csv` y `docs/verification/baseline.md`.
- Regla: ningún requisito se declara completo sin código y prueba o smoke verificable.

## Conclusión

**No es correcto afirmar que todos los requisitos están completos.** El estado verificado es:

Diagnóstico previo al cierre (se conserva como evidencia); después del 2026-12-14 el total es **100/110 verificados y 10 declarados, sin parciales**.

| Bloque | Ítems | VERIFIED | IMPLEMENTED-UNTESTED | PARTIAL | MISSING | DIVERGENT |
|---|---|---|---|---|---|---|
| RF | 38 | 26 | 2 | 8 | 0 | 2 |
| RNF | 18 | 5 | 1 | 7 | 4 | 1 |
| RN | 13 | 9 | 0 | 3 | 0 | 1 |
| CA | 10 | 8 | 0 | 2 | 0 | 0 |
| HU | 31 | 23 | 1 | 7 | 0 | 0 |
| **Total** | **110** | **71 (64,5 %)** | **4** | **27** | **4** | **4** |

Además existen **12 EXTRA** documentados y marcados **no obligatorios** (fuera de los PDF).

## Requisitos verificados (71)

- **RF (26):** 001, 002, 003, 004, 005, 008, 009, 010, 011, 013, 014, 015, 016, 017, 018, 019, 022, 024, 026, 027, 028, 029, 031, 032, 033, 037.
- **RNF (5):** 004, 005, 007, 014, 016.
- **RN (9):** 002, 003, 004, 005, 008, 009, 010, 012, 013.
- **CA (8):** 01, 02, 03, 04, 05, 06, 07, 10.
- **HU (23):** 01, 02, 04, 05, 06, 07, 08, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 26, 27, 28, 29, 31.

## Requisitos parciales (27)

- **RF-007, RF-012, RF-020, RF-021, RF-025, RF-034, RF-036, RF-038.** Causas: versionado por vigencia, evidencia ligada al compromiso, enlace ítem→compromiso, auditoría incompleta, valores de ajuste fijos, concurrencia solo en edición.
- **RNF-003, RNF-006, RNF-008, RNF-009, RNF-011, RNF-012, RNF-017.** Causas: HTTPS opt-in, auditoría y privacidad parciales, usabilidad y accesibilidad sin auditoría, falta antivirus y retención.
- **RN-006, RN-007, RN-011.** Causas: 80 % no es colectivo, borde de días sin definir, valores de ajuste fijos.
- **CA-08, CA-09.** Concurrencia solo en edición; historial parcial.
- **HU-03, HU-09, HU-19, HU-22, HU-23, HU-25, HU-30.** Heredan los parciales anteriores.

## Requisitos implementados sin prueba (4)

- **RF-030** (actividad reciente), **RF-035** (comentarios), **RNF-002** (rendimiento) y **HU-24** (comunicación entre delegaciones).
- Existen en código, pero no tienen una prueba directa que los demuestre.

## Requisitos ausentes (4)

- **RNF-001** disponibilidad y registro de indisponibilidades.
- **RNF-010** respaldo automatizado, RPO 24 h y RTO 4 h.
- **RNF-013** compatibilidad Chrome/Edge y móvil.
- **RNF-018** monitoreo de errores, integración, capacidad y tareas.

## Requisitos divergentes (4)

- **RF-006 / RN-001**: los ponderadores no bloquean el guardado; solo advierten.
- **RF-023**: el porcentaje mostrado se recorta por el tope de ítem.
- **RNF-015**: quedan reglas fijas en código (extras: 7 registros/día, cierre semanal, −0,30 por cargo).

## Extras no obligatorios (12)

- DEV-001 tope 120 % por ítem.
- DEV-002 máximo 7 registros/día.
- DEV-003 cierre semanal el lunes.
- DEV-004 actividades del delegado no puntúan.
- DEV-005 nombre y teléfono obligatorios para puntuar.
- DEV-006 reclamo −0,30 fijo por cargo.
- DEV-007 metas por delegación.
- DEV-008 módulo IoT RFID.
- DEV-009 panel `/calidad/`.
- DEV-010 cartas del tubo.
- DEV-011 alertas extra.
- DEV-012 llamada preventiva (deriva del descriptor).

## Condiciones para declarar el cierre

1. Resolver los 4 divergentes: bloquear pesos, alinear el porcentaje, parametrizar el tope y las reglas extra.
2. Cubrir con prueba los 4 implementados sin prueba.
3. Implementar o declarar fuera de alcance los 4 RNF ausentes.
4. Cerrar los parciales de versionado, evidencia y auditoría.
5. Repetir `bash scripts/verificar.sh` y actualizar la RTM.

## Privacidad

- La semilla `datos_nuevos/usuarios.json` usa identidades sintéticas `@demo.cl` desde el 2026-12-13; no contiene datos institucionales (RNF-009).
- Esta documentación no reproduce nombres, correos ni RUT.

## Actualización post-cierre 2026-12-13
- Cerrados con prueba: RF-006/RN-001, RF-023, RF-030, RF-035/HU-24, RNF-002, RF-012/HU-09, RF-021/HU-19 y HU-03.
- Declarados: RF-002 fuera de alcance; RNF-001, RNF-010, RNF-013, RNF-018 y RNF-015 con decisión y evidencia operativa.
- TLS: `docs/manuals/tls.md` y `scripts/verificar_tls.sh`; falta emitir el certificado público.
- Parciales restantes: 23. La matriz de abajo es el diagnóstico previo; el estado vigente está en `docs/verification/cierre-requisitos-2026-12-13.md`.

## Matriz por categoría y explicación de brechas

- Fecha: 2026-12-13.
- Fuente: `rtm.md` y este documento.
- Regla: los 71 verificados no se repiten; su código y prueba están en la RTM.
- Regla: cada brecha se cierra o se declara fuera de alcance; no se maquilla.

### Resumen
- RF: 26/38 verificados; 8 parciales; 2 sin prueba; 2 divergentes.
- RNF: 5/18 verificados; 7 parciales; 1 sin prueba; 4 ausentes; 1 divergente.
- RN: 9/13 verificados; 3 parciales; 1 divergente.
- CA: 8/10 verificados; 2 parciales.
- HU: 23/31 verificadas; 7 parciales; 1 sin prueba.
- Total previo: 71/110 (64,5 %); **post-cierre: 81/110 (73,6 %)**.

### RF — funcionales
**Verificados (26)**: 001, 002, 003, 004, 005, 008, 009, 010, 011, 013, 014, 015, 016, 017, 018, 019, 022, 024, 026, 027, 028, 029, 031, 032, 033, 037.
**Parciales (8)**:
- RF-007: metas, umbrales y topes sin resolución por vigencia ni snapshot histórico.
- RF-012: la evidencia se adjunta al cerrar el compromiso, no a la actividad.
- RF-020: no hay configuración explícita ítem → compromiso para alimentar el indicador.
- RF-021: resumen colectivo por funcionario y estado incompleto.
- RF-025: incentivos y penalizaciones con valores fijos.
- RF-034: concurrencia solo en edición, no en altas simultáneas.
- RF-036: auditoría parcial; no cubre todos los eventos críticos.
- RF-038: versionado sin resolución efectiva por vigencia.
**Sin prueba (2)**:
- RF-030: actividad reciente y promedio diario existen, sin prueba directa.
- RF-035: comentarios existen, sin prueba directa.
**Divergentes (2)**:
- RF-006: los ponderadores no bloquean el guardado; solo advierten.
- RF-023: el porcentaje mostrado se recorta por el tope del ítem.

### RNF — no funcionales
**Verificados (5)**: 004, 005, 007, 014, 016.
**Parciales (7)**:
- RNF-003: concurrencia solo en edición.
- RNF-006: HTTPS opt-in; TLS efectivo no verificado.
- RNF-008: auditoría parcial.
- RNF-009: privacidad parcial; ARCOP, consentimiento y retención solo por Admin.
- RNF-011: usabilidad sin auditoría formal.
- RNF-012: accesibilidad sin auditoría automatizada.
- RNF-017: sin antivirus ni retención de evidencias.
**Sin prueba (1)**:
- RNF-002: rendimiento sin umbral verificado.
**Ausentes (4)**:
- RNF-001: disponibilidad y registro de indisponibilidades.
- RNF-010: respaldo automatizado, RPO 24 h y RTO 4 h.
- RNF-013: compatibilidad Chrome/Edge y móvil.
- RNF-018: monitoreo de errores, integración, capacidad y tareas.
**Divergente (1)**:
- RNF-015: reglas fijas en código; no se configuran sin programar.

### RN — reglas de negocio
**Verificadas (9)**: 002, 003, 004, 005, 008, 009, 010, 012, 013.
**Parciales (3)**:
- RN-006: el 80 % es bandera por ítem, no cumplimiento colectivo.
- RN-007: el conteo de días de borde no está definido por la fuente.
- RN-011: valores de ajuste fijos; −20 %/−30 % sin definición oficial.
**Divergente (1)**:
- RN-001: la suma de ponderadores no bloquea el guardado.

### CA — criterios de aceptación
**Verificados (8)**: 01, 02, 03, 04, 05, 06, 07, 10.
**Parciales (2)**:
- CA-08: concurrencia solo en edición.
- CA-09: historial con cobertura parcial.

### HU — historias de usuario
**Verificadas (23)**: 01, 02, 04, 05, 06, 07, 08, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 26, 27, 28, 29, 31.
**Parciales (7)**:
- HU-03: historial de servicios por caso incompleto.
- HU-09: evidencia ligada al cierre, no a la actividad.
- HU-19: métricas de actividad sin prueba directa.
- HU-22: brechas históricas sin comparación por versión.
- HU-23: trabajo colaborativo solo en edición.
- HU-25: adaptación sin resolución por vigencia.
- HU-30: auditoría parcial.
**Sin prueba (1)**:
- HU-24: comunicación entre delegaciones sin prueba directa.

### Extras
- 12 extras no obligatorios: tope 120 %, 7 registros/día, cierre semanal, actividades del delegado, nombre/teléfono, −0,30 fijo, metas por delegación, IoT, calidad, cartas, alertas extra y llamada preventiva.
- Se documentan, no se usan para declarar cumplimiento de los PDF.

### Qué falta para decir “web completa”
- Fase 1 · **Cerrada el 2026-12-13:** RF-006/RN-001, RF-023, RNF-015, RF-030, RF-035, RNF-002 y HU-24.
- Fase 2 · Cerrar parciales restantes: RF-007, RF-020, RF-025, RF-034/CA-08, RF-036/RNF-008/CA-09/HU-30, RF-038/HU-25/HU-22 y los RNF/RN de operación.
- Fase 3 · **Declarada:** RNF-001, RNF-010, RNF-013 y RNF-018; TLS preparado, certificado pendiente.
- Fase 4 · Actualizar RTM, confirmación y secciones 3 y 10 del informe.
- Resultado realista: **81/110 tras el cierre**; 86 % con la fase 2 de parciales; 91 % con la fase 3 operativa; 100 % no es realista por ambigüedad y operación.

### Declaraciones de alcance
- RNF-001, RNF-010 y RNF-018 son operación, no pantalla; se implementan con respaldo, monitoreo y runbook o se declaran fuera de alcance.
- RNF-013 se cubre con matriz de navegadores y un dispositivo; no requiere código.
- RN-007 y RNF-015 requieren decisión del cliente o del docente; se registran como supuesto.
- Los extras no cuentan como requisitos de los PDF.

### Revisión 2026-12-13
- Se agregaron pruebas de auto-validación, Metas por cargo, exportación Excel, resumen del tubo, API SGR y flujo de caso social.
- RF-002 se declara fuera de alcance: un rol principal por usuario + cargo operativo; no se implementa multirrol real.
- RF-013/014 y RNF-005 quedan verificados con el bloqueo de auto-validación y la matriz por cargo.
- La app móvil cumple el alcance acordado: dashboard y tubo del funcionario; verificación y tableros quedan en web.

### Cierre de requisitos abiertos (2026-12-13)
- **Cerrados con prueba:** RF-006/RN-001, RF-023 (con tope 150 %), RF-030, RF-035/HU-24 y RNF-002.
- **Declarados operativos:** RNF-001, RNF-010, RNF-013 y RNF-018; ver `docs/manuals/operacion.md` y `docs/verification/compatibilidad.md`.
- **Declarado parcial:** RNF-015; metas, ponderadores, umbrales, topes y catálogos se configuran, pero las reglas de 7/día, cierre semanal y −0,30 quedan en código.
- **Declarado fuera de alcance:** RF-002; un rol principal por usuario y cargo operativo.
- Evidencia consolidada: `docs/verification/cierre-requisitos-2026-12-13.md`.
- Los 23 parciales de alto impacto siguen abiertos y no se ocultan.

## Cierre definitivo 2026-12-14

- **Verificados: 100/110.** Se cerraron con prueba los 18 parciales de código: RF-007, RF-020, RF-025, RF-034, RF-036, RF-038, RNF-003, RNF-008, RNF-009, RNF-012, RN-006, RN-011, CA-08, CA-09, HU-22, HU-23, HU-25 y HU-30.
- **Declarados: 10.** RF-002 (fuera de alcance), RNF-001/010/013/018 (operación), RNF-006 (certificado TLS pendiente), RNF-011 (sesión formal de usabilidad), RNF-015 (reglas fijas documentadas), RNF-017 (antivirus en infraestructura) y RN-007 (conteo de borde por decidir).
- **Parciales: 0.**
- Evidencia y mapa por rol: `docs/verification/cierre-requisitos-2026-12-14.md`.
- Verificación: `scripts/verificar.sh` en verde con 230 pruebas; `scripts/verificar_accesibilidad.py` OK.
- La RTM (`docs/traceability/rtm.md` y `rtm.csv`) ya refleja estos estados.
