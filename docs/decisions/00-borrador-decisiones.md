# Borrador de decisiones abiertas (DEC)

- Fecha: 2026-12-08
- Fuente: solo los cuatro PDF (`docs/source/`).
- Objetivo: que cada decisión se elija viendo el flujo y los números, no en abstracto.
- Estado: **borrador**. Al aprobar, cada una pasa a `docs/decisions/DEC-###.md`.

## Índice por requisito

- **RN-007** · Conteo de días de borde → DEC-001
- **RN-004** · Razón o diferencia en el cumplimiento → DEC-002
- **RN-005** · Alcance del tope de 150 % → DEC-003
- **RN-006** · Umbral mínimo colectivo de 80 % → DEC-004
- **RN-008** · Umbrales del semáforo → DEC-005
- **RN-011** · Valores de felicitaciones y reclamos → DEC-006
- **RF-006** · Bloqueo de ponderadores que no suman 100 % → DEC-007
- **RF-012** · Evidencia en la actividad o en el compromiso → DEC-008
- **RF-008 a RF-015** · Reconstrucción de requisitos corruptos → DEC-009
- **Guía §10–§11** · Secciones ausentes → DEC-010
- **RF-003 y RF-007** · Metas derivadas del descriptor → DEC-011
- **RF-006 y RF-007** · Alcance de la meta: cargo, delegación o empleado → DEC-012
- **RNF-015** · Parametrización de reglas en código → DEC-013
- **RF-026** · Meta esperada topada en 100 % (cerrada) → DEC-014

## Escenario base (se repite en todos los ejemplos)

- Período Q3-2026: inicio **2026-07-01**, término **2026-09-30**.
- Hoy del sistema: **2026-08-26**.
- Delegación **Centro**, cargo **Gestor Social**, funcionaria **A** (sintética).
- Ítems y ponderadores:
  - Visitas en terreno: meta 40, ponderador 0,30.
  - Informes: meta 12, ponderador 0,20.
  - Atenciones: meta 50, ponderador 0,50.
- Registros aprobados: visitas 20, informes 5, atenciones 30.
- Ponderado logrado: 0,30×0,50 + 0,20×0,4167 + 0,50×0,60 = **0,5333 (53,33 %)**.
- Fracción del período:
  - Inclusiva (código): **57/92 = 61,96 %**.
  - Diferencia (hoja): **56/91 = 61,54 %**.

---

## RN-007 · Conteo de días de borde (registro DEC-001)

**Qué dice el PDF.** "Meta esperada al día = días transcurridos computables / días totales computables × 100, **con tratamiento definido para fecha inicial y final**" (p. 12). La regla **no define** ese tratamiento. §13.1 solo prohíbe fijar 90 o 91 días.

**Opciones**
- A. Inclusivo en ambos extremos: `(hoy − inicio) + 1` sobre `(término − inicio) + 1`. Es lo que hace hoy el código.
- B. Diferencia en ambos extremos: `hoy − inicio` sobre `término − inicio`. Es lo que muestra la hoja.
- C. Parametrizar `convencion_dias` por período.

**Flujo con número**
- Indicador "Visitas": meta 100, avance aprobado **37**.
- A: esperado 61,96 %; piso ámbar 37,17 %; 37 % < 37,17 % → **ROJO**.
- B: esperado 61,54 %; piso ámbar 36,92 %; 37 % ≥ 36,92 % → **ÁMBAR**.
- Mismo dato, distinto color. Esa es toda la decisión.

**Consecuencia observable.** La barra de avance muestra "37 % / esperado 61,96 %" (A) o "37 % / esperado 61,54 %" (B), y el semáforo cambia en el borde.

**Recomendación.** **A**, documentando que la hoja es un ejemplo y no una norma; el borde queda como CONSULTA-DOCENTE. Si el docente exige replicar la planilla, **B**.

---

## RN-004 · Razón o diferencia en el cumplimiento (registro DEC-002)

**Qué dice el PDF.** "% de cumplimiento = avance actual / meta del período × 100. La presentación denomina este valor como **diferencia**, pero los ejemplos corresponden a una razón; debe validarse" (p. 11).

**Opciones**
- A. Razón: `avance / meta × 100`.
- B. Diferencia: `meta − avance`.

**Flujo con número**
- Meta 40, avance 20.
- A: **50 %** de cumplimiento. Se lee "va a la mitad".
- B: **20** de diferencia (o −50 %). Se lee "le faltan 20".

**Consecuencia observable.** El tablero dice "Cumplimiento 50 %" (A) o "Diferencia 20" (B). Si se etiqueta "diferencia" pero se calcula razón, el usuario lee el número equivocado.

