# SGR — Especificación funcional de la aplicación web

Sistema de Gestión de Resultados (SGR) para las Delegaciones Municipales de La Serena.
Documento de referencia para **comparar la funcionalidad que la aplicación debe tener contra lo implementado**.

**Fuentes y etiquetas usadas en la columna "Fuente":**

| Etiqueta | Fuente |
|---|---|
| G | Guía de proyecto SGR (requisitos RF/RNF/RN y criterios de aceptación originales) |
| D | Descriptor de funciones de los cargos de las Delegaciones 2026 (número = función del cargo) |
| C1–C10 | Correo "Matriz SGR 4to semestre; puntos a considerar" (reglas 1 a 10) |
| X | Planilla Excel "MATRIZ SGR TRIMESTRE 2026" (la hoja se indica entre paréntesis) |
| J | Base de datos de JJVV y organizaciones (sin verificar) |
| (inf.) | Inferido de la planilla; confirmar con el cliente |

**Prioridad propuesta:** P1 = mínimo para operar y puntuar; P2 = amplía control y operación; P3 = analítico, puede ir después.

**Cómo debe reportar un agente al comparar:** para cada ID (RF, RN, RNF, CA) indicar `IMPLEMENTADO`, `PARCIAL`, `FALTA` o `N/A`, con la evidencia concreta (archivo, ruta, endpoint o test). Los puntos de la sección 12 son decisiones abiertas: no marcarlos como defecto, sino como pendiente de definición.

---

## 1. Objetivo y alcance

Aplicación web responsiva que centraliza el registro, la verificación y la medición de la gestión de funcionarios y delegaciones, con persistencia en base de datos, reglas de negocio configurables y control de acceso.

**Dentro del alcance:** administración (delegaciones, usuarios, cargos, catálogos, períodos, metas, ponderadores), registro de actividades con evidencia y validación, agenda colectiva (tubo de trabajo), casos sociales, tubo de cartas, felicitaciones y reclamos, ausencias, cálculo de avance/cumplimiento/semáforo, tableros, informes, auditoría, y registro de organizaciones comunitarias.

**Fuera del alcance:** presupuesto, contabilidad o remuneraciones; evaluación formal de desempeño o decisiones de RR.HH. (el sistema informa, no decide); atención ciudadana multicanal, firma electrónica o tramitación documental integral; integraciones con otros sistemas municipales no identificadas; gestión de compras (ver 4).

---

## 2. Roles del sistema

El acceso se limita a lo necesario para la función, la delegación y el nivel de responsabilidad. Los permisos se validan siempre en el servidor.

| Rol | Puede |
|---|---|
| Administrador | Configurar delegaciones, usuarios, cargos, catálogos, períodos, metas, ponderadores, umbrales, permisos y reglas de alerta. |
| Coordinador del sistema (Coordinación/Gestión de Delegaciones) | Ver todas las delegaciones, revisar indicadores, crear y cerrar períodos, definir metas, revisar banderas de ingresos sospechosos, generar informes. |
| Delegado / jefatura | Ver su delegación, asignar y reasignar compromisos, **ingresar ausencias y felicitaciones** (C8, C9), ver tableros individuales y de equipo. |
| Funcionario | Registrar sus actividades, compromisos, casos y evidencias; ver su propio tablero. |
| Verificador | Aprobar, rechazar o pedir corrección de evidencias, dejando observación. |
| Consulta | Ver tableros e informes de su ámbito sin modificar datos operativos. |

Un usuario puede tener varios roles. Un funcionario no puede modificar datos de otra delegación salvo autorización explícita de rol y ámbito.

---

## 3. Delegaciones y territorios (inferido)

- La columna "TERRIT. DELEG." de la base JJVV usa estos valores: **CIAS (Las Compañías), CENTRO, PAMPA, RURAL, ANTENA, AV DEL MAR** (J). Las pestañas de la solución actual mencionan RURAL (G). Confirmar la lista oficial.
- Dentro de una delegación existen **territorios o sectores** usados en el tubo de trabajo (ejemplos en Compañías: Latorre, Toqui, Zorrilla, Rukalaf, Selección) (X, TUBO COMPAÑIAS). El modelo debe permitir Delegación → Territorio.

---

## 4. Cargos, qué se mide y qué funciones requieren software

Cada cargo tiene ítems medidos con meta trimestral y ponderador (X). Metas y ponderadores **varían entre personas del mismo cargo** (por ejemplo, Gestor Social 2 y 3 tienen ponderador 0,25 en atención y 0,20 en informe; los otros gestores lo tienen al revés), por lo que se configuran por cargo y se pueden sobrescribir por funcionario.

### 4.1 Cargos con ítems medidos

