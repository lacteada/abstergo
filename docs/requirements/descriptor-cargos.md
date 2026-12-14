# Descriptor de funciones para los cargos de las Delegaciones

Coordinación de Delegaciones — Dirección Administración Municipal — Departamento Delegaciones Municipales — Sección Coordinación de Delegaciones.

Versión año 2026. Directrices de atención al usuario según Decreto N° 3096 del 26 de noviembre de 2024 (protocolo interno de atención de usuarios/as de la Ilustre Municipalidad de La Serena).

Este documento es la fuente de los cargos que se siembran en `datos_nuevos/cargos.json` y de los permisos que define `MATRIZ_CARGO` en `apps/common/permisos.py`. El sistema guarda de cada cargo el nombre, la descripción corta, sus **funciones** (el detalle de este documento, campo `Cargo.funciones`) y sus permisos; las funciones descritas acá son la referencia viva.

> **Nota de implementación (2026-12-13):** el descriptor lista 7 cargos, pero `delegado` se modela como **rol**, no como cargo. El cargo homónimo se eliminó con la migración `sgr/0013`; el rol `delegado` conserva sus permisos. El resto del documento se conserva como fuente histórica de funciones.

---

## Introducción

Con el propósito de fortalecer la gestión de las Delegaciones Municipales de la comuna de La Serena, este documento de perfiles de cargo define de manera clara y precisa las responsabilidades, funciones y atribuciones asociadas a cada puesto de trabajo.

La correcta delimitación de los cargos permite establecer ámbitos de acción específicos para cada funcionario, evitando la duplicidad de funciones, la superposición de tareas y posibles interferencias entre los distintos roles. De esta manera, se promueve una gestión más eficiente, coordinada y orientada al cumplimiento de los objetivos institucionales.

Estos perfiles son además una herramienta de orientación para cada funcionario, que le permite conocer con exactitud las labores que debe desempeñar, las responsabilidades inherentes a su cargo y los estándares de desempeño esperados. Esto fortalece la autonomía, la responsabilidad individual y el trabajo colaborativo dentro de los equipos.

---

## Cargos

### DELEGADO

Funcionario representante directo de la alcaldía en los distintos sectores de su territorio. Su rol principal es actuar como puente entre el municipio y los sectores más alejados o poblados de la comuna, acercando la atención social, asesorando a los dirigentes en el territorio y gestionando soluciones locales (seguridad, limpieza, áreas verdes).

1. Informar a la autoridad comunal sobre situaciones que pudieran ocurrir en su territorio, para adoptar las medidas preventivas correspondientes.
2. Ser representante de la máxima autoridad comunal en su territorio, empoderándose de su cargo para enfrentar y solucionar las necesidades permanentes de los usuarios.
3. Responsable del buen funcionamiento del territorio, desde la parte interna administrativa al cumplimiento de las gestiones encomendadas a la Delegación.
4. Visitar periódicamente juntas de vecinos y organizaciones comunitarias, generando acompañamiento y apoyo.
5. Proponer y dar soluciones a las necesidades y problemas de los usuarios del sector, para potenciar y mejorar la gestión de los servicios municipales.
6. Poner en práctica y supervisar el cumplimiento de planes y políticas de desarrollo que beneficien a la comunidad, de acuerdo a lo dispuesto por la máxima autoridad comunal.
7. Mantener buena relación y comunicación con las distintas direcciones y/o departamentos del municipio, así como con las organizaciones públicas y sociales, para apoyar el buen funcionamiento de su equipo de trabajo.
8. Hacer difusión de los programas y actividades implementados por la Municipalidad.
9. Delegar trabajos solicitados por la comunidad a su equipo de trabajo, orientando y guiando el buen desempeño de las acciones.
10. Generar mesas de trabajo con distintos estamentos públicos y privados, siendo el puente para los usuarios que necesitan atención.
11. Ejecutar otras funciones que la ley señale, que le encomiende el alcalde o el Administrador Municipal en el ámbito de sus competencias.

### GESTOR SOCIAL

Responsable de desarrollar acciones comunitarias y atención de casos para promover el bienestar y la calidad de vida de los ciudadanos, especialmente de aquellos en situación de vulnerabilidad.

**I. Atención de casos**

1. Recepción y evaluación de casos.
2. Diagnóstico y planificación.
3. Intervención y seguimiento.
4. Derivación y articulación.
5. Visitas en terreno.

**II. Acciones comunitarias**

1. Diagnóstico comunitario.
2. Planificación y ejecución de programas.
3. Organización y participación comunitaria.
4. Articular con organizaciones de apoyo social.

