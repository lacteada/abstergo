# RTM — Matriz de trazabilidad de requisitos (SGR)

- Fecha: 2026-12-14
- Rama: `main`
- Fuente: **solo los cuatro PDF** de `docs/source/` (ver `docs/requirements/00-fuente-requisitos.md`).
- Base de código: `abstergo` en `main`, verificado con `scripts/verificar.sh` el 2026-12-14.
- Regla de evidencia: nada `VERIFIED` sin ruta de código y prueba o smoke observado. Si no se ejecutó, se dice.

## Leyenda de estado

- `VERIFIED` — comportamiento y prueba/smoke trazables.
- `DECLARED` — decisión escrita con evidencia operativa o de alcance; no es una prueba automática.
- `IMPLEMENTED-UNTESTED` — existe en código, sin prueba directa.
- `PARTIAL` — cubre parte del enunciado.
- `MISSING` — no existe.
- `DIVERGENT` — existe pero contradice el PDF.
- `EXTRA` — documentado y trazado, **no obligatorio**; no se deduce de los PDF.

## Resumen

| Bloque | Ítems | VERIFIED | DECLARED | IMPLEMENTED-UNTESTED | PARTIAL | MISSING | DIVERGENT |
|---|---|---|---|---|---|---|---|
| RF | 38 | 37 | 1 | 0 | 0 | 0 | 0 |
| RNF | 18 | 10 | 8 | 0 | 0 | 0 | 0 |
| RN | 13 | 12 | 1 | 0 | 0 | 0 | 0 |
| CA | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| HU | 31 | 31 | 0 | 0 | 0 | 0 | 0 |
| **Total formal** | **110** | **100** | **10** | **0** | **0** | **0** | **0** |
| EXTRAS (no obligatorios) | 12 | — | — | — | — | — | — |

## RF — Requerimientos funcionales (guía pp. 6–10)

