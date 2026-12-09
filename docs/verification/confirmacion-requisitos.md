# Confirmación de estado de requisitos

- Fecha: 2026-12-08
- Base de código: `abstergo`, commit `3f9761f` (rama `main`).
- Fuente: solo los cuatro PDF de `docs/source/`.
- Evidencia: `docs/traceability/rtm.md`, `rtm.csv` y `docs/verification/baseline.md`.
- Regla: ningún requisito se declara completo sin código y prueba o smoke verificable.

## Conclusión

**No es correcto afirmar que todos los requisitos están completos.** El estado verificado es:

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

- La semilla `datos_nuevos/usuarios.json` contiene identidades institucionales. Debe sustituirse por datos sintéticos antes de publicar el repositorio o desplegar (RNF-009).
- Esta documentación no reproduce nombres, correos ni RUT.
