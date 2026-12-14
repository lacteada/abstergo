# Coherencia y brechas — SGR Abstergo

- Fecha: 2026-12-13.
- Alcance: cinco roles operativos; `consulta` fuera.
- Método: contraste entre el árbol de casos de uso, la matriz de permisos, el menú, los tableros y la RTM.
- Regla: una incoherencia no se resuelve ocultando el botón; se corrige el permiso, el dato o el caso de uso.
- Regla: los cambios de permisos son cambios de seguridad; se aprueban y se prueban aparte.

## 1. Resumen

- El diseño de los cinco roles es viable sobre el código actual.
- Hay tres incoherencias que afectan la demo: el coordinador no puede aprobar, el verificador necesita delegación y el funcionario ve un tablero de delegación con etiqueta personal.
- Hay dos incoherencias de navegación: el menú muestra acciones que el rol no puede ejecutar y el sidebar tiene demasiados ítems.
- Hay una incoherencia de conteo: las tarjetas de “evidencias por validar” no usan el mismo criterio que la cola de verificación.
- Hay una incoherencia de alcance: `consulta` sigue en el código aunque el diseño use cinco roles.
- Ninguna exige rehacer el sistema; todas se corrigen con cambios acotados.

## 2. Hallazgos críticos

**C-01 · El coordinador no aprueba evidencias (decisión cerrada)**
- Evidencia: `apps/common/permisos.py` declara `validation.write = {ADMIN, VERIFICADOR}`.
- Evidencia: `apps/panel/servicios.py` incluye “Por verificar” en `ACCIONES[COORDINADOR]`.
- Evidencia: `apps/common/menu.py` muestra “Por verificar” con el módulo `validation` de lectura.
- Decisión: se mantiene la aprobación en `verificador` y `admin`; el coordinador ve la cola en lectura. La demo usa un usuario verificador.
- Motivo: el descriptor y el contrato de UX separan registrar, supervisar y validar; el coordinador no es operador de la evidencia.
- Si la pauta exige que el coordinador apruebe, se agrega a `validation.write` y se prueba que no valide lo propio.
- Prioridad: P1.
- Requiere código: no para la decisión actual; sí si se cambia.

**C-02 · El delegado ve “Por verificar” pero no puede actuar**
- Evidencia: `validation.read` incluye `DELEGADO`; `validation.write` no.
- Evidencia: `apps/common/menu.py` muestra el ítem “Por verificar” a todo el que lea `validation`.
- Impacto: el delegado entra a una cola sin botón de decisión; parece un error de permisos.
- Corrección: el ítem “Por verificar” exige `validation` de escritura; si el rol solo lee, mostrar “Evidencias” sin acción de decisión.
- Prioridad: P0.
- Requiere código: sí.

**C-03 · El verificador necesita una delegación autorizada o la cola queda vacía**
- Evidencia: `ALCANCE_GLOBAL = {ADMIN, COORDINADOR}`; `VERIFICADOR` no es global.
- Evidencia: `PorVerificar` usa `acotar(...)` sobre `TareaTubo`.
- Impacto: si el usuario verificador no tiene `delegaciones_autorizadas`, no ve ningún compromiso.
- Corrección: sembrar el usuario demo con delegación; documentar la regla. Si la verificación es central, evaluar agregar `VERIFICADOR` a `ALCANCE_GLOBAL`, pero eso amplía el alcance y debe probarse.
- Prioridad: P0 para la demo.
- Requiere código: no para el caso demo; sí si se decide alcance global.

**C-04 · El verificador no puede leer la actividad que respalda la evidencia**
- Evidencia: `sgr_records.read` no incluye `VERIFICADOR`.
- Evidencia: `Verificar` muestra `tarea.evidencias`, pero no el detalle del `RegistroGestion`.
- Impacto: el verificador decide con el archivo, sin el contexto de la actividad.
- Decisión: se agrega `sgr_records` de lectura a `VERIFICADOR` para que vea el contexto de la actividad; se implementa en la Fase 1.
- Prioridad: P1.
- Requiere código: sí.

