# Reglas y cálculo

## Parámetros del período

Todos viven en `sgr.Periodo` y son editables sin cambiar código:

- `umbral_minimo` = 0,80 (umbral colectivo, guía p. 11).
- `umbral_ambar` = 0,60 (semáforo, guía p. 12).
- `tope_item` = 1,20 por defecto en el código; el informe muestra el tope aplicado. La decisión académica es 1,50 (guía p. 11 y §13.1 p. 27).
- `tope_total` = 1,50.
- `tope_felicitaciones` = 3; `valor_felicitacion` = 0,10.
- `tope_reclamos` = 2; `valor_reclamo` = −0,20.
- `tope_ajuste` = 0,30.
- `version` y `situacion` para control de cambios y cierre.

## Fórmulas

```
avance(ítem)        = Σ cantidad de registros válidos
                      válido = estado aprobada
                      (si el ítem requiere evidencia: solo aprobada)

cumplimiento(ítem)  = min(avance / meta, tope_item)     meta > 0

ponderado(ítem)     = ponderador × cumplimiento

total(persona)      = min(Σ ponderado + ajustes, tope_total)

días_totales        = (término − inicio).days + 1        (inclusivo)

días_transcurridos  = (min(hoy, término) − inicio).days + 1

computables         = max(0, días_transcurridos − días_ausencia)

fracción            = min(1, computables / días_totales)

esperado            = Σ ponderadores × fracción

relativo            = total / esperado

semáforo            = verde  si total ≥ esperado
                      ámbar  si total ≥ umbral_ambar × esperado
                      rojo   si total < umbral_ambar × esperado

ajustes             = min(felicitaciones, tope_felicitaciones) × valor_felicitacion
                      + reclamos × valor_reclamo, acotado a ±tope_ajuste
```

Implementación pura: `apps/sgr/calculos.py` y `apps/sgr/validaciones.py`. Ensamblado: `apps/sgr/servicios.py`.

## Convención de conteo de días

El código usa **inclusivo en ambos extremos**: cuenta el día de inicio y el día de hoy.

- 2026-07-01 a 2026-09-30 → **92 días** (31 + 31 + 30).
- 2026-07-01 a 2026-08-26 → **57 días**.

La planilla de ejemplo usa diferencia (56/91). Es un ejemplo, no una norma; la regla RN-007 no define el borde. Se adopta 57/92 y se documenta.

## Vectores dorados

### 1. Ejemplo de la planilla (56/91)

- Días transcurridos: 56; días totales: 91.
- Fracción: 56/91 = 0,6154 → **61,54 %**.
- Porcentaje diario: 1/91 = 0,01099 → **1,10 %**.
- Uso: referencia histórica. El sistema no produce este número con la convención inclusiva.

### 2. Convención del sistema (57/92)

- Fracción: 57/92 = 0,6196 → **61,96 %**.
- Porcentaje diario: 1/92 = 0,01087 → **1,09 %**.

### 3. Cumplimiento con tope

- Meta 40, avance 20 → 20/40 = 0,50 → **50 %**.
- Ponderador 0,30 → 0,30 × 0,50 = **0,15**.
- Meta 40, avance 80, tope 1,50 → 80/40 = 2,00 → recortado a **150 %**.
- Ponderador 0,30 → 0,30 × 1,50 = **0,45**.

### 4. Tope total

- Tres ítems al 200 % con ponderadores 0,50/0,30/0,20.
- Con tope por ítem 1,50: 0,75 + 0,45 + 0,30 = 1,50 → **150 %**.
- Con tope por ítem 1,20 (código actual): 0,60 + 0,36 + 0,24 = 1,20 → **120 %**.

### 5. Semáforo en el borde

- Esperado 61,96 %; piso ámbar = 0,60 × 61,96 % = **37,17 %**.
- Total 37,17 % → **ámbar**; 37,16 % → **rojo**; 61,96 % → **verde**.

### 6. Ejemplo completo

Período 2026-07-01 a 2026-09-30, hoy 2026-08-26.

| Ítem | Meta | Avance | Cumplimiento | Ponderador | Ponderado |
|---|---|---|---|---|---|
| Visitas | 40 | 20 | 50,00 % | 0,30 | 0,150 |
| Informes | 12 | 5 | 41,67 % | 0,20 | 0,083 |
| Atenciones | 50 | 30 | 60,00 % | 0,50 | 0,300 |
| **Total** | | | | **1,00** | **0,533** |

- Esperado = 1,00 × 0,6196 = **0,6196**.
- Piso ámbar = 0,60 × 0,6196 = **0,3717**.
- 0,533 ≥ 0,3717 y < 0,6196 → **ámbar**.
- Relativo = 0,533 / 0,6196 = **86,0 %**.

### 7. Ausencias

- 57 días transcurridos − 8 de ausencia = 49 computables.
- Fracción = 49/92 = 0,5326 → esperado **53,26 %**.

## Ajustes

- Felicitación: +0,10 cada una, máximo 3.
- Reclamo: −0,20 por defecto; −0,30 para Apoyo Administrativo (valor fijo actual, a parametrizar).
- El neto se acota a ±0,30 por período.
- §13.1 prohíbe codificar valores fijos: los valores deben quedar en base de datos y visibles.

## Convención del informe del cliente

- El informe de matriz usa la convención de la planilla: `OBJETIVO AL DIA = suma_ponderadores × días_transcurridos / días_totales`, sin tope en 1.0, y `AVANCE = cumplimiento ponderado acumulado`.
- El tablero interno conserva `fracción = min(1, computables / días_totales)` y `relativo = total / esperado`.
- La pantalla del informe debe rotular “Vista cliente” y no mezclar ambas convenciones en la misma tabla.

## Notas de divergencia

- **RF-023**: el porcentaje que muestra el tablero viene recortado por `tope_item`; la razón cruda existe en `relativo()`.
- **RN-001 / RF-006**: la suma de ponderadores solo se advierte, no bloquea el guardado.
- **RN-005**: el 120 % por ítem no está en los PDF; se adopta 150 %.