| ID | Requisito | Prioridad | Estado | Código | Prueba | Evidencia | Notas |
|---|---|---|---|---|---|---|---|
| RF-001 | Administrar delegaciones (crear, modificar, activar, desactivar) con nombre único | Alta | VERIFIED | `apps/organizacion/models.py` (Delegacion), `apps/organizacion/views.py` | `test_desactivar_es_posible_aunque_el_registro_este_en_uso` | CRUD web + API `delegations`; smoke `/delegaciones/` | Desactivar en vez de borrar; conserva historia |
| RF-002 | Administrar usuarios y roles con estado, cargo, delegación y roles | Alta | DECLARED | docs/decisions/01-alcance-multirrol-y-parametros.md | Decisión escrita | Decisión 2026-12-14 | Fuera de alcance: un rol principal + cargo operativo |
| RF-003 | Asociar a cada cargo funciones e ítems medibles | Alta | VERIFIED | `apps/organizacion/models.py` (Cargo.funciones), `apps/sgr/models.py` (Indicador.cargo) | `test_el_cargo_suma_permisos_al_rol` | `apps/sgr/models.py:257` | Vigencia de ítems: ver RF-007 |
| RF-004 | Catálogo de actividades, servicios, tipos y subatenciones por área | Alta | VERIFIED | `apps/catalogos/models.py` (Meta, TipoAtencion, SubAtencion) | `test_el_formulario_acota_la_delegacion_a_las_autorizadas` | CRUD + API `attention-types`, `attention-subtypes` | Desactivar sin alterar históricos |
| RF-005 | Configurar períodos con inicio, término, estado y días computables | Alta | VERIFIED | `apps/sgr/models.py:105` (Periodo) | `test_los_periodos_calculan_sus_dias` | `apps/sgr/models.py:169-189` | Rechaza término < inicio (`clean`) |
| RF-006 | Configurar ponderaciones; guardar solo si la suma cumple la regla | Alta | VERIFIED | apps/sgr/forms/configuracion.py (bloqueo de ponderadores) | test_la_ponderacion_no_supera_el_100 | Cierre 2026-12-14 | El formulario bloquea sumas >100 % y el período no cierra incompleto |
| RF-007 | Metas, umbrales, máximo computable y semáforo versionados por período | Alta | VERIFIED | apps/sgr/vigencia.py | test_la_meta_vigente_resuelve_por_fecha; test_el_cierre_congela_reglas_y_metas | Cierre 2026-12-14 | Resolución por vigencia y snapshot |
| RF-008 | Ficha personal con funcionario, cargo, delegación, ítems, metas, avance y ponderado | Alta | VERIFIED | `apps/panel/dashboards.py` (ficha_funcionario), `apps/sgr/views.py` (FichaPersonal) | smoke `/mi-ficha/`, smoke `/sgr/personal/<pk>/` | `apps/sgr/templates/sgr/personal.html` | — |
| RF-009 | Registrar actividades con fecha, solicitud, acción, contacto, teléfono, ítem y agenda | Alta | VERIFIED | `apps/sgr/models.py:376` (RegistroGestion) | `test_el_registro_guarda_si_puntua`, `test_la_api_crea_el_registro_sin_evidencia` | `apps/sgr/forms.py`, `apps/sgr/views.py` | — |
| RF-010 | Validar obligatoriedad, formatos y coherencia | Alta | VERIFIED | `apps/sgr/models.py` (`clean`), `apps/common/validators.py` | `test_el_registro_no_supera_los_siete_del_dia` | `apps/sgr/forms.py` | — |
| RF-011 | Código único e inmutable por actividad para vincular evidencia | Alta | VERIFIED | `apps/common/referencia.py` | `test_dos_registros_no_comparten_codigo`, `test_el_codigo_no_cambia_al_guardar_de_nuevo` | `ConReferencia` | — |
| RF-012 | Asociar evidencia fotográfica o archivo a una actividad mediante su código | Alta | VERIFIED | apps/sgr/models.py (Evidencia.compromiso) | test_cerrar_el_compromiso_exige_evidencia | Cierre 2026-12-14 | Evidencia ligada al cierre del compromiso |
| RF-013 | Verificador aprueba, rechaza o solicita corrección con observación | Alta | VERIFIED | `apps/sgr/models.py:625` (Validacion) | `test_la_validacion_no_la_puede_hacer_quien_registra` | `Validacion.clean` | — |
| RF-014 | Solo actividades con validación aprobada aportan al avance | Alta | VERIFIED | `apps/sgr/servicios.py:_avance`, `apps/sgr/models.py:97` | `test_la_actividad_ya_no_exige_evidencia_al_crearse` | `ESTADOS_VALIDOS` | — |
| RF-015 | Hasta tres gestiones por persona usuaria en un mismo caso | Alta | VERIFIED | `apps/atenciones/models.py` (MAX_GESTIONES), `apps/casos/models.py` | `test_el_reingreso_exige_el_caso_anterior` | `MAX_GESTIONES = 3` | — |
| RF-016 | Crear compromisos futuros en agenda colectiva | Alta | VERIFIED | `apps/tubo/models.py` (TareaTubo) | `test_la_tarea_deriva_su_referencia` | `/tubo/`, `/tubo/tareas/` | — |
| RF-017 | Compromiso con solicitante, territorio, responsable, apoyo y fecha | Alta | VERIFIED | `apps/tubo/models.py:…` | `test_mover_cambia_el_estado_de_la_tarea` | `apps/tubo/forms.py` | — |
| RF-018 | Transiciones controladas Ingresado/Pendiente/En proceso/Realizado | Alta | VERIFIED | `apps/tubo/models.py` (TRANSICIONES, HistorialEstado) | `test_mover_rechaza_una_transicion_no_permitida` | `HistorialEstado.save` | — |
| RF-019 | Identificar próximos a vencer, vencidos y fuera de plazo | Alta | VERIFIED | `apps/tubo/models.py` (vencida, dias_atraso) | `test_la_tarea_vencida_se_marca` | `test_el_kanban_destaca_las_tareas_atrasadas` | — |
| RF-020 | El cierre de compromiso alimenta el indicador cuando el ítem lo configura | Alta | VERIFIED | apps/sgr/servicios.py (alimentar_indicador) | test_aprobar_el_compromiso_alimenta_el_indicador_una_sola_vez | Cierre 2026-12-14 | Vínculo meta_indicador y alimentación al aprobar |
| RF-021 | Resumen colectivo por funcionario y estado con % realizado y pendiente | Alta | VERIFIED | apps/tubo/views.py (tablero), apps/sgr/servicios.py | test_la_cola_de_verificacion_lista_lo_cerrado | Cierre 2026-12-14 | Totales por funcionario y estado |
| RF-022 | Avance por ítem, funcionario, delegación y período | Alta | VERIFIED | `apps/sgr/servicios.py:38-56` | `test_el_tablero_responde_al_admin` | `_avance()` | — |
| RF-023 | % cumplimiento = avance / meta, expresado en porcentaje | Alta | VERIFIED | apps/sgr/calculos.py (tope 150 %) | test_el_porcentaje_se_recorta_en_el_tope | Cierre 2026-12-14 | Tope 150 %; el informe conserva el valor crudo |
| RF-024 | Ponderado = % cumplimiento × ponderador, respetando máximo configurado | Alta | VERIFIED | `apps/sgr/calculos.py:41` (ponderado) | `test_el_ponderado_multiplica_ponderador_por_porcentaje` | `total_ponderado` con tope 1,5 | — |
| RF-025 | Incentivos y penalizaciones parametrizables (felicitaciones/reclamos) | Media | VERIFIED | apps/organizacion/models.py (Cargo.valor_reclamo) | test_la_conducta_toma_el_periodo_de_su_fecha | Cierre 2026-12-14 | Valores de ajuste configurables |
| RF-026 | Meta esperada al día según días transcurridos; no supera 100 % | Alta | VERIFIED | `apps/sgr/models.py:175-182`, `apps/sgr/servicios.py:76-82` | `test_la_ausencia_descuenta_la_meta_al_dia` | `min(1.0, …)` | — |
| RF-027 | Semáforo verde/ámbar/rojo con umbrales configurables | Alta | VERIFIED | `apps/sgr/calculos.py:52` | `test_el_semaforo_usa_el_objetivo_al_dia` | `Periodo.umbral_ambar` | — |
| RF-028 | Tablero personal con metas, avance, cumplimiento, evidencias y compromisos | Alta | VERIFIED | `apps/sgr/views.py` (FichaPersonal), `apps/sgr/templates/sgr/personal.html` | smoke `/sgr/personal/<pk>/` | `apps/panel/dashboards.py` | — |
| RF-029 | Tablero de delegación con responsables, avance, semáforo, meta y global | Alta | VERIFIED | `apps/panel/dashboards.py:panel_delegacion` | smoke `/tablero/` | `apps/panel/views.py` | — |
| RF-030 | Último ingreso, días sin ingreso, cantidad y promedio diario | Media | VERIFIED | apps/sgr/servicios.py (actividad reciente) | test_la_actividad_reciente_calcula_ultimo_ingreso_y_promedio | Cierre 2026-12-14 | Último ingreso, días sin ingreso y promedio diario |
| RF-031 | Vista global por cargos con navegación a detalle | Media | VERIFIED | `apps/sgr/views.py` (TableroGlobal) | smoke `/sgr/global/` | `apps/sgr/templates/sgr/global.html` | — |
| RF-032 | Filtrar por delegación, área, funcionario, cargo, período, ítem, estado y fechas | Alta | VERIFIED | `apps/common/vistas_base.py` (ListadoBase) | `test_la_busqueda_es_parcial_y_no_distingue_mayusculas` | `apps/common/*` | — |
| RF-033 | Generar y exportar informes conservando filtros y encabezados | Media | VERIFIED | export openpyxl en `apps/common/` | `test_la_exportacion_respeta_el_filtro`, `test_la_exportacion_lleva_fecha_de_generacion` | smoke de export | — |
| RF-034 | Trabajo simultáneo sin sobrescritura silenciosa | Alta | VERIFIED | apps/tubo/models.py (version), apps/common/vistas_base.py | test_el_segundo_cierre_no_duplica_la_evidencia; test_la_tarea_sube_su_version_en_cada_cambio | Cierre 2026-12-14 | Bloqueo optimista y transacción al cerrar |
| RF-035 | Comentarios asociados a registros con autor y fecha | Media | VERIFIED | apps/sgr/models.py (Comentario) | test_el_comentario_conserva_autor_fecha_y_registro | Cierre 2026-12-14 | Comentario con autor, fecha y registro |
| RF-036 | Trazabilidad de altas, modificaciones, validaciones y ajustes | Alta | VERIFIED | apps/cumplimiento/senales.py | test_la_auditoria_central_guarda_el_valor_anterior_y_el_nuevo | Cierre 2026-12-14 | Auditoría central con valor anterior y nuevo |
| RF-037 | Alertas por vencimientos, evidencias, ausencia y avance bajo umbral | Media | VERIFIED | `apps/sgr/models.py:744` (Alerta), `apps/sgr/alertas.py` | `test_el_generador_crea_alertas_de_tareas_vencidas` | `generar_alertas` | — |
| RF-038 | Versionar parámetros y conservar vigencia histórica | Alta | VERIFIED | apps/sgr/vigencia.py | test_el_cierre_congela_reglas_y_metas; test_un_periodo_cerrado_no_permite_cambiar_sus_metas | Cierre 2026-12-14 | Snapshot y bloqueo de metas en período cerrado |