**C-05 · “Mi ficha” aparece para el delegado y puede estar vacía**
- Evidencia: `apps/common/menu.py` muestra “Mi ficha” con `sgr_records` de lectura.
- Evidencia: `FichaFuncionario` permite a `DELEGADO` porque tiene `sgr_records`.
- Evidencia: `dashboards.ficha_funcionario` filtra por `usuario`, así que un delegado sin metas ve una ficha vacía.
- Impacto: el delegado entra a una pantalla personal que no le sirve.
- Corrección: ocultar “Mi ficha” al delegado o convertirla en “Ficha del equipo” con selector de funcionario.
- Prioridad: P1.
- Requiere código: sí.

**C-06 · “Mis compromisos” del funcionario muestra toda la delegación**
- Evidencia: `ACCIONES[FUNCIONARIO]` apunta a `tubo:tablero`.
- Evidencia: `Tablero.get_context_data` usa `acotar` por delegación, no por responsable.
- Impacto: la etiqueta promete algo personal y la pantalla muestra el equipo completo.
- Corrección: renombrar a “Compromisos de la delegación” o agregar `?responsable=me` y un filtro visible.
- Prioridad: P1.
- Requiere código: sí.

**C-07 · Las tarjetas de verificación no usan el mismo criterio que la cola**
- Evidencia: `apps/panel/servicios.py` cuenta `Evidencia.objects.filter(estado_revision="pendiente")`.
- Evidencia: `PorVerificar` lista `TareaTubo.objects.filter(estado="por_verificar")`.
- Impacto: la tarjeta puede decir 5 y la cola mostrar 3; parece un error de datos.
- Corrección: unificar el conteo en una sola función de servicio; la tarjeta debe contar compromisos por verificar, no evidencias sueltas.
- Prioridad: P1.
- Requiere código: sí.

**C-08 · La tarjeta de aprobadas del verificador no está acotada**
- Evidencia: `Validacion.objects.filter(decision="aprobada", fecha__gte=inicio_dia, fecha__lt=fin_dia)` no usa `acotar`.
- Impacto: un verificador de una delegación ve aprobaciones de todo el sistema.
- Corrección: acotar por delegación o por verificador; definir qué métrica se quiere.
- Prioridad: P1.
- Requiere código: sí.

**C-09 · El sidebar muestra más de veinte ítems al admin**
- Evidencia: `apps/common/menu.py` tiene 12 ítems de trabajo y 13 mantenedores.
- Impacto: el admin no distingue su tarea principal; el menú compite con el contenido.
- Corrección: navegación por rol con cinco secciones; el resto en “Más” o “Administración”.
- Prioridad: P1.
- Requiere código: sí.

**C-10 · Dos “Metas” y dos “Períodos” con nombres parecidos**
- Evidencia: `menu.py` tiene “Metas de delegación” (`catalogos:metas`) y “Metas SGR” (`sgr:metas`).
- Evidencia: `menu.py` tiene “Configuración del período” (`panel:periodo`) y “Períodos” (`sgr:periodos`).
- Impacto: el usuario no sabe cuál usar; puede cambiar el dato equivocado.
- Corrección: renombrar en la UI: “Metas por delegación” y “Metas por indicador”; “Consola del período” y “Catálogo de períodos”. Si `catalogos.Meta` no se usa, ocultarlo y planificar su retiro.
- Prioridad: P1.
- Requiere código: sí, al menos de etiquetas.

**C-11 · `consulta` sigue en el código aunque el diseño use cinco roles**
- Evidencia: `apps/common/permisos.py` define `CONSULTA`, `MATRIZ`, `menu.py` y `ACCIONES`.
- Impacto: la matriz y la demo hablan de seis roles; el árbol habla de cinco.
- Corrección: declarar `consulta` fuera de alcance; no sembrarlo en la demo. Si se elimina del código, actualizar `MATRIZ`, tests, seed y documentación; no hacerlo a medias.
- Prioridad: P2.
- Requiere código: solo si se elimina.

**C-12 · El inicio del admin prioriza el tablero, no la administración**
- Evidencia: `ACCIONES[ADMIN]` destaca “Tablero SGR”.
- Impacto: el admin aterriza en un tablero de resultados, no en su trabajo de configuración.
- Corrección: destacar “Estado del sistema” con accesos a usuarios, período, calidad y alertas; dejar el tablero como secundario.
- Prioridad: P1.
- Requiere código: sí.

