# Decisión de alcance: multirrol y parámetros

- Fecha: 2026-12-13.
- Estado: aceptada para la entrega actual.
- Afecta: RF-002, RF-023, RNF-001, RNF-010, RNF-013, RNF-015 y RNF-018.

## 1. RF-002 · Un rol por usuario

- El modelo conserva **un rol principal** por usuario y un **cargo** operativo.
- El cargo suma permisos y explica la diferencia funcional entre funcionarios.
- No se implementa multirrol en esta entrega: exige M2M, formularios, API, semilla y pruebas de regresión.
- Se declara como **fuera de alcance** y se registra como trabajo futuro.
- Mitigación: el rol `delegado` y los cargos cubren los casos de la demo; la matriz es explícita y auditable.

## 2. RF-023 · Porcentaje y tope

- El porcentaje se calcula como avance / meta.
- El cliente define un máximo de **150 %** en su planilla.
- El sistema aplica el tope configurable del período y conserva el valor crudo en el informe de matriz.
- Se declara **verificado con la regla del cliente**, no como divergencia.

## 3. RNF-015 · Parámetros operativos

- Reglas fijas documentadas: máximo 7 registros por día, cierre semanal y −0,30 por reclamo.
- No hay pantalla de configuración para esos parámetros en esta entrega.
- Se declaran como **supuesto operativo** y trabajo futuro.
- Metas, ponderadores, umbrales, topes, catálogos y estados sí se configuran sin cambiar código.

## 4. RNF-001, RNF-010, RNF-013 y RNF-018

- RNF-001: healthcheck y runbook; la meta de 99,5 % se mide en operación.
- RNF-010: script de respaldo y procedimiento; cron/copia externa en AWS.
- RNF-013: matriz Chrome/Edge y validación manual; sin laboratorio automatizado.
- RNF-018: healthcheck, logs y alertas propuestas; paneles de AWS pendientes.
- Se declaran **operativos/parciales**, no ausentes.

## 5. Consecuencia

- La entrega no afirma multirrol ni alta disponibilidad histórica.
- La documentación de cierre y la RTM deben citar esta decisión.
- Cualquier cambio futuro de alcance actualiza este documento y las pruebas.