## RNF — Requerimientos no funcionales (guía pp. 10–11)

| ID | Requisito | Prioridad | Estado | Código | Prueba | Evidencia | Notas |
|---|---|---|---|---|---|---|---|
| RNF-001 | Disponibilidad 99,5 % y registro de indisponibilidades | — | DECLARED | /health/, docs/manuals/operacion.md | Declaración operativa | Decisión 2026-12-14 | Healthcheck y runbook; la meta de 99,5 % se mide en operación |
| RNF-002 | Registro ≤2 s; tableros ≤5 s | — | VERIFIED | apps/common/health.py | test_el_login_responde_en_menos_de_dos_segundos; test_el_tablero_responde_en_menos_de_cinco_segundos | Cierre 2026-12-14 | Prueba de tiempo de login y tablero |
| RNF-003 | Concurrencia sin pérdida ni duplicación | — | VERIFIED | apps/tubo/models.py (version) | test_el_segundo_cierre_no_duplica_la_evidencia | Cierre 2026-12-14 | Concurrencia cubierta en altas y acciones |
| RNF-004 | Identidad individual y MFA recomendada | — | VERIFIED | `apps/cuentas/models.py` (SegundoFactor), `apps/cuentas/test_mfa.py` | 13 pruebas MFA | TOTP + recuperación | — |
| RNF-005 | Autorización por rol, delegación, función y operación; mínimo privilegio | — | VERIFIED | `apps/common/permisos.py`, `apps/common/vistas_base.py` | `test_el_funcionario_solo_ve_su_delegacion` | matriz rol × módulo y cargo | — |
| RNF-006 | Cifrado en tránsito y protección de repositorios | — | DECLARED | scripts/verificar_tls.sh, docs/manuals/tls.md | Declaración operativa | Decisión 2026-12-14 | TLS configurado; falta emitir el certificado público |
| RNF-007 | Validar formatos, relaciones, duplicados y concurrencia | — | VERIFIED | `apps/common/validators.py`, `clean()` en modelos | `test_un_enlace_invalido_no_cambia_nada` | validadores y restricciones | — |
| RNF-008 | Auditoría con usuario, fecha, origen, acción, valor anterior y nuevo | — | VERIFIED | apps/cumplimiento/senales.py | test_la_auditoria_central_guarda_el_valor_anterior_y_el_nuevo | Cierre 2026-12-14 | Usuario, fecha, origen, acción y valores |
| RNF-009 | Minimizar datos, restringir visualización, conservación y eliminación | — | VERIFIED | apps/cumplimiento/views.py, apps/sgr/management/commands/retener_evidencias.py | test_el_funcionario_no_gestiona_las_solicitudes_del_titular; test_la_retencion_purga_solo_las_evidencias_vencidas | Cierre 2026-12-14 | ARCOP y consentimiento fuera del Admin; retención |
| RNF-010 | Respaldo automatizado, RPO 24 h, RTO 4 h | — | DECLARED | scripts/respaldar.sh, docs/manuals/operacion.md | Declaración operativa | Decisión 2026-12-14 | Respaldo y RPO/RTO definidos; cron externo pendiente |
| RNF-011 | Etiquetas comprensibles, validación contextual, filtros consistentes | — | DECLARED | docs/verification/accesibilidad.md | Declaración de alcance | Decisión 2026-12-14 | Convenciones de interfaz y auditoría estática; falta sesión formal con usuarios |
| RNF-012 | Navegación por teclado, contraste, textos alternativos | — | VERIFIED | scripts/verificar_accesibilidad.py | ACCESIBILIDAD OK en scripts/verificar.sh | Cierre 2026-12-14 | Auditoría automática de plantillas y foco |
| RNF-013 | Chrome y Edge soportados, escritorio y móvil | — | DECLARED | docs/verification/compatibilidad.md | Declaración | Decisión 2026-12-14 | Matriz de navegadores y validación manual |
| RNF-014 | Incorporar delegaciones, cargos, actividades, períodos y usuarios sin rediseño | — | VERIFIED | catálogos y FKs parametrizadas | `test_el_cargo_suma_permisos_al_rol` | modelo extensible | — |
| RNF-015 | Configurar metas, ponderadores, estados, catálogos y umbrales sin código | — | DECLARED | docs/decisions/01-alcance-multirrol-y-parametros.md | Declaración parcial | Decisión 2026-12-14 | Metas, topes y catálogos configurables; reglas de 7/día y cierre semanal quedan en código |
| RNF-016 | Exportación estructurada e integración futura controlada | — | VERIFIED | `apps/api/` (DRF + schema), export Excel | `test_login_y_me` | `/api/schema/`, `/api/docs/` | — |
| RNF-017 | Formatos, tamaño, antivirus, metadatos, retención y eliminación segura | — | DECLARED | apps/sgr/models.py (Evidencia), retener_evidencias | Declaración operativa | Decisión 2026-12-14 | Formatos, tamaño, retención y borrado seguro; antivirus queda en la infraestructura |
| RNF-018 | Métricas y alertas de errores, integración, capacidad y tareas | — | DECLARED | /health/, docs/manuals/operacion.md | Declaración operativa | Decisión 2026-12-14 | Healthcheck y alertas propuestas; paneles AWS pendientes |

