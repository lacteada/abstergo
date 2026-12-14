# Mapa de roles, alcance y navegación — SGR Abstergo

- Fecha: 2026-12-13.
- Alcance del diseño: 5 roles operativos.
- Fuera del diseño y de la demo: `consulta`.
- Fuente de requisitos: `docs/source/` y `docs/traceability/rtm.md`.
- Fuente de permisos: `apps/common/permisos.py`.
- Fuente de navegación actual: `apps/common/menu.py` y `apps/panel/servicios.py`.
- Regla: ningún rol ve un enlace que termine en 403; ningún rol ve una acción que no puede ejecutar.
- Lenguaje: la interfaz usa las hojas y columnas del Excel del cliente; el mapeo está en `05-shells-por-rol.md`.

## 1. Los cinco roles

**Funcionario · “Mi jornada”**
- Objetivo: registrar su trabajo diario, cerrar compromisos con evidencia y saber cómo va.
- Hogar: `/`.
- Acción principal: registrar una actividad.
- Cola de trabajo: sus compromisos abiertos y sus actividades del período.
- Métricas: actividades del período, compromisos abiertos, evidencias pendientes.
- Escribe: actividades, compromisos, evidencias, atenciones, vecinos y casos según cargo.
- Lee: su ficha, sus compromisos, sus evidencias, vecinos, organizaciones y alertas.
- Ámbito: sus delegaciones autorizadas.
- No debe ver: configuración de período, metas globales, usuarios, roles, calidad.

**Delegado · “Mi delegación”**
- Objetivo: que la delegación cumpla sus compromisos y atender el territorio.
- Hogar: `/`.
- Acción principal: abrir el tablero de la delegación.
- Cola de trabajo: compromisos vencidos y por vencer, evidencias pendientes, atenciones del día.
- Métricas: atenciones de hoy, compromisos abiertos, evidencias por validar, vencidos.
- Escribe: compromisos, evidencias, atenciones, vecinos, organizaciones y actividades.
- Lee: equipo, actividades, evidencias, validaciones (sin aprobar), organizaciones y alertas.
- Ámbito: sus delegaciones autorizadas.
- No debe ver: usuarios, roles, delegaciones globales, configuración SGR, calidad.

**Coordinador · “Supervisión”**
- Objetivo: configurar el período, fijar metas y supervisar todas las delegaciones.
- Hogar: `/`.
- Acción principal: configuración del período.
- Cola de trabajo: evidencias por validar, desviaciones, delegaciones bajo umbral.
- Métricas: actividades de hoy, compromisos abiertos, evidencias por validar, organizaciones.
- Escribe: período, áreas, indicadores, metas, ponderadores y alertas. No valida evidencias: la decisión es del verificador.
- Lee: todos los módulos operativos y de configuración.
- Ámbito: global.
- No debe ver: administración de usuarios, roles, delegaciones ni cargos como escritura.

**Verificador · “Verificación”**
- Objetivo: revisar evidencias y decidir si el compromiso se da por realizado.
- Hogar: `/`.
- Acción principal: abrir la cola de evidencias por verificar.
- Cola de trabajo: compromisos en `por_verificar`.
- Métricas: evidencias pendientes, aprobadas hoy, rechazadas hoy.
- Escribe: validaciones.
- Lee: evidencias, compromisos en verificación, historial y contexto de la actividad.
- Ámbito: la delegación asignada; si no tiene, la cola queda vacía.
- No debe ver: configuración, usuarios, metas, administración.

**Administrador · “Administración”**
- Objetivo: mantener el sistema operativo, seguro y auditable.
- Hogar: `/`.
- Acción principal: estado del sistema y accesos de administración.
- Cola de trabajo: usuarios pendientes, períodos abiertos, alertas de calidad.
- Métricas: usuarios activos, delegaciones, actividades de hoy, evidencias pendientes.
- Escribe: todo.
- Lee: todo.
- Ámbito: global.
- No debe ver: nada fuera del sistema; el módulo IoT queda como extra separado.

## 2. Navegación propuesta

