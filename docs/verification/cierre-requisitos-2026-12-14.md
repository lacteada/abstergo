# Cierre de requisitos parciales · 2026-12-14

- Alcance: los 22 requisitos que seguían parciales después del cierre del 2026-12-13.
- Resultado: **18 cerrados con prueba** y **4 declarados** con decisión escrita.
- Verificación: `bash scripts/verificar.sh` en verde; **230 pruebas**, `ruff` limpio y auditoría de accesibilidad OK.
- Estado de la RTM: **100/110 verificados, 10 declarados, 0 parciales**.

## Qué se cerró con prueba

| Requisito | Cambio | Prueba |
|---|---|---|
| RF-007, RF-038, HU-22, HU-25 | `apps/sgr/vigencia.py`: resolución por `vigente_desde`, foto de reglas y metas al cerrar, comparación entre períodos | `test_la_meta_vigente_resuelve_por_fecha`, `test_el_cierre_congela_reglas_y_metas`, `test_un_periodo_cerrado_no_permite_cambiar_sus_metas`, `test_la_comparacion_entre_fotos_muestra_las_reglas_cambiadas` |
| RF-034, RNF-003, CA-08, HU-23 | `TareaTubo.version`, bloqueo `select_for_update` al cerrar y verificar, manejo de `IntegrityError` en web y API | `test_el_segundo_cierre_no_duplica_la_evidencia`, `test_la_tarea_sube_su_version_en_cada_cambio` |
| RF-036, RNF-008, CA-09, HU-30 | `apps/cumplimiento/senales.py`: auditoría central por señales con usuario, IP, acción y valor anterior/nuevo | `test_la_auditoria_central_guarda_el_valor_anterior_y_el_nuevo` |
| RF-020 | `TareaTubo.meta_indicador`; al aprobar la evidencia se crea el registro del indicador una sola vez | `test_aprobar_el_compromiso_alimenta_el_indicador_una_sola_vez` |
| RF-025, RN-011 | `Cargo.valor_reclamo`; la conducta toma el período de su fecha y deja de usar la constante −0,30 | `test_la_conducta_toma_el_periodo_de_su_fecha` |
| RN-006 | Cumplimiento colectivo del área y del agregado, además de la bandera por ítem | `test_el_cumplimiento_colectivo_puede_quedar_bajo_el_umbral` |
| RNF-009 | CRUD web de solicitudes del titular y consentimientos, con permiso `compliance` y lectura auditada | `test_el_funcionario_no_gestiona_las_solicitudes_del_titular`, `test_el_coordinador_lee_y_el_admin_gestiona` |
| RNF-012 | `scripts/verificar_accesibilidad.py` dentro de `scripts/verificar.sh` | `ACCESIBILIDAD OK` |
| RNF-017 | Retención de evidencias y borrado seguro del archivo | `test_la_retencion_purga_solo_las_evidencias_vencidas` |

## Qué queda declarado

| Requisito | Decisión |
|---|---|
| RNF-006 | TLS configurado y verificable; falta emitir el certificado público. |
| RNF-011 | Convenciones de interfaz y auditoría estática; falta la sesión formal con usuarios. |
| RNF-017 | Formatos, tamaño, retención y borrado seguro implementados; el antivirus queda en la infraestructura. |
| RN-007 | El conteo de días de borde se decide con el cliente; hoy se cuenta inclusivo. |

## A qué rol pertenece cada cambio

- **Admin**: configuración SGR (períodos, áreas, indicadores, metas), cumplimiento (solicitudes y consentimientos) y auditoría.
- **Coordinador**: lee SGR, cumplimiento y auditoría; no gestiona solicitudes ni configura usuarios.
- **Delegado**: opera compromisos, evidencias, cierres y ajustes de su delegación.
- **Funcionario**: registra actividades y evidencias; el cierre lo verifica otro perfil.
- **Verificador**: aprueba o rechaza evidencias; no administra el kanban.
- **Consulta**: solo lectura de tableros e informes.

## Migraciones

- `organizacion/0008_cargo_valor_reclamo` y `0009_datos_valor_reclamo`.
- `sgr/0014_periodo_snapshot_reglas`.
- `tubo/0009_tareatubo_meta_indicador_tareatubo_version`.

## Comandos de verificación

```bash
bash scripts/verificar.sh
python scripts/verificar_accesibilidad.py
python manage.py retener_evidencias --simular
```