**Recomendación.** **A** (razón), porque los ejemplos del PDF y §13.1 usan razón. Registrar que "diferencia" era un término erróneo de la presentación.

---

## RN-005 · Alcance del tope de 150 % (registro DEC-003)

**Qué dice el PDF.** "El máximo observado es 150 %" (p. 11) y "El máximo académico inicial es 150 %, pero debe ser configurable" (§13.1, p. 27). No menciona 120 % por ítem.

**Opciones**
- A. Tope **solo al total** de la persona: 150 %.
- B. Tope **150 % por ítem y 150 % total**.
- C. Tope **120 % por ítem y 150 % total** (lo que hace el código hoy; el 120 % es extra).

**Flujo con número.** Tres ítems al 200 % cada uno, ponderadores 0,50 / 0,30 / 0,20:
- A: 1,00 + 0,60 + 0,40 = 2,00 → total **150 %**.
- B: 0,75 + 0,45 + 0,30 = 1,50 → total **150 %**.
- C: 0,60 + 0,36 + 0,24 = 1,20 → total **120 %**.
- Diferencia clave: un solo ítem al 200 % no puede aplastar al resto en B; en A sí.

**Consecuencia observable.** Con C, un equipo que sobrecumple mucho queda en 120 % y no llega al 150 % permitido.

**Recomendación.** **B**: usar 150 % como único número, aplicado a ítem y total, configurable. Elimina el 120 % (DEV-001) sin inventar una cifra nueva.

---

## RN-006 · Umbral mínimo colectivo de 80 % (registro DEC-004)

**Qué dice el PDF.** "El umbral mínimo de cumplimiento **colectivo** indicado en la presentación es 80 %. Deberá ser configurable por período o indicador" (p. 11). §13.1: "Se propone 80 % como valor inicial configurable".

**Opciones**
- A. Por ítem: marcar cada indicador cuyo logrado esté bajo 80 % de su meta.
- B. Colectivo: promedio del equipo contra su esperado, bajo 80 %.
- C. Por persona: total ponderado de cada funcionario bajo 80 %.

**Flujo con número.** Equipo de 3: totales 0,90 / 0,75 / 0,55.
- A: se marcan los ítems individuales bajo 80 % de su meta.
- B: promedio (0,90+0,75+0,55)/3 = **73,33 %** → bajo 80 % → **alerta colectiva**.
- C: solo 0,75 y 0,55 quedan marcados; el equipo no genera alerta.

**Consecuencia observable.** En B, el tablero de delegación muestra "Cumplimiento colectivo 73,3 % — bajo el mínimo 80 %". En A/C no existe ese aviso de equipo.

**Recomendación.** **B** para el umbral colectivo (es lo que dice el texto), y mantener A como diagnóstico por ítem, no como la regla colectiva.

---

## RN-008 · Umbrales del semáforo (registro DEC-005)

**Qué dice el PDF.** Verde si avance ≥ esperado; ámbar si ≥ 60 % del esperado y < esperado; rojo si < 60 % (p. 12). §13.1 lo repite. Añade "Confirmar umbrales".

**Opciones**
- A. Confirmar 60 % (ámbar) y 100 % del esperado (verde), configurables.
- B. Otro valor (p. ej. 70 %).

**Flujo con número.** Esperado 61,96 %.
- Piso ámbar: 0,60 × 61,96 % = **37,17 %**.
- Avance 37,17 % → **ámbar** (incluye el igual).
- Avance 37,16 % → **rojo**.
- Avance 61,96 % → **verde**.

**Consecuencia observable.** Cambiar a 70 % mueve el piso a 43,37 % y muchos casos pasan de ámbar a rojo.

**Recomendación.** **A**: confirmar 60 %, ya configurable por período. No hay razón en el PDF para otro valor.

---

## RN-011 · Valores de felicitaciones y reclamos (registro DEC-006)

**Qué dice el PDF.** "Valores parametrizables. La presentación muestra penalizaciones de −20 % y −30 %, por lo que **se requiere definición oficial**" (p. 12). §13.1: "no se codifican valores fijos hasta que exista una regla parametrizada y aprobada" (p. 27).

**Opciones**
- A. Desactivados hasta definición oficial (valor 0).
- B. Parametrizados por período, con valores por defecto visibles y marcados "por validar".
- C. Mantener el −0,30 fijo por cargo que hoy está en código.