| Cargo (hoja) | Ítem | Ponderador | Meta trimestre |
|---|---|---|---|
| **Apoyo Administrativo** (AP ADM.) | Atención de usuario teléfono y presencial | 0,20 | 240 |
| | Llamadas preventivas a usuarios | 0,30 | 90 |
| | Informe de inventarios | 0,25 | 1 |
| | Informe a Comunicaciones | 0,20 | 12 |
| | Emergencia | 0,05 | variable |
| **Territorial Organizaciones Comunitarias** (T OC 1 a 4) | Atención de usuario teléfono y presencial | 0,15 | 60 |
| | Visitas, reuniones con organizaciones | 0,15 | 24 |
| | Conformación de organizaciones (directivas definitivas) | 0,25 | 1 (10 en T OC 3) |
| | Gestión de talleres y actividades | 0,15 | 6 |
| | Emergencia | 0,05 | variable |
| | Soluciones al ingreso al tubo | 0,25 | 0,8 |
| **Gestor Social** (G SOC 1 a 5) | Atención social a usuario presencial | 0,20–0,25 | 90 |
| | Visita terreno | 0,20 | 12 |
| | Entrega informe | 0,20–0,25 | 40 |
| | Entrega beneficio | 0,20 | 8 (15 en SOC 5) |
| | Emergencia | 0,05 | variable |
| | Soluciones de ingresos al tubo | 0,10 | 0,8 |
| **Planificación y Gestión** (PLAN y CON) | Reunión semanal con el equipo | 0,15 | 12 |
| | Solución de problemas a usuarios particulares | 0,30 | 8 |
| | Emergencia | 0,05 | variable |
| | Soluciones de ingresos al tubo | 0,35 | 0,8 |
| **Coordinador de Servicios Comunitarios** (COOR DISERCO) | Informes de personal (para sueldo) | 0,10 | 3 |
| | Informe de trabajo (semanal) | 0,10 | 12 |
| | Operativo delegación | 0,15 | 24 |
| | Operativo DISERCO | 0,10 | 12 |
| | Talleres | 0,10 | 12 |
| | Terreno | 0,10 | 24 |
| | Atención requerimiento usuario | 0,15 | 24 |
| | Emergencia | 0,05 | variable |
| | Soluciones de ingresos al tubo | 0,15 | 0,8 |
| **Gestor de Seguridad** (GES SEG) — solo existe en la planilla, no en el descriptor | Formación de comités de seguridad | 0,20 | 36 |
| | Levantamiento de incivilidades | 0,20 | 40 |
| | Gestión de mediación | 0,10 | 50 |
| | Recuperación de espacios públicos | 0,10 | 50 |
| | Infracciones varias | 0,15 | 45 |
| | Salidas a terreno | 0,10 | 45 |
| | Soluciones de ingresos al tubo | 0,15 | 0,8 |

Todas las hojas indican "Cumplimiento mínimo 80 %". Cada hoja incluye además **Felicitaciones** (+0,10 cada una, máximo 3) y **Reclamos** (−0,20 o −0,30 según cargo). Las tablas anteriores son datos iniciales de configuración, no valores fijos en el código.

### 4.2 Funciones del descriptor que requieren soporte del sistema

| Cargo | Soporte requerido | Funciones sin software (no implementar) |
|---|---|---|
| **Delegado** (sin hoja de metas; no se puntúa) | Tableros de su delegación (D1, D5, D6); registro de visitas a JJVV y organizaciones (D4); asignar compromisos al equipo (D9); registrar mesas de trabajo como actividad o compromiso (D10); informes para la autoridad (D1); ingresar ausencias y felicitaciones (C8, C9); reasignar compromisos de ausentes. | Representar a la autoridad, relaciones con direcciones, difusión de programas, funciones que encomiende el alcalde (D2, D3, D7, D8, D11). |
| **Gestor Social** | Caso social: recepción, evaluación, diagnóstico, intervención, seguimiento, derivación y visitas en terreno; acciones comunitarias (diagnóstico, programas, organización); informes y estadísticas; coordinación con otros servicios; gestión de recursos. | Capacitación, reuniones y comités, apoyo general a la gestión. |
| **Apoyo Administrativo** | Agenda del delegado (D1); registro de atenciones SGR con llamada preventiva posterior (D5); inventario trimestral (D6); registro de solicitudes entrantes por correo al alias, carta u oficina de partes (D8); envío de agenda a Comunicaciones (D10). | Transporte, auxiliares y aseo, atención presencial en sí, entrega de materiales. Confirmar si transporte y entrega de materiales se registran (D2, D7). |
| **Organizaciones Comunitarias** | Registro de organizaciones (OROC): creación, vigencia y cierre de inactivas (D2); levantamiento de necesidades con visitas (D4); convocatorias a actividades (D5); articulación con áreas municipales (D6); talleres y actividades (D7). | Asesoría y capacitación en sí (se registran como actividad). |
| **Planificación y Gestión** | Derivar y consolidar informes pedidos por la jefatura (D1); registros para diagnóstico de necesidades (D2); informe de fortalezas y debilidades por colaborador sobre la matriz (D4); reunión semanal (D11); control del llenado de la matriz (D10). | Representación, coordinación interna informal. |
| **Coordinador de Servicios Comunitarios** | Operativos de limpieza y desmalezado; talleres de educación ambiental; cuadrillas de empleabilidad y emergencia con informes periódicos (D5, D8); seguimiento de denuncias ciudadanas (D7); atención en terreno (D2). | Enlace informal con juntas y direcciones. |
| **Gestor de Compras y Proyectos** | Ninguno confirmado: no tiene hoja de metas y el proceso de compras municipal usa otras unidades. Confirmar con el cliente antes de construir. | Todo el proceso de compras. |

---

## 5. Modelo de datos mínimo