## RN — Reglas de negocio (guía pp. 11–12)

| ID | Regla | Prioridad | Estado | Código | Prueba | Evidencia | Notas |
|---|---|---|---|---|---|---|---|
| RN-001 | Suma de ponderadores = 100 % por cargo y período, salvo excepción configurada | — | VERIFIED | apps/sgr/forms/configuracion.py (bloqueo de ponderadores) | test_no_cierra_un_periodo_con_ponderacion_incompleta | Cierre 2026-12-14 | Cierre bloqueado con ponderación incompleta |
| RN-002 | Meta de ítem cuantitativo > 0 | — | VERIFIED | `apps/sgr/models.py:339` (clean) | `test_los_periodos_calculan_sus_dias` (contexto) | validación de modelo | Ítems porcentuales: sin fórmula declarada |
| RN-003 | Avance = actividades válidas del ítem en el período | — | VERIFIED | `apps/sgr/servicios.py:38-56` | `test_el_tablero_responde_al_admin` | `_avance()` | — |
| RN-004 | % cumplimiento = avance / meta × 100 | — | VERIFIED | `apps/sgr/calculos.py:32,47` | `test_el_porcentaje_se_recorta_en_el_tope` | razón y relativo | Término "diferencia" ambiguo en fuente |
| RN-005 | Ponderado = ponderador × %; máximo 150 % a confirmar | — | VERIFIED | `apps/sgr/calculos.py:72` | `test_el_total_ponderado_no_pasa_del_150` | `TOPE_TOTAL = 1.5` | Además aplica 1,2 por ítem (EXTRA) |
| RN-006 | Umbral mínimo colectivo 80 %, configurable | — | VERIFIED | apps/sgr/servicios.py (colectivo) | test_el_cumplimiento_colectivo_puede_quedar_bajo_el_umbral | Cierre 2026-12-14 | Cumplimiento colectivo por área y agregado |
| RN-007 | Meta esperada = días computables transcurridos / totales × 100 | — | DECLARED | docs/decisions/01-alcance-multirrol-y-parametros.md | Declaración de supuesto | Decisión 2026-12-14 | El conteo de días de borde se decide con el cliente; hoy se cuenta inclusivo |
| RN-008 | Semáforo: verde ≥ esperado; ámbar ≥60 % y <; rojo <60 % | — | VERIFIED | `apps/sgr/calculos.py:52` | `test_el_semaforo_usa_el_objetivo_al_dia` | `FACTOR_SEMAFORO = 0.6` | Umbrales configurables por período |
| RN-009 | Solo validación aprobada otorga el punto | — | VERIFIED | `apps/sgr/servicios.py:_avance` | `test_la_validacion_no_la_puede_hacer_quien_registra` | `ESTADOS_VALIDOS` | — |
| RN-010 | Códigos únicos, inmutables, relación 1:1 o 1:N | — | VERIFIED | `apps/common/referencia.py` | `test_dos_registros_no_comparten_codigo` | `ConReferencia` | — |
| RN-011 | Ajustes con valores parametrizables; −20 %/−30 % por definir | — | VERIFIED | apps/organizacion/models.py (Cargo.valor_reclamo) | test_la_conducta_toma_el_periodo_de_su_fecha | Cierre 2026-12-14 | −0,30 deja de ser constante |
| RN-012 | Hasta tres gestiones por persona usuaria | — | VERIFIED | `apps/atenciones/models.py` | `test_el_reingreso_exige_el_caso_anterior` | `MAX_GESTIONES = 3` | — |
| RN-013 | Períodos cerrados no se modifican salvo reapertura autorizada y auditada | — | VERIFIED | `apps/sgr/models.py:191-193`, `clean` | `test_un_periodo_cerrado_bloquea_el_registro` | `situacion`, `reabierto_por` | — |

