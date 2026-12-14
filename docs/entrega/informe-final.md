# Informe final — Abstergo SGR

- Versión: borrador consolidado 2026-12-14.
- Producto: Sistema de Gestión de Resultados (SGR) para las Delegaciones Municipales.
- Equipo: proyecto académico Abstergo.
- Estado: backend y web operativos; app Android del tubo del funcionario; entrega documental en cierre.
- Fuente normativa: `docs/source/` (guía de requerimientos, contexto, artefactos y descriptor de funciones).

## 1. Resumen ejecutivo

Abstergo es un sistema web y móvil para que las Delegaciones Municipales registren atenciones, gestiones, compromisos y evidencias, y para que la jefatura observe el avance de la matriz SGR sin planillas paralelas.

El backend está construido en Django, con una matriz de autorización por rol y cargo, una API v1 y una app Android para el tubo del funcionario. La web cubre la operación completa: atenciones, vecinos, casos sociales, matriz SGR, tubo, cartas, evidencias, validación, metas por cargo y reportes.

Estado medido al 2026-12-14:

- **230 pruebas automatizadas** en verde, `ruff` limpio, `check --deploy` sin errores y smoke; la auditoría de accesibilidad corre en la puerta.
- **100 de 110 requisitos verificados** (90,9 %); 10 declarados con decisión escrita y **0 parciales**; sin ítems sin prueba, ausentes o divergentes.
- Evidencia del cierre: `docs/verification/cierre-requisitos-2026-12-14.md`.
- **18 usuarios sintéticos** de demostración, con roles y cargos; sin identidades institucionales.
- **App Android** compila en debug (`assembleDebug`) y cubre el tubo del funcionario con dashboard.
- **Sin gate de tope de líneas:** los paquetes nuevos se mantienen por claridad, no por una regla que bloquee.

## 2. Contexto y problema

Las delegaciones trabajan con planillas Excel para distribuir metas por cargo, registrar atenciones y compromisos, y calcular el avance del período. Eso produce tres problemas:

- Duplicación de datos entre la planilla, las atenciones y el tubo de trabajo.
- Dificultad para saber qué compromiso está pendiente, vencido o por verificar.
- Poca trazabilidad entre lo registrado, la evidencia y la decisión de validación.

El SGR centraliza esos flujos y conserva el vocabulario de la planilla del cliente: `PONDERACION Y COMISIONES`, `SEMAFORO`, `RESUMEN`, `TUBO`, `CARTAS` y las hojas por cargo.

## 3. Objetivos y alcance

**Objetivo general:** entregar un sistema operativo para la gestión delegacional, con una matriz SGR trazable y una experiencia que el cliente reconozca.

**Objetivos específicos:**

- Registrar atenciones, vecinos, casos sociales y compromisos con evidencia.
- Calcular avance, cumplimiento ponderado y semáforo por cargo y funcionario.
- Validar evidencias con separación de funciones.
- Exponer un resumen calculado a la app móvil.
- Mantener el lenguaje de la planilla del cliente en las pantallas.

**Alcance móvil acordado:** solo el tubo del funcionario y su dashboard. La verificación, los tableros y la administración quedan en la web. No se implementan en la app las colas de verificación ni los tableros globales.

## 4. Requisitos y actores

- **Roles:** admin, coordinador, delegado, funcionario, verificador y consulta.
- **Cargos operativos:** gestor social, apoyo administrativo, organizaciones comunitarias, coordinador de servicios comunitarios, planificación y compras.
- **Regla de autorización:** el permiso es la unión de rol y cargo; el cargo solo suma, no reemplaza al rol.
- **Decisión de diseño:** `delegado` es un rol, no un cargo. El cargo homónimo se eliminó con la migración `sgr/0013`.
- **Brecha conocida:** RF-002 pide “uno o más roles”; el modelo conserva un rol por usuario. Queda como divergencia documentada para el cierre.

La trazabilidad completa está en `docs/traceability/rtm.md` y `docs/verification/confirmacion-requisitos.md`.

## 5. Arquitectura

- **Backend:** Django 6.1, MariaDB en producción y SQLite temporal en verificación.
- **Apps de dominio:** cuentas, organizaciones, ciudadanos, atenciones, casos, catálogos, SGR, tubo, comunidad, cumplimiento e IoT.
- **API v1:** JWT con segundo factor, CRUD por dominio, cierre y revisión de tareas, resumen SGR.
- **Web:** plantillas Django, shells por rol/cargo y componentes reutilizables.
- **Android:** Kotlin, Retrofit, JWT, pantallas de inicio, tubo, detalle y cierre con evidencia.
- **Modularidad:** `apps/common/lenguaje.py`, paquetes `permisos/`, `shells/` e `informes/`; separación por dominio, sin gate de tamaño.

El detalle está en `docs/architecture/arquitectura.md` y `docs/architecture/diagrama-clases.md`.

## 6. Modelo de datos

El dominio se organiza en cuatro ejes:

- **Personas y territorio:** Rol, Cargo, Usuario, Delegacion, Territorio, Vecino.
- **Atención:** TipoAtencion, SubAtencion, Atencion, CasoSocial, Llamada.
- **Matriz SGR:** Periodo, Area, Indicador, MetaIndicador, RegistroGestion, Ausencia, AjusteConducta.
- **Trabajo y evidencia:** TareaTubo, HistorialEstado, Carta, Evidencia, Validacion, Comentario, Alerta.