**III. Acciones de coordinación y gestión**

1. Coordinación con otros servicios: coordinar con otros servicios y programas municipales para asegurar la atención integral de los ciudadanos.
2. Gestión de recursos: gestionar recursos para la atención de casos y la ejecución de programas comunitarios.
3. Informes y estadísticas: elaborar informes y estadísticas sobre la atención de casos y las acciones comunitarias realizadas.

**IV. Acciones de auto-mejora de desempeño**

1. Participación en reuniones y comités.
2. Capacitación y actualización.
3. Apoyo a la gestión municipal.

### APOYO ADMINISTRATIVO

Funcionario que brinda asistencia en tareas de gestión documental y atención ciudadana, garantizando el funcionamiento eficiente entre las distintas direcciones y departamentos; gestiona la agenda y logística de la delegación, la tramitación de expedientes y la administración de base de datos.

1. Llevar la agenda del delegado, coordinando los diferentes eventos y reuniones en los que debe participar, ordenando y centralizando la información.
2. Coordinador del transporte de la delegación.
3. Encargado(a) de los auxiliares, mantención y aseo.
4. Dar atención al público y derivar a las áreas correspondientes dentro de la delegación.
5. Generar un registro de atenciones (planilla SGR) para luego llamar preventivamente al usuario.
6. Generar inventario trimestral de la delegación.
7. Realizar la entrega de materiales a los funcionarios.
8. Retroalimentar para la gestión del delegado las solicitudes ingresadas por la comunidad (correos al alias, solicitudes por carta, en oficina y/o oficina de partes, etc.).
9. Informes mensuales del personal administrativo (se excluye empleabilidad), permisos, solicitudes y armado de carpetas para pago, envío de documentos digitales para transparencia.
10. Encargada de envío de agenda a Comunicaciones.
11. Temas varios en procesos administrativos para cumplir los objetivos planteados por la Delegación.

### ORGANIZACIONES COMUNITARIAS

Responsable del Registro de Organizaciones (OROC) y de facilitar la formación, legalización y asesoría de juntas de vecinos y agrupaciones funcionales bajo las leyes 19.418 y 20.500.

1. Potenciar integralmente el desarrollo de los territorios costeros en beneficio de la comunidad.
2. Creación de organizaciones nuevas, y mantener vigencia o cierre de organizaciones comunitarias inactivas.
3. Asesorar y capacitar en distintas temáticas y procedimientos de las organizaciones comunitarias en general.
4. Levantamiento de necesidades en cada territorio (visitas) en conjunto con los dirigentes de cada organización.
5. Encargado(a) de generar las convocatorias a las distintas actividades municipales que se realicen.
6. Articulador entre las organizaciones comunitarias y distintas áreas municipales para el cumplimiento de los requerimientos y necesidades de los usuarios.
7. Generar actividades y talleres a las organizaciones, manteniendo la motivación y aumentando la educación en temas municipales.
8. Temas varios en procesos administrativos para cumplir los objetivos planteados por la Delegación.

### GESTOR DE COMPRAS Y PROYECTOS

Responsable de tramitar los requerimientos de adquisiciones de bienes y/o servicios de las unidades municipales de su dirección ante las unidades intervinientes en el proceso (Unidad Revisora, Unidad Gestionadora y Unidad de Compra). En cada dirección municipal existen al menos dos gestores de compras, uno titular y uno suplente, designados por decreto alcaldicio.

1. Recopilar y confeccionar la Planificación Operativa Anual de su dirección, considerando los requerimientos de todas sus unidades.
2. Realizar control de gestión al cumplimiento del Plan Anual de Compras de su dirección, evaluando permanentemente las necesidades con el director respectivo, en directa relación con el correcto funcionamiento y operación de la dirección.
3. Revisar pliego de condiciones, marco de referencia y especificaciones técnicas cuando corresponda, dando su visto bueno para luego remitir a la Unidad Revisora junto con la solicitud y los documentos asociados.
4. Elaborar las solicitudes o el oficio interno ordinario de contrataciones de bienes y/o servicios de su dirección con la debida anticipación, de acuerdo a la planificación y a los requerimientos de las distintas unidades.
5. Incorporar en las solicitudes o el oficio interno ordinario la propuesta de designación de la Comisión Evaluadora o Evaluador, del Inspector Técnico de Contrato titular y subrogante, según corresponda.

### GESTION Y PLANIFICACION

Responsable de alinear los objetivos estratégicos de la organización con sus operaciones diarias. Diseña planes de acción, monitorea el rendimiento mediante indicadores clave y optimiza la toma de decisiones para garantizar el uso eficiente de los recursos.