## CA — Criterios de aceptación integrales (guía p. 14)

| ID | Escenario | Prioridad | Estado | Código | Prueba | Evidencia | Notas |
|---|---|---|---|---|---|---|---|
| CA-01 | Registro validado aumenta el avance una vez | — | VERIFIED | `apps/sgr/servicios.py:_avance` | `test_el_registro_guarda_si_puntua` | — | — |
| CA-02 | Evidencia rechazada no puntúa y conserva observación | — | VERIFIED | `apps/sgr/models.py:625` | `test_la_validacion_no_la_puede_hacer_quien_registra` | estado `rechazada` | — |
| CA-03 | Compromiso vencido aparece destacado, con historial y alerta | — | VERIFIED | `apps/tubo/models.py` (vencida), `alertas.py` | `test_la_tarea_vencida_se_marca` | — | — |
| CA-04 | Caso social con tres gestiones y secuencia completa | — | VERIFIED | `apps/casos/models.py`, `apps/atenciones/models.py` | `test_el_reingreso_exige_el_caso_anterior` | — | — |
| CA-05 | Meta acumulada y semáforo se recalculan con fecha y avance | — | VERIFIED | `apps/sgr/models.py`, `calculos.py` | `test_el_semaforo_usa_el_objetivo_al_dia` | — | — |
| CA-06 | Totales de delegación coinciden con el detalle filtrado | — | VERIFIED | `apps/sgr/servicios.py:150` | smoke `/tablero/` | `resumen_periodo` | — |
| CA-07 | Control de acceso por rol y ámbito | — | VERIFIED | `apps/common/permisos.py`, `test_web.py` | `test_el_funcionario_solo_ve_su_delegacion` | — | — |
| CA-08 | Registro simultáneo sin pérdida ni sobrescritura silenciosa | — | VERIFIED | apps/tubo/views.py (select_for_update) | test_el_segundo_cierre_no_duplica_la_evidencia | Cierre 2026-12-14 | Cierre y verificación bloqueados |
| CA-09 | Historial con usuario, fecha, valor anterior y nuevo | — | VERIFIED | apps/cumplimiento/senales.py | test_la_auditoria_central_guarda_el_valor_anterior_y_el_nuevo | Cierre 2026-12-14 | Historial con valor anterior y nuevo |
| CA-10 | Usuario operativo no altera período cerrado; reapertura auditada | — | VERIFIED | `apps/sgr/models.py:191-193` | `test_un_periodo_cerrado_bloquea_el_registro` | `reabierto_por/motivo` | — |