**Principio**
- Cinco secciones como máximo: Inicio, Mi trabajo, Resultados, Administración y Ayuda.
- “Mi trabajo” cambia por rol; “Administración” solo aparece si el rol administra.
- Lo que no se usa en la demo o no tiene permiso no se muestra.
- Implementado el 2026-12-14: cuatro grupos — Trabajo diario, Atención al vecino, Datos base y Más — sobre los 28 ítems existentes, con Inicio fuera de los grupos. Ningún destino se pierde y ningún rol ve más de cuatro secciones.

**Funcionario**
- Inicio.
- Mi trabajo: Registrar actividad, Mis actividades, Mis compromisos, Mis evidencias.
- Resultados: Mi ficha, Metas por cargo (solo mi área).
- Ayuda: Guía y atajos.

**Delegado**
- Inicio.
- Mi trabajo: Tablero de la delegación, Compromisos, Agenda, Atenciones, Vecinos.
- Resultados: Actividades del equipo, Evidencias, Alertas, Metas por cargo.
- Más: Organizaciones, Cartas, Historial.
- Ayuda.

**Coordinador**
- Inicio.
- Mi trabajo: Configuración del período, Supervisar verificación, Metas.
- Resultados: Tablero global, Tablero de delegación, Informes, Metas por cargo.
- Más: Delegaciones, Usuarios (lectura), Catálogos (lectura), Alertas.
- Ayuda.

**Verificador**
- Inicio.
- Mi trabajo: Por verificar, Evidencias.
- Resultados: Historial de validaciones.
- Ayuda.

**Administrador**
- Inicio.
- Administración: Usuarios, Roles, Delegaciones, Cargos, Catálogos, Períodos.
- Resultados: Tablero SGR, Tablero global, Calidad, Metas por cargo.
- Más: Auditoría, Cumplimiento, IoT.
- Ayuda.

**Regla de coherencia**
- Un ítem de menú declara el módulo que lo habilita, pero además declara la acción: leer o escribir.
- “Por verificar” exige `validation` de escritura; si el rol solo lee, ve “Evidencias” sin botón de decisión.
- “Mi ficha” exige `sgr_records` y un funcionario con metas; para delegado se reemplaza por “Ficha del equipo”.
- “Configuración del período” exige `sgr` de escritura; “Períodos” es el catálogo y va en Administración.

## 3. Principios de UX

- Una pantalla, una tarea principal.
- La siguiente acción siempre visible: qué hacer después del guardado.
- El estado del registro se ve antes de la acción: borrador, pendiente, en proceso, por verificar, realizado.
- Los estados vacío, cargando, error, sin permiso y éxito se diseñan antes que el caso feliz.
- Los errores se muestran junto al campo y con un resumen si hay más de dos.
- El botón que no corresponde no se deshabilita sin explicación: se oculta o se explica por qué no está.
- El contexto de delegación y período se ve en la cabecera y se cambia en un solo lugar.
- Los códigos visibles (`AT-01`, `TUB-01`, `EVE-01`) se muestran y se pueden copiar.
- El móvil replica solo los flujos críticos, no todos los mantenedores.
- La interfaz se valida con teclado, contraste, zoom al 200 % y objetivo táctil de 44 px.

## 4. Fuera de alcance

- `consulta`: se conserva como rol técnico de solo lectura, pero no se diseña, no se siembra para la demo y no se presenta.
- IoT: es un extra, no un requisito del SGR; no entra en el árbol de los 5 roles.
- Mantenedores que no participan en la demo: se documentan en el inventario, no se recorren en la presentación.
- Ley 21.719: se documenta como módulo de administración; no se usa como flujo principal de la demo.

## 5. Criterio de coherencia

- Cada rol tiene un hogar, una acción principal y una cola.
- Cada caso de uso tiene una pantalla y un criterio de aceptación.
- Cada pantalla declara qué módulo la habilita y si es lectura o escritura.
- Cada requisito de la RTM se puede rastrear a un caso de uso o se declara fuera de alcance.
- Si un rol no puede ejecutar la acción, el enlace no existe.
- Si un requisito pide una acción que el rol no tiene, se corrige la matriz o se cambia el rol, no se maquilla la pantalla.