1. Encargado de derivar y apoyar a cada área en la realización y entrega de los informes solicitados por la jefatura.
2. Apoya con registros al levantamiento y/o actualización del diagnóstico de las necesidades de la comunidad de su sector, así como listados de información estratégica para la toma de decisiones.
3. Encargado de mantener el buen funcionamiento de los procesos de la delegación, participando en acciones de coordinación interna del personal, derivando tareas del día a día y apoyando su cumplimiento.
4. Encargado de generar información al delegado referente al trabajo de la matriz SGR, indicando fortalezas y debilidades de cada colaborador y anticipándose a los resultados de la Delegación.
5. Informar oportunamente al delegado municipal sobre materias de interés del sector.
6. Coordinación con departamentos internos y/o el equipo de coordinación de las Delegaciones Municipales cuando la jefatura lo requiera.
7. Encargado de tomar acciones rápidas de solución a problemas derivados desde Gabinete.
8. Participar como representante de la delegación cuando el delegado lo solicite.
9. Coordinación con los diferentes departamentos municipales para la consecución de los objetivos.
10. Responsable del buen funcionamiento del llenado de la matriz SGR.
11. Encargado de gestionar la reunión semanal.
12. Temas varios en procesos administrativos para cumplir los objetivos planteados por la Delegación.

### COORDINADOR DE SERVICIOS COMUNITARIOS

Planifica, coordina y ejecuta iniciativas y programas destinados a fortalecer el desarrollo de acciones de aseo, ornato y medio ambiente en beneficio de la comunidad.

1. Servir de enlace permanente entre la Municipalidad y las juntas de vecinos, organizaciones funcionales, clubes deportivos y agrupaciones ambientales para la realización de operativos de limpieza y reparaciones de BNUP.
2. Atención del usuario presencial y en terreno cuando se requiera un análisis técnico para desarrollar o ejecutar obras de mejoramiento (caminos, desmalezamiento, etc.).
3. Coordinar la ejecución y seguimiento de operativos de limpieza y desmalezado, mejoramiento de barrios y recuperación de espacios.
4. Liderar y coordinar acciones de educación ambiental (talleres de reciclaje, compostaje, aseo y ornato), operativos de limpieza y programas de reciclaje.
5. Responsable del buen funcionamiento operativo y administrativo de las cuadrillas del programa de empleabilidad y de la cuadrilla de emergencia (polifuncionales).
6. Coordinar acciones con distintas direcciones municipales (Aseo y Ornato, Operaciones, maquinarias) para garantizar servicios eficientes para la comunidad.
7. Recibir, canalizar y realizar el seguimiento de denuncias ciudadanas relacionadas con el uso indebido de los espacios públicos.
8. Elaborar informes de gestión periódicos del programa de empleabilidad y de la cuadrilla polifuncional.
9. Temas varios en procesos administrativos para el buen desempeño de la delegación en el área de servicios a la comunidad.

---

## Permisos en el sistema (versión 2026)

Cada cargo suma permisos al rol del usuario sobre los módulos que ya existen (`apps/common/permisos.py`, `MATRIZ_CARGO`). El permiso se resuelve por unión: lo que concede el rol **o** el cargo.

| Cargo (`Cargo.codigo`) | Casos | Vecinos | Metas | Tipos/sub atención |
|---|---|---|---|---|
| `delegado` | lectura y escritura | lectura | — | lectura |
| `gestor-social` | lectura y escritura | lectura y escritura | — | lectura |
| `apoyo-administrativo` | lectura y escritura | lectura | — | — |
| `organizaciones-comunitarias` | lectura | lectura y escritura | — | — |
| `gestor-de-compras-y-proyectos` | lectura | — | lectura | — |
| `gestion-y-planificacion` | lectura | lectura | lectura y escritura | — |
| `coordinador-de-servicios-comunitarios` | lectura y escritura | lectura | — | — |

Desde 2026 el sistema suma las claves de módulo `community` (organizaciones comunitarias / OROC), `sgr` (configuración de la matriz), `sgr_records` (registros de gestión), `sgr_adjustments` (reclamos, felicitaciones y días) y `tasks` (tubo de trabajo): el cargo `organizaciones-comunitarias` escribe en `community`, `gestion-y-planificacion` escribe en `sgr`, y todos los cargos pueden leer y escribir `sgr_records` y `tasks`. El resto (compras, proyectos, empleabilidad) queda para fases siguientes; el catálogo de cargos (`positions`) es de administración exclusiva del rol `admin`.