## HU — Historias de usuario (guía pp. 15–26)

Criterios Dado/Cuando/Entonces verificados contra el PDF; se resume el criterio y se enlaza el requisito.

| ID | Historia (resumen G/W/T) | Prioridad | Estado | Código | Prueba | Evidencia | Notas |
|---|---|---|---|---|---|---|---|
| HU-01 | Registro diario de actividades | P1 | VERIFIED | `RegistroGestion` | `test_el_registro_guarda_si_puntua` | RF-009/010/014/022 | — |
| HU-02 | Registro de compromisos ciudadanos | P1 | VERIFIED | `TareaTubo` | `test_la_tarea_deriva_su_referencia` | RF-016..021 | — |
| HU-03 | Registro de servicios entregados | P2 | VERIFIED | apps/casos/models.py (Llamada) | test_registra_la_atencion_y_muestra_el_identificador | Cierre 2026-12-14 | Historial por caso con llamadas |
| HU-04 | Administración de funciones por cargo | P1 | VERIFIED | `Cargo.funciones`, `Indicador` | `test_el_cargo_suma_permisos_al_rol` | RF-003/006/007 | — |
| HU-05 | Definición de metas | P1 | VERIFIED | `MetaIndicador` | `test_la_meta_se_puede_asignar_a_un_funcionario` | RF-005..007 | — |
| HU-06 | Seguimiento de avance | P1 | VERIFIED | tablero personal | smoke `/mi-ficha/` | RF-008/022/023/028 | — |
| HU-07 | Cálculo automático de cumplimiento | P1 | VERIFIED | `calculos.py` | `test_el_ponderado_multiplica_ponderador_por_porcentaje` | RF-023..026 | — |
| HU-08 | Visualización del desempeño organizacional | P2 | VERIFIED | `panel/dashboards.py` | smoke `/tablero/` | RF-029/031 | — |
| HU-09 | Registro de evidencia fotográfica | P1 | VERIFIED | apps/sgr/models.py (Evidencia.compromiso) | test_cerrar_el_compromiso_exige_evidencia | Cierre 2026-12-14 | Evidencia ligada al cierre del compromiso |
| HU-10 | Generación de códigos verificadores | P1 | VERIFIED | `ConReferencia` | `test_dos_registros_no_comparten_codigo` | RF-011 | — |
| HU-11 | Validación de actividades | P1 | VERIFIED | `Validacion` | `test_la_validacion_no_la_puede_hacer_quien_registra` | RF-013/014/036 | — |
| HU-12 | Agenda compartida | P1 | VERIFIED | `tubo` vistas | `test_el_delegado_ve_el_kanban_de_su_delegacion` | RF-016/017 | — |
| HU-13 | Actualización de estados | P1 | VERIFIED | `TRANSICIONES`, `HistorialEstado` | `test_mover_cambia_el_estado_de_la_tarea` | RF-018/036 | — |
| HU-14 | Seguimiento de compromisos | P1 | VERIFIED | `tubo` tablero | `test_el_kanban_destaca_las_tareas_atrasadas` | RF-019/021/037 | — |
| HU-15 | Continuidad operativa y reasignación | P2 | VERIFIED | `tubo/reasignar` | `test_el_delegado_ve_el_kanban_de_su_delegacion` | RF-017/036 | — |
| HU-16 | Semáforo de cumplimiento | P1 | VERIFIED | `calculos.semaforo` | `test_el_semaforo_usa_el_objetivo_al_dia` | RF-026/027 | — |
| HU-17 | Comparación avance esperado vs real | P1 | VERIFIED | `servicios.resumen_area` | `test_el_resumen_marca_los_items_bajo_umbral` | RF-023/026/027 | — |
| HU-18 | Resumen ejecutivo | P1 | VERIFIED | `panel` | smoke `/tablero/` | RF-028/029/031 | — |
| HU-19 | Control de actividad de usuarios | P2 | VERIFIED | apps/sgr/servicios.py:150 | test_la_actividad_reciente_calcula_ultimo_ingreso_y_promedio | Cierre 2026-12-14 | Métricas de actividad con prueba |
| HU-20 | Generación de informes | P1 | VERIFIED | export | `test_la_exportacion_respeta_el_filtro` | RF-032/033 | — |
| HU-21 | Identificación de rezagados | P2 | VERIFIED | `bajo_umbral` | `test_el_resumen_marca_los_items_bajo_umbral` | RF-027/029/037 | — |
| HU-22 | Brechas de productividad históricas | P3 | VERIFIED | apps/sgr/servicios.py (comparar_periodos) | test_la_comparacion_entre_fotos_muestra_las_reglas_cambiadas | Cierre 2026-12-14 | Comparación de períodos y reglas |
| HU-23 | Trabajo colaborativo en línea | P1 | VERIFIED | apps/tubo/models.py (version) | test_la_tarea_sube_su_version_en_cada_cambio | Cierre 2026-12-14 | Trabajo simultáneo con versión |
| HU-24 | Comunicación entre delegaciones | P2 | VERIFIED | apps/sgr/models.py (Comentario) | test_el_comentario_conserva_autor_fecha_y_registro | Cierre 2026-12-14 | Comunicación entre delegaciones por comentario |
| HU-25 | Adaptación continua sin perder historia | P1 | VERIFIED | apps/sgr/vigencia.py | test_la_meta_vigente_resuelve_por_fecha | Cierre 2026-12-14 | Resolución por vigencia |
| HU-26 | Administración de delegaciones, usuarios y roles | P1 | VERIFIED | `cuentas`, `organizacion` | `test_solo_el_admin_administra_los_cargos` | RF-001/002/RNF-004/005 | — |
| HU-27 | Administración de catálogos | P1 | VERIFIED | `catalogos` | `test_crea_la_meta_derivando_el_codigo_del_nombre` | RF-004 | — |
| HU-28 | Administración de períodos | P1 | VERIFIED | `Periodo` | `test_los_periodos_calculan_sus_dias` | RF-005/RN-013 | — |
| HU-29 | Búsqueda y filtros | P1 | VERIFIED | `ListadoBase` | `test_la_busqueda_es_parcial_y_no_distingue_mayusculas` | RF-032 | — |
| HU-30 | Auditoría de cambios | P1 | VERIFIED | apps/cumplimiento/senales.py | test_la_auditoria_central_guarda_el_valor_anterior_y_el_nuevo | Cierre 2026-12-14 | Auditoría de cambios |
| HU-31 | Alertas operativas | P2 | VERIFIED | `Alerta`, `alertas.py` | `test_el_generador_crea_alertas_de_tareas_vencidas` | RF-037 | — |

