# Cierre de requisitos abiertos · 2026-12-13

- Alcance: los 8 requisitos abiertos del checklist B10, las 4 pruebas faltantes y la divergencia RF-002.
- Criterio: **cerrado** = implementado y probado; **declarado** = decisión escrita y evidencia operativa o de alcance.
- Base automatizada: **216 pruebas** en verde al 2026-12-13.
- Cobertura resultante: **81/110 verificados**, 23 parciales y 6 declarados.
- Cierre social: RF-012/HU-09 (evidencia en la actividad), RF-021/HU-19 (resumen por colaborador/estado) y HU-03 (historial de llamadas del caso).
- TLS: configuración de producción, `scripts/verificar_tls.sh` y `docs/manuals/tls.md`; el certificado público sigue pendiente de emisión.
- No se afirma que los 23 parciales restantes estén cerrados; siguen en la lista de alto impacto.

## Matriz de decisión

| ID | Requisito | Decisión | Evidencia |
|---|---|---|---|
| RF-002 | Uno o más roles por usuario | **Declarado fuera de alcance** para esta entrega; un rol principal + cargo | `docs/decisions/01-alcance-multirrol-y-parametros.md` |
| RF-006 / RN-001 | Ponderadores suman 100 % | **Cerrado**: el formulario bloquea sumas >100 % y el período no cierra si un área no suma 100 % | `test_la_ponderacion_no_supera_el_100`, `test_no_cierra_un_periodo_con_ponderacion_incompleta`, `test_cierra_un_periodo_con_ponderacion_completa` |
| RF-023 | Avance / meta en porcentaje | **Cerrado con regla del cliente**: tope máximo 150 %; el informe conserva el valor crudo | `test_el_porcentaje_se_recorta_en_el_tope`; `docs/decisions/01...` |
| RF-030 | Actividad reciente y promedio diario | **Cerrado con prueba** | `test_la_actividad_reciente_calcula_ultimo_ingreso_y_promedio` |
| RF-035 / HU-24 | Comentarios con autor, fecha y registro | **Cerrado con prueba** | `test_el_comentario_conserva_autor_fecha_y_registro` |
| RNF-002 | 2 s registro/consulta; 5 s tableros | **Cerrado con prueba de tiempo** | `test_el_login_responde_en_menos_de_dos_segundos`, `test_el_tablero_responde_en_menos_de_cinco_segundos` |
| RNF-001 | Disponibilidad y registro de indisponibilidades | **Declarado operativo**: healthcheck + runbook; la meta de 99,5 % se mide en operación | `/health/`, `docs/manuals/operacion.md` |
| RNF-010 | Respaldo, RPO 24 h, RTO 4 h | **Declarado operativo**: script y procedimiento; cron/copia externa en AWS | `scripts/respaldar.sh`, `docs/manuals/operacion.md` |
| RNF-013 | Chrome/Edge escritorio y móvil | **Declarado**: matriz de compatibilidad y validación manual | `docs/verification/compatibilidad.md` |
| RNF-015 | Configuración sin cambiar código | **Declarado parcial**: metas, ponderadores, umbrales, topes y catálogos son configurables; reglas fijas documentadas | `docs/decisions/01...` |
| RNF-018 | Monitoreo de errores, integración, capacidad y tareas | **Declarado operativo**: healthcheck, logs y alertas propuestas; paneles AWS pendientes | `/health/`, `docs/manuals/operacion.md` |

## Qué cambió en el código

- `Periodo.clean` bloquea el cierre con ponderaciones incompletas.
- `MetaIndicadorForm.clean` bloquea una suma de ponderadores superior a 100 %.
- Nuevo `GET /health/` con verificación de base.
- Nuevas pruebas de ponderadores, actividad reciente, comentarios, rendimiento y healthcheck.

## Qué queda

- 27 requisitos parciales de alto impacto: RF-012/HU-09, RF-020, RF-034/CA-08, RF-036/RNF-008/CA-09/HU-30, RF-038/HU-25/HU-22, entre otros.
- RNF-001/010/018 requieren configuración y evidencia de operación en AWS.
- RNF-013 requiere capturas manuales de escritorio y móvil.
- RF-002 queda como trabajo futuro si el cliente exige multirrol real.
- La RTM y la confirmación se actualizan con esta decisión; no se ocultan los parciales.