| Entidad | Campos clave |
|---|---|
| Delegación | id, nombre único, estado (activa/inactiva), responsables, ámbito |
| Territorio | id, nombre, delegación |
| Funcionario | id institucional, nombre, correo, cargo, delegación, roles, estado |
| Cargo | id, nombre, prefijo de código de área (observados: SOC, COM, COS, PYG, SEG), estado |
| Ítem de medición | id, nombre, cargo, unidad, tipo de cálculo (conteo, razón/porcentaje, documento, automático), estado |
| Período | id, nombre, inicio, término, estado (abierto/cerrado/reabierto), umbral mínimo, tope por ítem, tope total, umbrales de semáforo, versión |
| Meta y ponderador | período, cargo, funcionario (opcional, sobrescribe al cargo), ítem, meta, ponderador, vigente desde, versión |
| Actividad | id, código único de evidencia, funcionario, fecha de la actividad, fecha-hora de ingreso, descripción (actividad/solicitud/problema), acción, contacto (nombre, teléfono), tipo de solicitante, ítem, tipo y subtipo de atención, unidad (cantidad, por defecto 1), etapa (preparatoria/ejecutada), indicador de ingreso a agenda, compromiso asociado, organización asociada, estado, puntúa (sí/no) y motivo si no puntúa |
| Evidencia | id, código, actividad, archivo o vínculo, autor, fecha, metadatos (tipo, tamaño, huella), estado de revisión |
| Validación | id, evidencia o actividad, verificador, decisión (aprobada/rechazada/corrección), fecha, observación, versión |
| Caso social | id, persona atendida (nombre, RUT, teléfono), tipo y subtipo de atención, requiere visita, hasta 3 gestiones (cada una con tipo, fecha, fechas de visita programada/realizada, entrega de informe, entrega de beneficio, observaciones), devoluciones de informe 1 a 3 |
| Compromiso (tubo) | n°, fecha de solicitud, descripción, interno/externo, solicitante, territorio, responsable, fecha comprometida, área o persona de apoyo, avance y observaciones, estado, actividad origen |
| Historial de estado | compromiso, estado anterior, estado nuevo, autor, fecha, observación |
| Carta (tubo de cartas) | fecha, n° correlativo, destinatario (Alcaldesa/Delegado), remitente, contacto, tema, fecha de la actividad, encargado de seguimiento, estado, pronunciamiento, derivada a, observación, estatus |
| Ausencia | funcionario, tipo (licencia, vacaciones, emergencia, compensatorio/administrativo), desde, hasta, registrada por (delegado) |
| Felicitación | fecha, usuario (nombre, contacto, ubicación), situación, funcionario involucrado, medio, respaldo adjunto, informada por (delegado), puntaje |
| Reclamo | fecha, usuario, contacto, ubicación, situación, funcionario involucrado, medio escrito, informado a, puntaje |
| Indicador calculado | funcionario, período, ítem, avance, cumplimiento, ponderado, ajustes, semáforo, fecha de cálculo |
| Organización | ver sección 9 |
| Catálogo de atención | tipo de atención, subatención, forma |
| Alerta | motivo, responsable, fecha, enlace al elemento, estado (activa/revisada) |
| Comentario | registro referenciado, autor, fecha, texto |
| Auditoría | usuario, evento, fecha, origen, entidad, id, valor anterior, valor nuevo |

---

## 6. Requisitos funcionales

### 6.1 Configuración organizacional y de medición

| ID | Requerimiento | Criterio de aceptación | Prior. | Fuente |
|---|---|---|---|---|
| RF-001 | Crear, modificar, activar y desactivar delegaciones. | Una delegación con nombre único queda disponible de inmediato en filtros y asignaciones; desactivar no borra historia. | P1 | G |
| RF-002 | Administrar usuarios con estado, cargo, delegación y uno o más roles. | Al asignar delegación y rol, el acceso refleja el ámbito otorgado. | P1 | G |
| RF-003 | Asociar a cada cargo sus funciones e ítems de medición. | Al elegir un cargo se cargan solo sus ítems vigentes. | P1 | G, X |
| RF-004 | Mantener catálogos: tipos de actividad, servicio, atención y subatención por área. | Los cambios no alteran registros históricos; un elemento desactivado no se elige en registros nuevos y se conserva en los antiguos; nombre o código único por catálogo. | P1 | G |
| RF-005 | Configurar períodos: inicio, término, estado, días computables. | Rechaza término anterior al inicio; el período calcula sus días. No se fija 90 o 91 días en el código. | P1 | G |
| RF-006 | Configurar ponderadores por ítem, cargo y período, con sobrescritura por funcionario. | Solo guarda si la suma aplicable cumple RN-001 (o la excepción configurada). | P1 | G, X |
| RF-007 | Configurar metas por ítem, umbral mínimo, topes y reglas del semáforo, con sobrescritura por funcionario. | El cambio queda versionado y rige desde el período seleccionado. | P1 | G, X |
| RF-038 | Versionar parámetros: metas, ponderadores, catálogos y reglas. | Un cambio no modifica resultados de períodos cerrados. | P1 | G |

### 6.2 Registro personal, evidencias y reglas de ingreso