**Flujo con número.** Base ponderada 0,90; esperado 61,96 %.
- Sin reclamo: **0,90 → verde**.
- Un reclamo −0,20: **0,70 → ámbar**.
- Un reclamo −0,30: **0,60 → rojo**.
- Un reclamo −0,30 en C solo para Apoyo Administrativo; el resto usa −0,20: mismo equipo, distinto color según cargo.

**Consecuencia observable.** Con C, dos personas con el mismo desempeño reciben distinto resultado por un valor escondido en el código.

**Recomendación.** **B**: valores en base de datos, editables por período, con etiqueta "por validar". Elimina el valor por cargo hardcodeado (DEV-006).

---

## RF-006 · Bloqueo de ponderadores que no suman 100 % (registro DEC-007)

**Qué dice el PDF.** RF-006: "La configuración se guarda **solo cuando** la suma aplicable cumple la regla" (p. 6). RN-001: suma 100 %, "**salvo excepción formalmente configurada**" (p. 11).

**Opciones**
- A. Bloquear el guardado si la suma ≠ 100 %, con una **excepción registrada** (motivo, autor, vigencia).
- B. Solo advertir en el tablero (lo que hace hoy).
- C. Bloquear siempre, sin excepción.

**Flujo con número.** Gestor Social: 0,30 + 0,20 + 0,40 = **0,90**.
- A: el formulario rechaza "faltan 0,10"; si se registra la excepción con motivo, guarda y el tablero muestra la advertencia.
- B: guarda igual; el tablero muestra "suma 90 %" en amarillo.
- C: rechaza aunque exista justificación institucional.

**Consecuencia observable.** En B se pueden calcular resultados con pesos incompletos sin que nadie lo haya autorizado.

**Recomendación.** **A**: cumple el CA y respeta la excepción de RN-001. La excepción es una fila auditada, no un booleano suelto.

---

## RF-012 · Evidencia en la actividad o en el compromiso (registro DEC-008)

**Qué dice el PDF.** RF-011 (p. 7) y RF-012 (p. 8): el código único de la **actividad** nombra y vincula su evidencia. RF-020 (p. 8): al cerrar un **compromiso validado** se actualiza el ítem.

**Opciones**
- A. Evidencia sobre la actividad (como el PDF).
- B. Evidencia sobre el cierre del compromiso (como el código hoy).
- C. Ambas, según si el ítem se alimenta de actividad o de compromiso.

**Flujo con número.** Ítem "Visitas" con `requiere_evidencia`.
- A: funcionaria registra actividad → código `GES-000123` → sube foto → verificador aprueba → +1 visita.
- B: funcionaria registra actividad → crea compromiso `TUB-000045` → cierra con foto → verificador aprueba → +1 visita.
- C: si el ítem es de actividad, A; si es de compromiso, B; el formulario pide la evidencia donde corresponde.

**Consecuencia observable.** En B, una actividad sin compromiso no puede respaldarse. En A, el cierre de compromiso no tiene evidencia propia.

**Recomendación.** **C**: evidencia obligatoria donde el ítem la exija, con el código como vínculo. Mantiene RF-012 y RF-020 sin inventar.

---

## RF-008 a RF-015 · Reconstrucción de requisitos corruptos (registro DEC-009)

**Qué dice el PDF.** Los textos están dañados con `7ore ta`, `8ore ta`, `8ore tapas` (pp. 7–8). No es un problema de la conversión.

**Opciones**
- A. Reconstruir solo donde otra parte del PDF lo hace **inequívoco**, citando la fuente.
- B. Declararlos ilegibles y trazarlos solo por sus HU.

**Flujo de reconstrucción inequívoca**
- RF-008 "ficha personal" ↔ HU-06 (metas, avance, cumplimiento, evidencias).
- RF-009 "registrar actividades" ↔ HU-01.
- RF-010 "validar campos" ↔ HU-01 + §8.1.
- RF-011 "código único" ↔ HU-10 ("identificador único e inmutable").
- RF-012 "asociar evidencia" ↔ HU-09.
- RF-013 "validar evidencia" ↔ HU-11.
- RF-014 "solo validada aporta" ↔ CA-01/CA-02.
- RF-015 "tres gestiones" ↔ RN-012 + CA-04.

**Recomendación.** **A**, con una tabla de reconstrucción que cite HU/RN/CA por cada RF. Donde no haya apoyo inequívoco, se deja como ilegible.

---

## Guía §10–§11 · Secciones ausentes (registro DEC-010)

**Qué dice el PDF.** La página 14 salta a la 15: faltan "Supuestos, restricciones y decisiones pendientes" y "Trazabilidad con la presentación fuente".

**Opciones**
- A. Reconstruirlas por inferencia.
- B. Declarar la pérdida y no inventar contenido.