**C-13 · Las tarjetas del admin y coordinador no reflejan su trabajo**
- Evidencia: `tarjetas` muestra actividades, compromisos, evidencias y organizaciones; no muestra usuarios, períodos ni alertas de calidad.
- Impacto: el panel no ayuda a decidir la configuración.
- Corrección: definir KPIs por rol: admin (usuarios activos, períodos abiertos, alertas, evidencias), coordinador (delegaciones bajo umbral, evidencias, actividades, compromisos).
- Prioridad: P1.
- Requiere código: sí.

**C-14 · El funcionario ve el tablero de la delegación con etiqueta “Mi tablero”**
- Evidencia: `menu.py` “Mi tablero” usa `panel:delegacion` con módulo `tasks`.
- Evidencia: `DelegacionDashboard` permite a `FUNCIONARIO` porque tiene `tasks`.
- Impacto: el funcionario ve el estado de toda la delegación, no solo el suyo; la etiqueta confunde.
- Corrección: para funcionario, usar “Mi ficha” como tablero personal y dejar “Tablero de la delegación” solo para delegado, coordinador y admin.
- Prioridad: P1.
- Requiere código: sí.

**C-15 · Evidencias sin antivirus ni retención**
- Evidencia: `docs/architecture/arquitectura.md` reconoce que falta antivirus y retención.
- Evidencia: `apps/sgr/models.py` define extensiones y 25 MB.
- Impacto: la pantalla puede prometer seguridad que el sistema no tiene.
- Corrección: mostrar formatos y tamaño; declarar la limitación en el manual y en la sección de seguridad; no afirmar antivirus.
- Prioridad: P1.
- Requiere código: no para el aviso; sí para el control.

**C-16 · La app móvil cubre el tubo; verificación y tableros son web**
- Estado: **RESUELTO para el alcance acordado el 2026-12-13.** La app tiene dashboard del tubo, compromisos, detalle, paso a `en_proceso` y cierre con evidencia; `assembleDebug` compila.
- Por alcance: `review`, tableros, metas y atenciones quedan en web.
- Impacto: el árbol del funcionario se demuestra en móvil; el del verificador se demuestra en web.
- Prioridad: P1.
- Requiere código: no para el alcance actual.

**C-17 · Referencias de requisitos inexistentes**
- Evidencia: `apps/tubo/views.py:507` dice “RF-053”, pero la RTM y la fuente declaran que RF-053 no existe.
- Evidencia: `docs/requirements/artefactos.md` usa CU-04 para “Configurar período”; la guía y `planning/eva3` usan CU-04 para “Gestionar compromisos”.
- Impacto: la defensa puede contradecirse.
- Corrección: retirar RF-053 o marcarlo como interno/EXTRA; en el nuevo árbol se usan IDs `UC-*` y se mapean a CU-01..CU-12.
- Prioridad: P1.
- Requiere código: no; documentación.

**C-18 · Documentación de estado actualizada parcialmente**
- Evidencia: `PLAN.md` aún conserva frases históricas como “la app no está hecha”, aunque el repositorio tiene módulos operativos y 216 pruebas (revisión 2026-12-13).
- Evidencia: `README.md` y `PLAN.md` ya apuntan a `docs/`; la migración de `documentacion/` se completó.
- Impacto: el lector externo puede confundirse con el estado real.
- Corrección: una sola fuente de estado; actualizar las frases históricas y las cifras al cierre de cada fase.
- Prioridad: P1.
- Requiere código: no; documentación.

## 3. Decisiones que necesito de ti

- ¿Apruebas agregar `COORDINADOR` a `validation.write` para que pueda aprobar evidencias, con la regla de que no valide lo propio?
- ¿Apruebas ocultar “Por verificar” a `delegado` y dejarlo solo como lectura de evidencias?
- ¿Apruebas agregar `sgr_records` de lectura a `VERIFICADOR` para que vea el contexto de la actividad?
- ¿Aceptas que `consulta` quede fuera de la demo y del árbol, pero se conserve en el código?
- ¿Revisamos si `catalogos.Meta` sigue en uso o se oculta del menú?
- ¿El flujo móvil SGR se implementa o la demo se declara web?
- ¿Quieres que aplique ahora los cambios de menú y permisos, con tests y actualización de documentación?