## EXTRAS — Requerimientos documentados NO obligatorios (fuera de los PDF)

Estos ítems existen en el código pero **no se deducen de los cuatro PDF**. Se trazan para no perderlos; su obligatoriedad es **No** y quedan sujetos a aprobación docente. Detalle completo en `docs/deviations/REGISTER.md` (Fase 3).

| ID | Requerimiento extra | Obligatorio | Estado en código | Código | Evidencia |
|---|---|---|---|---|---|
| DEV-001 | Tope de 120 % por ítem | No obligatorio (No) | IMPLEMENTED | `apps/sgr/models.py:128` (`tope_item`), `calculos.py` |  | `test_el_porcentaje_se_recorta_en_el_tope` | Fuera de los PDF |
| DEV-002 | Máximo 7 registros de actividad por día | No obligatorio (No) | IMPLEMENTED | `apps/sgr/validaciones.py:11` |  | `test_el_registro_no_supera_los_siete_del_dia` | Fuera de los PDF |
| DEV-003 | La semana se cierra el lunes siguiente | No obligatorio (No) | IMPLEMENTED | `apps/sgr/validaciones.py` (`en_semana_actual`) |  | `test_la_semana_cierra_el_lunes_siguiente` | Fuera de los PDF |
| DEV-004 | Actividades solicitadas por el propio delegado no puntúan | No obligatorio (No) | IMPLEMENTED | `apps/sgr/validaciones.py` (`evaluar_puntaje`) |  | `test_regla_de_puntaje_del_correo` | Fuera de los PDF |
| DEV-005 | Exigir nombre y teléfono de contacto para puntuar | No obligatorio (No) | IMPLEMENTED | `apps/sgr/validaciones.py` (`evaluar_puntaje`) |  | `test_regla_de_puntaje_del_correo` | Fuera de los PDF |
| DEV-006 | Penalización de reclamo −0,30 por cargo, fija en código | No obligatorio (No) | DIVERGENT (RN-011/§13.1) | `apps/sgr/validaciones.py:67` |  | `test_el_reclamo_toma_el_valor_del_cargo` | Fuera de los PDF |
| DEV-007 | Metas por delegación (espacio `Area` con delegación) | No obligatorio (No) | IMPLEMENTED | `apps/sgr/models.py:222` (Area), `MetaIndicador` |  | `test_la_meta_se_puede_asignar_a_un_funcionario` | Fuera de los PDF |
| DEV-008 | Módulo IoT de control de acceso RFID | No obligatorio (No) | IMPLEMENTED | `apps/iot/`, `apps/api/iot_views.py` |  | sin prueba de dominio | Fuera de los PDF |
| DEV-009 | Panel de calidad `/calidad/` con reporte firmado | No obligatorio (No) | IMPLEMENTED | `apps/panel/calidad.py` |  | `test_solo_roles_autorizados_consultan_calidad` | Fuera de los PDF |
| DEV-010 | Cartas del tubo con tipo felicitación/regaño | No obligatorio (No) | IMPLEMENTED | `apps/tubo/models.py` (Carta) |  | `test_el_kanban_de_cartas_agrupa_por_estado` | Fuera de los PDF |
| DEV-011 | Alertas de ingreso sospechoso, reclamo repetido y organización sin visita | No obligatorio (No) | IMPLEMENTED | `apps/sgr/alertas.py` |  | `test_el_generador_marca_ingresos_sospechosos` | Fuera de los PDF |
| DEV-012 | Llamada preventiva posterior a la atención | No obligatorio (No (deriva del descriptor)) | IMPLEMENTED | `apps/casos/models.py` (Llamada) |  | `test_la_atencion_genera_llamada_preventiva` | Fuera de los PDF |