| ID | Requerimiento | Criterio de aceptación | Prior. | Fuente |
|---|---|---|---|---|
| RF-008 | Ficha personal: funcionario, cargo, delegación, ítems, metas, avance y cumplimiento ponderado. | Muestra el período vigente y permite ver períodos anteriores. | P1 | G |
| RF-009 | Registrar actividades: fecha, actividad/solicitud/problema, acción, contacto, teléfono, ítem, unidad y relación con la agenda. | Guarda el registro válido y muestra confirmación e identificador. | P1 | G, X |
| RF-010 | Validar campos: obligatoriedad, formatos, coherencia de fechas, teléfonos, ítems y estados. | Un registro inválido no se guarda e indica el campo a corregir. | P1 | G |
| RF-011 | Generar código único de evidencia por actividad. | Dos actividades nunca comparten código y el código es inmutable. La planilla usa prefijo de área + mes + día + correlativo (ejemplo `COM1761`); el formato exacto es libre mientras sea único. | P1 | G, X |
| RF-012 | Adjuntar o referenciar fotografías y archivos permitidos mediante el código. | La evidencia se ve desde la actividad y conserva fecha y autor de carga; archivos fuera de formato o tamaño se rechazan con motivo. | P1 | G |
| RF-013 | Validar evidencia: aprobar, rechazar o pedir corrección con observación. | Queda registrado verificador, fecha, resultado y comentario. | P1 | G |
| RF-014 | Solo las actividades que cumplen la condición de validación suman al avance. | Una evidencia rechazada no suma; al aprobarla se recalcula. | P1 | G |
| RF-039 | Registrar el **tipo de solicitante** (usuario externo o delegado). | Si el solicitante es el delegado, el registro se guarda como "otra gestión" sin puntaje. | P1 | C1 |
| RF-040 | Exigir **nombre y teléfono del usuario** para puntuar. | Un registro sin ambos se guarda pero queda con puntaje 0 y motivo visible. | P1 | C2 |
| RF-041 | Limitar los ingresos a **7 por día** por funcionario. | El octavo ingreso del día se rechaza con mensaje claro (ver D-06 para la forma de contar). | P1 | C3 |
| RF-042 | **Cierre semanal**: la semana va de lunes a viernes y se cierra el lunes siguiente. | Las actividades de la semana S solo se pueden ingresar o editar hasta el fin del lunes siguiente; desde el martes se bloquea y se informa el motivo. | P1 | C4 |
| RF-043 | Distinguir **etapa preparatoria** (correos, coordinaciones, invitaciones, gestiones internas) de **etapa ejecutada** (la acción realizada). | Solo la etapa ejecutada puntúa. Ejemplo: coordinar un taller no puntúa; realizar el taller puntúa 1. La preparación se registra en la agenda (RF-016). | P1 | C5, X |
| RF-044 | Señalar ingresos sospechosos de ser solo para sumar puntaje (por ejemplo 7 por día todos los días, textos repetidos, ráfagas). | El coordinador ve una lista de banderas con el detalle; la bandera no anula el puntaje por sí sola. | P2 | C6 |
| RF-045 | Mostrar ítems con bajo puntaje y ítems que ya alcanzaron el tope. | El tablero personal destaca los ítems más bajos y marca los que llegaron al tope. | P1 | C7 |
| RF-050 | Cola de **llamadas preventivas**: cada atención registrada genera una llamada pendiente. | La llamada se cierra al ejecutarse y suma al ítem "Llamadas preventivas". | P1 | D (Apoyo 5), X |
| RF-015 | Caso social con hasta **tres gestiones** para la misma persona, con tipos y fechas distintas. | El caso muestra la secuencia completa sin duplicar la identificación del usuario. | P2 | G, X |
| RF-051 | Campos del caso social: tipo y subtipo de atención (catálogo 8.1), RUT, teléfono, requiere visita, fecha programada y fecha de visita, fecha de entrega de informe y de beneficio. | Calcula y muestra las diferencias de días entre hitos y las compara con los plazos objetivo (RN-017). | P2 | X (G SOC 1) |
| RF-052 | Reingresos de informe: registrar devoluciones 1 a 3 de un informe. | El puntaje del informe depende del número de devoluciones (RN-018). | P2 | X (G SOC) (inf.) |

### 6.3 Agenda colectiva (tubo de trabajo) y cartas

| ID | Requerimiento | Criterio de aceptación | Prior. | Fuente |
|---|---|---|---|---|
| RF-016 | Crear compromisos futuros a partir de solicitudes o actividades, internas o externas. | Queda visible para los actores autorizados de la delegación, agrupado u ordenado por fecha. | P1 | G, X |
| RF-017 | Cada compromiso incluye solicitante, territorio, responsable, área de apoyo y fecha comprometida. | No guarda sin responsable ni fecha. | P1 | G, X |
| RF-018 | Estados: Ingresado, Pendiente, En proceso, Realizado, con transiciones controladas. | Cada cambio conserva estado anterior, nuevo, autor, fecha y observación. | P1 | G, X |
| RF-019 | Detectar compromisos próximos a vencer, vencidos y realizados fuera de plazo. | Un compromiso vencido sin cierre aparece destacado en agenda y resumen. | P1 | G |
| RF-020 | El cierre de un compromiso validado alimenta el ítem correspondiente. | Actualiza el ítem una sola vez. | P1 | G |
| RF-021 | Resumen colectivo: compromisos por funcionario y estado, % realizado y pendiente. | Los totales coinciden con el detalle filtrado del mismo período. | P1 | G, X |
| RF-053 | Reasignar compromisos de funcionarios ausentes. | Conserva responsable anterior, nuevo, autor, fecha y motivo; solo el delegado o rol autorizado puede hacerlo. | P2 | G (HU-15) |
| RF-054 | **Tubo de cartas**: seguimiento de correspondencia con los campos de la entidad Carta. Estatus: En proceso, Aprobada, Finalizada, No aplica. | Registrar, derivar, cambiar estatus y ver totales por estatus. | P2 | D (Apoyo 8), X (CARTAS) |
| RF-055 | Agenda personal del delegado (calendario) y envío de la agenda a Comunicaciones. | El apoyo administrativo ve la agenda del delegado y puede exportar la agenda de una semana. | P2 | D (Apoyo 1, 10), G (inf.) |

### 6.4 Ajustes, ausencias y cálculos