## 4. Orden de implementación propuesto

**Bloque 1 · Coherencia de permisos**
- Agregar coordinador a `validation.write` o decidir la alternativa.
- Ocultar “Por verificar” a roles sin escritura.
- Agregar lectura de `sgr_records` al verificador.
- Actualizar `MATRIZ` y pruebas.
- Verificar con `bash scripts/verificar.sh`.

**Bloque 2 · Navegación por rol**
- Reducir `menu.py` a cinco secciones.
- Mover mantenedores a “Administración”.
- Agregar la acción de escritura a cada ítem.
- Ocultar “Mi ficha” al delegado o renombrarla.
- Verificar que ningún enlace termine en 403.

**Bloque 3 · Datos y métricas**
- Unificar el conteo de “por verificar”.
- Acotar la tarjeta de aprobadas.
- Definir KPIs por rol.
- Probar con datos de la demo.

**Bloque 4 · Móvil**
- Implementar los cuatro casos críticos.
- O documentar la demo web y el alcance móvil.
- Probar el APK release con TLS válido.

**Bloque 5 · Documentación**
- Actualizar `docs/requirements/artefactos.md` con el nuevo árbol.
- Corregir RF-053 y la numeración de CU.
- Actualizar `PLAN.md`, `README.md` y enlaces.
- Agregar capturas y el guion de demo.

## 5. Pruebas de coherencia

- Un usuario por rol recorre su menú y no recibe 403 en ningún enlace.
- El coordinador aprueba una evidencia y no puede aprobar la propia.
- El delegado no ve “Por verificar” con botón.
- El verificador ve la cola con delegación asignada y la ve vacía sin delegación.
- El verificador abre el contexto de la actividad.
- El funcionario no ve el tablero de la delegación como “Mi tablero”.
- La tarjeta de evidencias coincide con la cola.
- El admin no ve “Mi ficha” ni “Mi tablero” como acciones principales.
- El menú de cada rol tiene cinco secciones o menos.
- Cada caso de uso del árbol tiene una pantalla y una prueba.

## 6. Lo que no se debe cambiar

- La regla “quien registra no valida”.
- El alcance por delegación en el servidor.
- El borrado lógico y la conservación de historia.
- La separación de capas del dominio SGR.
- La puerta `scripts/verificar.sh`.
- La galería `/ui/` como contrato visual.
- Los datos sintéticos y la privacidad.

## 7. Criterio de cierre

- Cero P0 de coherencia.
- Matriz, menú y árbol alineados.
- Cada rol tiene un hogar y una cola.
- Cada pantalla crítica tiene contrato y criterio de aceptación.
- La demo se puede hacer sin explicar por qué un botón no funciona.
- La documentación no se contradice con la RTM.

## 8. Correcciones aplicadas al 2026-12-13

- C-01: decisión cerrada; el coordinador no valida, solo supervisa la cola en lectura. La demo usa un verificador.
- C-02: “Por verificar” solo aparece con `validation` de escritura; el delegado ya no ve una cola sin acción.
- C-03/C-04: el verificador lee `sgr_records`; el seed debe asignarle delegación para que la cola no quede vacía.
- C-05: “Mi ficha” se oculta al delegado; “Mi tablero” se oculta al funcionario y se rotula “Tablero de la delegación”.
- C-06/C-07/C-08: el acotamiento de evidencias cubre registros y compromisos; las tarjetas del verificador se acotan.
- C-09: el tablero de compromisos filtra por responsable para el funcionario; puede ver el equipo con `?mios=0`.
- C-10: el bloque “Lo que te toca hoy” reemplaza el vacío sin salida.
- C-11: `consulta` queda fuera de la demo y así se declara.
- C-16: la app móvil agrega dashboard del tubo, conteos por estado y próximos compromisos; el cierre con evidencia ya existía.
- C-18: la migración documental está completa; los enlaces vivos apuntan a `docs/`.
- Shells por rol y cargo: el menú, el panel y la matriz usan las hojas y columnas del Excel del cliente; ver `05-shells-por-rol.md`.
- Pendiente: C-13 (copy parcial), C-17 (editor enriquecido). La verificación y los tableros móviles quedan fuera del alcance acordado.