El diagrama de clases y las relaciones están en `docs/architecture/diagrama-clases.md`; el ERD y las decisiones, en `docs/architecture/modelo-datos.md`.

## 7. Diseño de experiencia

- Cada rol tiene una **shell** con la hoja del Excel: `METAS POR CARGO`, `RESUMEN`, `SEMAFORO`, `TUBO DE TRABAJO`, `CARTAS`, `RECLAMOS`.
- Cada cargo del funcionario tiene su hoja: `AP ADM.`, `G. SOCIAL`, `T. OO.CC.`, `COOR. DISERCO`, `PLAN y CON`, `G. COMPRAS`, `GES SEG`.
- La matriz usa las columnas del cliente: `ITEM`, `PONDERADOR`, `META TRIMESTRE`, `AVANCE ACTUAL META`, `% DE CUMPLIMIENTO MAX 150%`, `CUMPLIMIENTO PONDERADO`, `OBJETIVO AL DIA DE HOY`, `0.6`, `AVANCE`, `🚥`, `ultimo ingreso`, `dias pasados ala fecha de hoy`, `N° INGRESOS`, `INGRESOS DIARIOS`.
- El tubo móvil muestra un dashboard con conteos por estado y los próximos compromisos; el listado completo queda en “Mis compromisos”.

El contrato y las brechas están en `docs/ux/00` a `05`.

## 8. Implementación

- **Autorización:** `apps/common/permisos/` une rol y cargo; las vistas no ramifican por rol.
- **SGR:** cálculo de avance, cumplimiento, ponderado, semáforo y convención del cliente; ejemplo `2.944` reproducible en pruebas.
- **Metas por cargo:** pestañas por cargo y por funcionario, resumen de delegación, resumen del tubo y exportación Excel.
- **Caso social:** tres gestiones máximo, hitos de visita, informe, beneficio y cierre.
- **Verificación:** web y API bloquean la auto-validación y exigen que la tarea esté en `por_verificar`.
- **Android:** dashboard del tubo, tarjetas de compromiso, detalle, paso a `en_proceso` y cierre con evidencia.

## 9. Pruebas y calidad

- **216 pruebas** automatizadas; puerta `verificar.sh` con `check`, migraciones, seed, `ruff`, pytest y smoke.
- **Plan de pruebas:** 40+ casos en `docs/entrega/plan-pruebas.md`, con cuatro fallos reales corregidos y retesteo.
- **OWASP:** A01–A10 evaluados; A01, A03, A04 y A10 cubiertos; A02, A05, A06, A07, A08 y A09 parciales o pendientes.

## 10. Seguridad y privacidad

- MFA, bloqueo por intentos, JWT con segundo factor y revocación de tokens.
- Matriz de permisos y acotamiento horizontal por delegación.
- Evidencias con archivo o vínculo, huella y revisión separada.
- Semilla sintética: 18 usuarios `@demo.cl`, sin correos institucionales.
- **Pendiente P0:** TLS válido y build release con un dominio/certificado de producción.
- **Pendiente P1:** antivirus y retención de evidencias; rate limit con caché compartida; `check --deploy` en CI.

## 11. Despliegue y operación

- Producción prevista en AWS EC2 con Apache, Gunicorn, MariaDB y systemd.
- Guía en `docs/manuals/despliegue-aws.md`; variables y versiones en `docs/manuals/manuales.md`.
- Riesgo abierto: el certificado actual es autofirmado y el release apunta a la IP de desarrollo.
- Pendiente: respaldo, monitoreo, disponibilidad y política de retención.

## 12. Conclusiones, limitaciones y trabajo futuro

**Fortalezas:**

- Dominio SGR bien modelado y con cálculos reproducibles.
- Autorización centralizada y probada.
- Web completa y app móvil enfocada en el tubo del funcionario.
- Documentación y trazabilidad disponibles para la defensa.

**Limitaciones:**

- RF-002 multi-rol no implementado; queda documentado como divergencia.
- La app móvil no incluye verificación ni tableros, por alcance acordado.
- Faltan capturas, PDF final y evidencia de colaboración de todos los integrantes.
- TLS, respaldo y monitoreo siguen pendientes.
- La semilla usa pesos iguales para la demo; los pesos exactos del Excel se conservan en la fuente y en la prueba del ejemplo.

**Trabajo futuro inmediato:**

1. Commitear el refactor atómico y la semilla sintética.
2. Cerrar TLS y el build release.
3. Capturar la demo y exportar este informe a PDF.
4. Cerrar o declarar fuera de alcance los requisitos abiertos.
5. Completar la evidencia colaborativa.
6. Partir los archivos heredados restantes solo si hace falta; no hay topes ni gate.

## Anexos

- `docs/source/`: guía, contexto, artefactos y descriptor.
- `docs/requirements/`: fuente, artefactos, descriptor de cargos.
- `docs/traceability/rtm.md`: matriz de requisitos.
- `docs/verification/confirmacion-requisitos.md`: brechas.
- `docs/architecture/diagrama-clases.md`: diagrama de clases.
- `docs/historicos/modularidad.md`: referencia histórica del refactor, sin reglas activas.
- `docs/ux/05-shells-por-rol.md`: lenguaje del cliente.
- `docs/entrega/plan-pruebas.md`: plan de pruebas y OWASP.
- `docs/entrega/guion-capturas.md`: guion de capturas manuales al cierre.
- `docs/entrega/capturas/`: carpeta de imágenes finales.
- `docs/entrega/00-checklist-requisitos-faltantes.md`: bloqueadores de cierre.