| ID | Requerimiento | Criterio de aceptación | Prior. | Fuente |
|---|---|---|---|---|
| RF-022 | Calcular avance actual: unidades de actividades válidas por ítem, funcionario, delegación y período. | Cambia automáticamente al validar o anular un registro. | P1 | G |
| RF-023 | Calcular % de cumplimiento = avance / meta. | Para meta mayor que cero. | P1 | G |
| RF-024 | Calcular cumplimiento ponderado respetando los topes (RN-005, RN-006). | La suma por ítem coincide con el total personal. | P1 | G |
| RF-025 | Ajustes parametrizables con motivo, valor, responsable y efecto. | Felicitaciones y reclamos se aplican según RF-046 y RF-047. | P1 | G, X |
| RF-046 | **Felicitaciones**: solo el delegado las ingresa, con respaldo adjunto y medio (correo al delegado, WhatsApp al delegado o libro de observaciones de la oficina). Valen +0,10 cada una, máximo 3 por período. | Se rechaza el ingreso hecho por un funcionario, sin respaldo, o cuyo origen sea un mensaje del usuario directo al funcionario. | P1 | C8, X (RECLAMOS) |
| RF-047 | **Reclamos**: solo por escrito (WhatsApp, correo o libro), por mala atención del funcionario. Valor parametrizable por cargo (−0,20 o −0,30). | Se aplica el valor al total del funcionario. Si hay reclamos en más de 2 trimestres seguidos se genera alerta para informar a RR.HH. | P1 | X (RECLAMOS) |
| RF-048 | **Ausencias**: el delegado registra licencias, vacaciones, emergencias y días compensatorios/administrativos por funcionario y rango de fechas. | Se descuentan de los días computables del funcionario y se recalculan la meta esperada al día y el semáforo. | P1 | C9, X (SEMAFORO) |
| RF-026 | Calcular meta esperada al día. | Cambia con la fecha del sistema y las ausencias (RN-008). | P1 | G, X |
| RF-027 | Semáforo verde, ámbar, rojo con umbrales configurables. | El color se actualiza al cambiar avance, fecha o umbrales. | P1 | G, X |
| RF-028 | Tablero personal: metas, avance, cumplimiento, ponderación, evidencias y compromisos. | Filtra por período y permite ir al detalle origen del indicador. | P1 | G |
| RF-029 | Tablero de delegación: responsables, avance, semáforo, meta esperada, promedio y resultado global. | El total de la delegación sale de los registros de sus funcionarios. | P1 | G, X |
| RF-049 | Vista de **equipo**: puntaje conjunto de la delegación junto al individual. | Muestra el promedio de la delegación y el total del equipo para el mismo período y reglas. | P1 | C10, X (SEMAFORO) |
| RF-030 | Actividad reciente: fecha del último ingreso, días sin ingreso, cantidad de registros y promedio diario por funcionario. | Se recalcula al registrar una actividad válida. | P2 | G, X (RESUMEN) |
| RF-031 | Vista global por cargos: cargos, funcionarios, metas y cifras logradas. | Permite ir del resumen al detalle de un cargo o funcionario. | P2 | G |

### 6.5 Consulta, colaboración, trazabilidad y alertas

| ID | Requerimiento | Criterio de aceptación | Prior. | Fuente |
|---|---|---|---|---|
| RF-032 | Buscar y filtrar por delegación, área, funcionario, cargo, período, ítem, estado y rango de fechas. | El resultado contiene solo coincidencias y solo registros autorizados; el detalle conserva los filtros. | P1 | G |
| RF-033 | Generar y exportar informes. | La exportación conserva filtros, fecha de generación y encabezados; el contenido respeta el ámbito del usuario. | P1 | G |
| RF-034 | Trabajo simultáneo de varias delegaciones. | Dos usuarios guardan registros distintos a la vez y ambos permanecen íntegros; un conflicto sobre el mismo registro se detecta y se informa antes de sobrescribir. | P1 | G |
| RF-035 | Comentarios asociados a registros. | Conserva autor, fecha y referencia, en orden cronológico. | P2 | G |
| RF-036 | Trazabilidad de altas, modificaciones, validaciones, cambios de estado y ajustes de parámetros. | Un usuario autorizado ve quién cambió qué y cuándo; el historial no se puede editar ni borrar. | P1 | G |
| RF-037 | Alertas por vencimientos, evidencias pendientes, ausencia de registros, avance bajo el umbral y reclamos repetidos. | Cada alerta tiene motivo, responsable, fecha y enlace; se puede marcar como revisada sin borrar el evento; destinatarios y umbrales son configurables y auditados. | P2 | G, X |

### 6.6 Organizaciones comunitarias

| ID | Requerimiento | Criterio de aceptación | Prior. | Fuente |
|---|---|---|---|---|
| RF-056 | Catálogo de organizaciones con los campos de la sección 9. | Crear, editar, buscar y filtrar por delegación, tipo, estado y nombre. | P1 | J, D (OOCC 2) |
| RF-057 | Importar la base de JJVV con informe de calidad de datos. | Importa 2.709 filas, y reporta duplicados, territorios vacíos o fuera de lista y datos no numéricos sin perder registros (sección 9.2). | P1 | J |
| RF-058 | Cambiar estado de una organización: vigente, inactiva, cerrada. | Se conserva historial; solo el rol autorizado puede cerrar. | P2 | D (OOCC 2) |
| RF-059 | Vincular visitas, reuniones, talleres, actividades y la conformación de directivas a una organización. | Desde una organización se ven sus actividades; las visitas alimentan el ítem "Visitas, reuniones con organizaciones". | P1 | D (Delegado 4, OOCC 4, 7), X |
| RF-060 | Alertar organizaciones sin visita en un tiempo configurable. | Lista las organizaciones del territorio sin visita en el umbral. | P3 | D (Delegado 4) (inf.) |

---

## 7. Reglas de negocio y cálculos