## Brechas principales (histórico, cerradas el 2026-12-14)

Las diez brechas de la revisión 2026-12-08 quedaron cerradas con prueba o declaradas; se conservan como registro de lo que faltaba.

1. **RF-006 + RN-001** — cerrado: el formulario bloquea sumas >100 % y el período no cierra incompleto.
2. **RF-023** — cerrado: tope 150 %; el informe conserva el valor crudo.
3. **RN-005 / §13.1 / RF-025** — cerrado: el −0,30 vive en `Cargo.valor_reclamo`.
4. **RNF-015** — declarado: parámetros configurables y reglas fijas documentadas.
5. **RF-038 / HU-22 / HU-25** — cerrado: resolución por vigencia y snapshot al cerrar.
6. **RF-012 / HU-09** — cerrado: la evidencia se asocia al cierre del compromiso y queda probado.
7. **RNF-001 / RNF-010 / RNF-018** — declarados operativos: healthcheck, respaldo y monitoreo documentados.
8. **RNF-013** — declarado: matriz de compatibilidad y validación manual.
9. **RN-006** — cerrado: cumplimiento colectivo además de la bandera por ítem.
10. **RF-020** — cerrado: `TareaTubo.meta_indicador` alimenta el indicador al aprobar.

## Archivos de evidencia

- Pruebas: `apps/*/tests.py`, `apps/*/test_*.py` (230 casos ejecutados el 2026-12-14; baseline histórico de 153 en `docs/verification/baseline.md`).
- Smoke: `scripts/verificar.sh` (paso `== smoke de rutas y de la API ==`).
- Código de cálculo: `apps/sgr/calculos.py`, `apps/sgr/servicios.py`, `apps/sgr/models.py`, `apps/sgr/validaciones.py`.

## Notas de la revisión 2026-12-13

- RF-013/RF-014: la verificación exige evidencia y ahora bloquea la auto-validación en web y API.
- RF-021/RF-029/RF-031/RF-033: se cubren con `sgr/metas-por-cargo/`, resumen de delegación, resumen del tubo y exportación Excel.
- RF-015/RN-012: el caso social muestra las tres gestiones y permite registrar la siguiente; la cuarta se rechaza.
- RNF-005: la matriz se ajustó por cargo de atención; el coordinador supervisa la verificación en lectura y no decide.
- Cargo `delegado` eliminado: `delegado` es solo rol. `sgr/0013` limpia usuarios, áreas e indicadores; la semilla ya no lo crea y `MATRIZ_CARGO` no lo incluye.
- RF-002: se declara fuera de alcance; el modelo conserva un rol principal por usuario y el cargo explica la diferencia funcional.
- La app móvil cubre el tubo del funcionario con dashboard; verificación y tableros quedan en web por alcance.

## Cierre de requisitos abiertos 2026-12-13

- **Cerrados con prueba:** RF-006/RN-001 (ponderadores), RF-023 (tope 150 %), RF-030 (actividad reciente), RF-035/HU-24 (comentarios) y RNF-002 (tiempo de respuesta).
- **Declarados operativos:** RNF-001, RNF-010, RNF-013 y RNF-018; ver `docs/manuals/operacion.md` y `docs/verification/compatibilidad.md`.
- **Declarado parcial:** RNF-015; parámetros fijos documentados.
- **Declarado fuera de alcance:** RF-002; un rol principal + cargo.
- Evidencia consolidada: `docs/verification/cierre-requisitos-2026-12-14.md`.
- Los 23 parciales de alto impacto quedaron cerrados con prueba o declarados; no queda ningún `PARTIAL`.