**Flujo.** Si se reconstruye A, cualquier restricción inventada se vuelve "requisito" sin respaldo. Si se declara B, la RTM solo usa lo que existe.

**Recomendación.** **B**. Registrar el vacío como limitación de la fuente; no crear contenido normativo nuevo.

---

## RF-003 y RF-007 · Metas derivadas del descriptor (registro DEC-011)

**Qué dice el PDF.** El descriptor define funciones por cargo, sin metas ni ponderadores (p. 1–8).

**Opciones**
- A. No crear metas hasta que Coordinación las defina.
- B. Derivar metas **borrador** desde las funciones, marcadas "propuesta por validar".
- C. Usar solo cargos con métricas explícitas (no hay ninguno).

**Flujo.** Gestor Social:
- Función I.5 "Visitas en terreno" → ítem "Visitas en terreno", meta 40, ponderador 0,30.
- Función III.3 "Informes y estadísticas" → ítem "Informes", meta 12, ponderador 0,20.
- Función I.1 "Recepción y evaluación de casos" → ítem "Atenciones", meta 50, ponderador 0,50.
- Esos valores son una **propuesta**, no una fuente.

**Consecuencia observable.** Con B el sistema se puede demostrar; con A no hay datos. Con B sin etiqueta, alguien podría creer que los valores son oficiales.

**Recomendación.** **B**, con etiqueta visible "propuesta DRAFT — pendiente Coordinación de Delegaciones" en modelo, pantalla y semilla.

---

## RF-006 y RF-007 · Alcance de la meta: cargo, delegación o empleado (registro DEC-012)

**Qué dice el PDF.** §8: "Meta: ítem, **funcionario/cargo**, valor objetivo, unidad y ponderador" (p. 13). La delegación no aparece como alcance de meta.

**Opciones**
- A. Solo cargo × período (lo mínimo formal).
- B. Cargo × período + override por funcionario (lo que §8 permite).
- C. B + override por delegación (extra).

**Flujo con número.** Meta base "Visitas" 40; avance 40; ponderador 0,30.
- A: 40/40 = 100 % → aporte 0,30.
- B: funcionaria tiene meta 50 → 40/50 = 80 % → aporte 0,24.
- C: Centro define 50 y Rural 30 → la misma persona aporta 0,24 en Centro y 0,36 en Rural (con tope 1,2) o 0,40 (con tope 1,5).

**Consecuencia observable.** En C, dos personas del mismo cargo y avance obtienen resultados distintos por territorio.

**Recomendación.** **B** como base formal (cargo + empleado); **C** como EXTRA no obligatorio (DEV-007), desactivado por defecto.

---

## RNF-015 · Parametrización de reglas en código (registro DEC-013)

**Qué dice el PDF.** RNF-015: metas, ponderadores, estados, catálogos y umbrales deben configurarse sin cambios de código (p. 11). Las reglas afectadas hoy son **extras** (vienen del correo, no del PDF): 7 registros/día, cierre semanal, exclusión del delegado, contacto obligatorio, −0,30 por cargo.

**Opciones**
- A. Parametrizar cada extra por período (si se conservan).
- B. Eliminar los extras que no se quieran mantener.
- C. Dejarlos como están.

**Flujo con número.** Día con 8 registros de la misma funcionaria.
- A: el período define `max_registros_dia = 7`; el octavo se rechaza con mensaje configurable. Si mañana se define 10, se cambia en pantalla.
- B: no hay límite; los 8 se guardan.
- C: el 7 está fijo en `validaciones.py:11`.

**Consecuencia observable.** En C, cambiar el límite exige despliegue; en A, no.

**Recomendación.** **A** para los extras que se conserven; **B** para los que no. Nunca **C**.

---

## RF-026 · Meta esperada topada en 100 % (cerrada, registro DEC-014)

**Qué dice el PDF.** RF-026: "no supera el 100 % del período" (p. 9). §13.1 y RN-007 lo confirman.

**Decisión.** Se mantiene el tope en 100 % (`min(1.0, …)`). El 118,7 % de la especificación interna no es requisito y no se usa. No requiere acción.

---

## Cómo responder

Basta con una línea por requisito, por ejemplo:

`RN-007=A, RN-004=A, RN-005=B, RN-006=B, RN-008=A, RN-011=B, RF-006=A, RF-012=C, RF-008..015=A, §10–11=B, RF-003/RF-007=B, RF-006/RF-007=B+C(extra), RNF-015=A`

Las que dejes en blanco se registran con mi recomendación como `ASSUMPTION`.