| ID | Regla | Fuente |
|---|---|---|
| RN-001 | La suma de ponderadores de un cargo y período es 100 %, salvo excepción configurada (en la planilla, Planificación y Gestión suma 85 %). | G, X |
| RN-002 | Los ítems cuantitativos tienen meta mayor que cero. Los ítems porcentuales declaran su fórmula. | G |
| RN-003 | Avance actual = suma de las unidades de actividades válidas del ítem en el período. | G |
| RN-004 | % de cumplimiento = avance / meta. | G, X |
| RN-005 | Cumplimiento ponderado del ítem = ponderador × % de cumplimiento (después de aplicar el tope por ítem). | G, X |
| RN-006 | Topes configurables: **tope por ítem** (correo: 120 %) y **tope total por persona** (guía y hoja de reclamos: 150 %). Pasado el tope, más gestiones no suben el puntaje. Ver D-01. | C7, G, X |
| RN-007 | Total del funcionario = Σ ponderado de ítems + 0,10 × min(felicitaciones, 3) − valor del reclamo × cantidad de reclamos. Mínimo esperado: 80 % (configurable). | X |
| RN-008 | Meta esperada al día = días computables transcurridos / días computables totales del período. Días computables transcurridos = días desde el inicio hasta hoy menos ausencias del funcionario (licencias, vacaciones, emergencias, compensatorios). Ver D-02. | G, X (SEMAFORO), C9 |
| RN-009 | Semáforo: verde si avance ≥ meta esperada; ámbar si avance ≥ 60 % de la meta esperada y menor que ella; rojo si avance < 60 %. Umbrales configurables. | G, X |
| RN-010 | Solo una validación aprobada otorga el punto. Una evidencia rechazada o anulada no cuenta. | G |
| RN-011 | Los códigos de evidencia son únicos e inmutables. | G |
| RN-012 | Una atención social registra hasta tres gestiones para la misma persona, con fechas y resultados por etapa. | G |
| RN-013 | Un período cerrado no se modifica salvo reapertura autorizada y auditada. | G |
| RN-014 | Una actividad cuyo solicitante es el delegado no puntúa (otra gestión). | C1 |
| RN-015 | Una actividad sin nombre y teléfono del usuario no puntúa. | C2 |
| RN-016 | Máximo 7 ingresos por día por funcionario; el cierre semanal es el lunes siguiente a la semana (lunes a viernes). | C3, C4 |
| RN-017 | Plazos objetivo del caso social (días entre hitos): ingreso → visita programada hasta 10; visita programada → visita realizada sin diferencia; visita → entrega de informe hasta 4; informe → entrega de beneficio hasta 4; ingreso → entrega de beneficio hasta 20. | X (G SOC 1) (inf.) |
| RN-018 | Valor de un informe: 1,0 si se aprueba de primera; 0,20 tras la primera devolución; 0,05 tras la segunda. | X (G SOC 1) (inf.) |
| RN-019 | "Soluciones de ingresos al tubo" = proporción de solicitudes del tubo en estado Realizado; meta 0,8. Se complementa con "pendientes en tubo menor a 10 %". | X (inf.) |
| RN-020 | Los reclamos no pueden superar 2 trimestres seguidos; si ocurre se informa a RR.HH. | X (RECLAMOS) |
| RN-021 | Una felicitación solo vale si viene de un usuario al delegado o a la delegación con respaldo formal, informada por el delegado. | C8 |
| RN-022 | Los pasos previos a una tarea no puntúan; puntúa la ejecución. | C5 |

### 7.1 Casos de prueba numéricos (tomados de la planilla)

**Gestor Social 3, sin topes (así lo calcula hoy la planilla):**

| Ítem | Avance / meta | Cumplimiento | Ponderador | Aporte |
|---|---|---|---|---|
| Atención social | 28 / 90 | 0,311 | 0,25 | 0,0778 |
| Visita terreno | 4 / 12 | 0,333 | 0,20 | 0,0667 |
| Entrega informe | 0 / 40 | 0 | 0,20 | 0 |
| Entrega beneficio | 110 / 8 | 13,75 | 0,20 | 2,75 |
| Emergencia | 10 / 10 | 1 | 0,05 | 0,05 |
| Soluciones de ingresos | 0 / 0,8 | 0 | 0,10 | 0 |
| **Total** | | | | **2,944** |

Con tope por ítem de 150 % el aporte de "Entrega beneficio" sería 0,30 y el total 0,494. Con tope de 120 % sería 0,24 y el total 0,434. La aplicación debe dar estos resultados según el parámetro.

**Reclamo:** Gestor de Seguridad: ponderado 0,2222 + 1 reclamo × (−0,30) = **−0,0778**.

**Felicitaciones:** 2 felicitaciones × 0,10 = **+0,20**.

**Semáforo (hoja SEMAFORO, período 2026-07-01 a 2026-09-30, fecha 2026-10-27):** días totales 91; días desde el inicio 118 menos 10 de emergencia = 108; meta al día = 108 / 91 = 1,187; 60 % de eso = 0,712.
- Avance 2,944 → verde. Avance 0,931 → ámbar. Avance 0,709 → rojo.
- Si la meta esperada se topa en 100 % (la guía lo pide), 0,709 pasaría de rojo a ámbar. Ver D-02.

---

## 8. Catálogos iniciales

### 8.1 Atención social (Gestor Social)

| Tipo de atención | Subatención | Forma |
|---|---|---|
| Informes sociales | Informe aporte económico | Dinero |
| Informes sociales | Informe aporte material | Material |
| Informes sociales | Informe institución | Documento |
| Gestión de subsidios | IPS | Documento |
| Gestión de subsidios | PGU | Aporte |
| Gestión de subsidios | SUF | Aporte |
| Gestión de subsidios | SAP | Aporte |
| Otras gestiones sociales | Otros | — |
| Derivaciones | — | — |

### 8.2 Otros catálogos

- **Estado de compromiso:** Ingresado, Pendiente, En proceso, Realizado.
- **Interno/Externo:** INT, EXT.
- **Estatus de carta:** En proceso, Aprobada, Finalizada, No aplica.
- **Destinatario de carta:** Alcaldesa, Delegado.
- **Medio de felicitación:** correo al delegado, WhatsApp al delegado, libro de observaciones.
- **Medio de reclamo:** WhatsApp, correo, libro.
- **Tipo de ausencia:** licencia, vacaciones, emergencia, compensatorio/administrativo.
- **Estado de actividad:** registrada, pendiente de validación, aprobada, rechazada, corrección solicitada, anulada.
- **Color de semáforo:** verde, ámbar, rojo.
- **Tipo de organización:** ver sección 9.

---

## 9. Registro de organizaciones comunitarias (JJVV y otras)

### 9.1 Campos

Base recibida: hoja única con 2.709 organizaciones (J).

| Campo | Notas |
|---|---|
| Nombre de la organización | Texto |
| Domicilio legal | Texto libre; puede venir vacío (≈14 % de los registros no tiene territorio asignado, ver 9.2) |
| Territorio de delegación | CIAS, CENTRO, PAMPA, RURAL, ANTENA, AV DEL MAR |
| Socios activos | Numérico |
| Fecha de constitución | Fecha |
| N° de registro de personalidad jurídica | Numérico |
| Fecha de inscripción en el registro | Fecha |
| N° de registro de directiva | Puede venir vacío en organizaciones recién constituidas |
| **Tipo** (nuevo) | La base no lo trae. Territorial (junta de vecinos) o funcional. |
| **Subtipo** (nuevo) | Adulto mayor; deportiva; centro de madres, cultural o juvenil; comité de vecinos, allegados o seguridad; otro. |
| **Estado** (nuevo) | Vigente, inactiva, cerrada. |
| **Verificación** (nuevo) | Sin verificar (valor inicial de todas las importadas), verificada. |

Marco legal citado: leyes 19.418 y 20.500. Las organizaciones funcionales agrupan personas por objetivo o función común sin depender del territorio exacto (J).

### 9.2 Calidad de datos que la importación debe reportar

- 22 filas con territorio vacío; 2 filas con el valor `ALFALFARES`, que no es una delegación de la lista; variante `CENTRO ` con espacio final (normalizar a `CENTRO`).
- 1 nombre duplicado y 1 N° de registro de personalidad jurídica duplicado.
- Algunas celdas de "Socios activos" no son numéricas.
- N° de registro de directiva vacío en ≈2 % de las filas (organizaciones recientes).

La importación no descarta filas: las marca para revisión.

---

## 10. Requisitos no funcionales (solo lo que afecta al código)

| ID | Requisito |
|---|---|
| RNF-001 | Respuesta de registro y consulta ≤ 2 s en condiciones normales; tableros consolidados ≤ 5 s. |
| RNF-002 | Concurrencia: sin pérdida, duplicación ni sobrescritura silenciosa (control optimista de versión). |
| RNF-003 | Autenticación individual. Contraseñas con hash seguro, sesiones protegidas, cierre de sesión; sin claves en texto plano. Recomendado: directorio institucional y MFA. |
| RNF-004 | Autorización en el servidor por rol, delegación, función y operación, con mínimo privilegio y segregación de funciones (quien registra no valida). Ocultar botones no reemplaza el control. |
| RNF-005 | Cifrado en tránsito; datos y evidencias protegidos en almacenamiento. |
| RNF-006 | Integridad: validar formatos, relaciones, duplicados y cambios concurrentes antes de confirmar; consultas parametrizadas o ORM seguro. |
| RNF-007 | Auditoría de eventos críticos (usuario, fecha, origen, acción, valor anterior y nuevo), protegida contra alteración por usuarios operativos. |
| RNF-008 | Privacidad: se manejan nombre, teléfono y RUT de ciudadanos; minimizar los datos, restringir su visualización, definir conservación y eliminación según la normativa chilena vigente (validar con la municipalidad antes de producción). |
| RNF-009 | Evidencias: formatos y tamaño máximo definidos, nombres de archivo generados por el sistema, sin ejecución ni exposición directa, metadatos guardados, antivirus si es posible, acceso por permiso. |
| RNF-010 | Interfaz con etiquetas claras, validación contextual, filtros consistentes, navegación por teclado, contraste suficiente y textos alternativos. |
| RNF-011 | Compatible con Chrome y Edge, en escritorio y móvil. |
| RNF-012 | Metas, ponderadores, estados, catálogos, umbrales y topes configurables sin cambiar código. |
| RNF-013 | Se pueden agregar delegaciones, cargos, ítems, períodos y usuarios sin rediseñar el modelo. |
| RNF-014 | Exportación estructurada y APIs controladas para integraciones futuras. |
| RNF-015 | Errores comprensibles que no revelan consultas, rutas, credenciales ni trazas; secretos en variables de entorno y fuera del control de versiones. |

Disponibilidad, respaldos y monitoreo son decisiones de operación y no se verifican en el código.

---

## 11. Criterios de aceptación integrales

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA-01 | Registro validado | Funcionario habilitado registra una actividad completa y un verificador aprueba su evidencia: el avance sube una vez y los tableros se actualizan. |
| CA-02 | Evidencia rechazada | Se conserva la observación y la actividad no suma hasta corregirse y aprobarse. |
| CA-03 | Compromiso vencido | Aparece destacado, mantiene historial y genera la alerta configurada. |
| CA-04 | Atención social | Un caso registra tres gestiones diferenciadas y se consulta la secuencia completa desde un solo caso. |
| CA-05 | Cálculo diario | Al cambiar la fecha o el avance, la meta acumulada y el semáforo se recalculan con las reglas vigentes. |
| CA-06 | Consolidación | Los totales del tablero de delegación coinciden con la suma de registros válidos del detalle con el mismo filtro. |
| CA-07 | Control de acceso | Un funcionario no modifica datos de otra delegación salvo rol y ámbito explícitos; el intento se deniega y se registra. |
| CA-08 | Concurrencia | Dos usuarios registran a la vez sin perder datos ni sobrescribir sin advertencia. |
| CA-09 | Historial | Cada modificación crítica se rastrea a usuario, fecha, valor anterior y nuevo. |
| CA-10 | Período cerrado | Un usuario operativo no altera un período cerrado; la reapertura requiere autorización y auditoría. |
| CA-11 | Solicitante delegado | Se guarda como "otra gestión" con puntaje 0. |
| CA-12 | Sin nombre o teléfono | Se guarda con puntaje 0 y motivo visible. |
| CA-13 | Límite diario | El octavo ingreso del día se rechaza. |
| CA-14 | Cierre semanal | Un ingreso para la semana anterior hecho desde el martes se rechaza; hasta el lunes se acepta. |
| CA-15 | Etapa preparatoria | Una gestión preparatoria no puntúa; la ejecución sí. |
| CA-16 | Tope | Con el ítem en el tope, más gestiones no cambian el puntaje. |
| CA-17 | Felicitación inválida | Una felicitación ingresada por un funcionario o sin respaldo se rechaza. |
| CA-18 | Ausencia | Al registrar una licencia, la meta esperada al día y el semáforo del funcionario se recalculan. |
| CA-19 | Reclamos repetidos | Reclamos en más de 2 trimestres seguidos generan la alerta a RR.HH. |
| CA-20 | Importación JJVV | Se importan las 2.709 filas y se entrega el informe de calidad de datos. |
| CA-21 | Caso de prueba numérico | Los cálculos de la sección 7.1 se reproducen exactamente con los datos de ejemplo. |

---

## 12. Decisiones abiertas y contradicciones entre fuentes

Cada punto debe quedar como parámetro configurable. Se indica la línea base propuesta para poder implementar sin bloquearse.

| ID | Tema | Qué dicen las fuentes | Línea base propuesta |
|---|---|---|---|
| D-01 | Tope de cumplimiento | Correo: 120 % por ítem. Guía y hoja RECLAMOS: 150 % por persona. La planilla no aplica topes (ítems con 287 % o 1.375 %). | Dos parámetros: `tope_item` = 120 %, `tope_total` = 150 %. Confirmar si ambos rigen. |
| D-02 | Meta esperada al día | La planilla usa días corridos (hoy − inicio) y no topa en 100 % (llega a 118,7 %). La guía pide no superar 100 %. El correo habla de semanas lunes a viernes. | Días corridos con ausencias descontadas, tope 100 %. Confirmar días corridos vs hábiles. |
| D-03 | Valor del reclamo | −0,20 (Gestor Social 1 y Coordinador de Servicios Comunitarios) o −0,30 (resto). | Parámetro por cargo. |
| D-04 | Suma de ponderadores | Planificación y Gestión suma 0,85. | Permitir excepción configurada; mostrar advertencia. |
| D-05 | Ítem "Emergencia" | Pondera 5 %; meta igual al avance (se acredita 100 %) o 0 cuando no hubo emergencia. Además hay "días de emergencia" que se descuentan en el semáforo. | Meta definida por funcionario y acreditada completa si la meta es mayor que 0; confirmar. |
| D-06 | Límite de 7 ingresos diarios | No está claro si se cuenta por fecha de ingreso o de actividad, ni si el exceso se rechaza o se guarda sin puntaje; tampoco el tratamiento de sábados y domingos. | Contar por funcionario y fecha de ingreso; rechazar el exceso. Confirmar. |
| D-07 | Cargos adicionales | La planilla trae Gestor de Seguridad; las pestañas de la guía mencionan SUP DISERCO y PROY COM sin metas; el descriptor define Gestor de Compras sin métricas. | Construir solo los cargos con hoja de metas; el resto, tras confirmar. |
| D-08 | Período vigente | La planilla es del 3er trimestre (jul–sep 2026). El correo llama a trabajar el cuarto trimestre. La hoja SALON tiene un bloque "IV Quarter" con errores `#REF!`. | Período configurable; crear el trimestre oct–dic 2026. |
| D-09 | Reingresos de informe | Los valores 1,0, 0,20 y 0,05 y "tiempos de respuesta" aparecen sin descripción. | Implementar RN-018 como parámetros; confirmar. |
| D-10 | Soluciones de ingresos al tubo | Meta 0,8 sin fórmula; existe otro indicador "pendientes en tubo menor a 10 %". | RN-019; confirmar fórmula. |
| D-11 | Evidencia obligatoria | La guía exige evidencia validada para puntuar; en la planilla la columna "imagen verificada" es casi siempre NO y puntúa igual. | Evidencia obligatoria solo en los ítems marcados como "requiere evidencia" (parámetro por ítem). |
| D-12 | Quién verifica | No se indica quién es el verificador. | Rol Verificador asignable por delegación; el funcionario no valida lo suyo. |
| D-13 | RUT del usuario | Se usa en casos sociales; no se pide en las demás hojas. | Obligatorio solo en caso social. Confirmar necesidad legal. |
| D-14 | Resumen vs semáforo | La hoja RESUMEN muestra meta al día 0,330 y todos en verde; SEMAFORO muestra 1,187 y colores mixtos. | Tomar RN-008 y RN-009 como la regla; el resumen debe leer del mismo cálculo. |
| D-15 | Mínimo 80 % | Se declara en cada hoja, sin efecto definido. | Solo se muestra y se usa en alertas, sin sanciones automáticas. |
| D-16 | Tipo de organización | La base JJVV no distingue juntas de vecinos de organizaciones funcionales. | Campo nuevo `tipo`/`subtipo` clasificado manualmente o por revisión asistida. |

---

## 13. Resumen de lo que se agregó respecto de la guía

- Reglas del correo (C1–C10) como validaciones y funciones: RF-039 a RF-049 y RN-014 a RN-016, RN-021, RN-022.
- Estructura real de metas por cargo, topes, felicitaciones y reclamos tomada de la planilla: sección 4.1, RF-046, RF-047, RN-007.
- Casos sociales con plazos y reingresos, llamadas preventivas, tubo de cartas, agenda y envío a Comunicaciones: RF-050 a RF-055, RN-017 a RN-019.
- Registro de organizaciones con la base JJVV: RF-056 a RF-060 y sección 9.
- Funciones del descriptor que sí requieren software separadas de las que no: sección 4.2.
- Se omitieron de la guía los entregables académicos, plan de sprints, criterios de evaluación del curso, estrategia de pruebas y requisitos de operación (disponibilidad, respaldos, monitoreo).
