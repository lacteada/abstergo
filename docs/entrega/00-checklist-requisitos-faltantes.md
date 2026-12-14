# Checklist de requisitos faltantes — entrega final SGR

- Fecha de corte: 2026-12-13.
- Base auditada: `abstergo` en `docs-sgr-reaudit`, árbol de trabajo con cambios sin commitear.
- Fuente de la pauta: enunciado de entrega final y presentación; cuatro PDF de `docs/source/`.
- Regla de este documento: cada ítem declara estado, qué falta, resultado esperado verificable y evidencia de cierre.
- Regla de honestidad: nada se marca completo sin código, prueba o captura que lo demuestre.
- Prioridad: P0 bloquea la entrega; P1 baja la nota o expone una pregunta incómoda; P2 es mejora.

**Cómo usar este checklist**
- Recorrer P0 primero; no se presenta si queda un P0 abierto.
- Convertir cada resultado esperado en una casilla binaria: se cumple o no se cumple.
- Adjuntar la evidencia en la misma carpeta o enlazarla desde el informe final.
- No declarar "operativo" un ítem parcial; la pauta distingue completo, parcial y pendiente.
- Revisar el checklist dos veces: una contra el código y otra contra la demo en vivo.

## Resumen de cumplimiento al 2026-12-13

- **Cumplido:** B01 (se cierra con el commit de esta fecha), B02 (alcance móvil del tubo), B04 (semilla sintética), B09 (diagrama de clases) y el cierre de los 8 requisitos abiertos.
- **Parcial/manual:** B03 (TLS público), B05 (PDF final), B06 (capturas), B08 (ejecución manual de casos), B10 (23 parciales), informe 1–12 (borrador con faltantes), P01–P06 (guion listo, ensayo y evidencia pendientes), A01–A05 (configuración/documentación lista, operación pendiente).
- **Externo:** B07 (aportes de Demina y Gabriel), certificado público y grabación de la demo.
- **Nada se declara completo sin evidencia.** Los pendientes están abajo con su dueño natural y su evidencia de cierre.

## 0. Bloqueadores de entrega

**B01 · Rama y árbol de trabajo**
- Estado: **RESUELTO el 2026-12-13.** `documentacion/` se migró a `docs/`: `requirements/`, `architecture/`, `manuals/`, `verification/`, `planning/`, `ux/` y `entrega/`. Se actualizaron `README.md`, `PLAN.md`, `AGENTS.md` y `docs/architecture/arquitectura.md`.
- Qué falta: commitear la migración y revisar referencias internas de los documentos históricos.
- Resultado esperado: `git status` limpio en `main`; `git log` con la documentación consolidada; ningún enlace roto a `documentacion/` en documentos vivos.
- Evidencia de cierre: salida de `git status`, `git log --oneline -5`, `find docs` y búsqueda sin resultados de `documentacion/` en documentos vivos.
- Prioridad: P0.

**B02 · Aplicación móvil del SGR**
- Estado: **RESUELTO para el alcance acordado el 2026-12-13.** La app tiene login, dashboard del tubo, compromisos, detalle, paso a `en_proceso` y cierre con evidencia; `assembleDebug` compila.
- Qué falta: nada del alcance móvil. La verificación, los tableros y las atenciones quedan en web por decisión de alcance.
- Resultado esperado: demo de 60 segundos donde Camila Rojas abre un compromiso, adjunta una foto o PDF, lo envía a verificación; Rodrigo Salas lo aprueba (web o app cuando exista la cola); el compromiso pasa a `realizada` y el tablero lo refleja.
- Evidencia de cierre: grabación de pantalla del flujo completo, capturas antes y después, y prueba o smoke de los endpoints `tasks/{id}/close/` y `tasks/{id}/review/`.
- Prioridad: P0, porque la pauta pide expresamente la carga de evidencias desde la aplicación móvil.

**B03 · TLS válido y build release Android**
- Estado: **configuración preparada, certificado pendiente.** El certificado de `18.209.251.129` sigue siendo autofirmado; `PRODUCCION_SEGURA`, `docs/manuals/tls.md` y `scripts/verificar_tls.sh` ya dejan el camino listo. El build `release` aún apunta a la IP de desarrollo.
- Qué falta: emitir el certificado (Certbot o ACM), actualizar `BASE_URL` de release y verificar el APK release sin confianza de desarrollo.
- Resultado esperado: navegador sin advertencia; `curl` sin `-k` devuelve 200; APK release instala, inicia sesión y carga datos contra AWS.
- Evidencia de cierre: `openssl s_client` con emisor distinto al host, captura del candado, instalación del APK release y login exitoso.
- Prioridad: P0, porque una advertencia de certificado en la demo municipal es una mala primera impresión y el APK release no funciona.

**B04 · Datos sintéticos y usuarios de demostración**
- Estado: **RESUELTO el 2026-12-13.** `datos_nuevos/usuarios.json` tiene 18 usuarios sintéticos `@demo.cl` por rol y cargo; la semilla carga 74 objetos y no contiene identidades institucionales.
- Qué falta: capturas de la demo y validar el guion con los nombres sintéticos.
- Resultado esperado: cinco usuarios demo (admin, coordinador, delegado, funcionario, verificador) con credenciales conocidas; un compromiso "Realizar 80 atenciones telefónicas durante el trimestre"; dos evidencias; un rechazo y una aprobación; tablero con datos creíbles.
- Evidencia de cierre: archivo de semilla revisado, listado de usuarios demo, captura del tablero y guion de demo con los datos exactos.
- Prioridad: P0.

**B05 · Informe final consolidado en PDF**
- Estado: borrador consolidado en `docs/entrega/informe-final.md` con las doce secciones y anexos; falta exportar a PDF y agregar capturas.
- Qué falta: revisar cifras y anexos, incorporar las capturas del guion `docs/entrega/guion-capturas.md` y exportar a PDF con la herramienta institucional (la máquina no tiene pandoc/weasyprint).
- Resultado esperado: PDF de 40 a 60 páginas con portada, índice, resumen ejecutivo, requerimientos, interfaces, documentación técnica, seguridad, trabajo colaborativo, manuales, pruebas, conclusiones y anexos.
- Evidencia de cierre: PDF en el repositorio o enlace de entrega, con índice navegable y capturas de la versión final.
- Prioridad: P0.

**B06 · Capturas e identidad visual de la versión final**
- Estado: **PENDIENTE MANUAL AL FINAL.** El guion está en `docs/entrega/guion-capturas.md` y la carpeta `docs/entrega/capturas/` está preparada; no hay imágenes aún.
- Qué falta: ejecutar el guion con la versión congelada y guardar al menos 12 PNG con datos sintéticos.
- Resultado esperado: al menos 20 capturas reales, con resolución legible, identificadas por pantalla y por perfil; una captura de escritorio y una móvil por flujo crítico.
- Evidencia de cierre: carpeta `docs/entrega/capturas/` con nombres descriptivos y referencia desde el informe.
- Prioridad: P0.

**B07 · Evidencias de trabajo colaborativo**
- Estado: 94 commits en backend, 92 de Sebastián y 2 de Codex; 19 commits en Android, todos de Sebastián; no hay pull requests; las ramas son `main` y `docs-sgr-reaudit`.
- Qué falta: evidencia de aporte de Demina Catalán y Gabriel Egaña; ramas por integrante; pull requests revisados; registro de tareas con responsable.
- Resultado esperado: al menos una rama y un PR por integrante, revisión cruzada registrada, tabla de tareas con autor y fecha, y commits que muestren contribución real.
- Evidencia de cierre: enlaces a PR, `git shortlog -sne`, captura del Planner y bitácora de revisión.
- Prioridad: P0, porque la pauta exige evidencia de cada integrante y todos deben exponer.

**B08 · Plan de pruebas y OWASP Top 10**
- Estado: **PARCIAL.** `docs/entrega/plan-pruebas.md` tiene 40+ casos, cuatro fallos corregidos y OWASP A01–A10; falta ejecutar y capturar los casos manuales.
- Qué falta: capturas de los casos manuales, resultados obtenidos y retesteo firmado.
- Resultado esperado: al menos 40 casos documentados, tres fallos reales con corrección y retesteo, y una sección OWASP A01–A10 con control evaluado, evidencia y conclusión.
- Evidencia de cierre: `docs/entrega/plan-pruebas.md`, logs, capturas y enlace al CI.
- Prioridad: P0.

**B09 · Diagrama de clases**
- Estado: **RESUELTO el 2026-12-13.** `docs/architecture/diagrama-clases.md` contiene el diagrama Mermaid con responsabilidades, relaciones y multiplicidades.
- Qué falta: exportarlo a imagen/PDF para el anexo.
- Resultado esperado: diagrama coherente con el código, con al menos las clases `Delegacion`, `Usuario`, `Cargo`, `Periodo`, `Area`, `Indicador`, `MetaIndicador`, `RegistroGestion`, `Evidencia`, `Validacion`, `TareaTubo` y `RegistroAuditoria`.
- Evidencia de cierre: imagen y fuente editable en `docs/architecture/`.
- Prioridad: P0, porque la pauta lo pide explícitamente.

**B10 · Requisitos parciales, sin prueba, ausentes y divergentes**
- Estado: **revisión 2026-12-13.** Se cerraron con prueba RF-006/RN-001, RF-023, RF-030, RF-035/HU-24, RNF-002, RF-012/HU-09, RF-021/HU-19 y HU-03; se declararon RNF-001, RNF-010, RNF-013, RNF-018, RNF-015 y RF-002. TLS quedó configurado y verificable, con certificado pendiente. Quedan **23 parciales** de alto impacto.
- Qué falta: cerrar los 23 parciales restantes y actualizar los conteos de la RTM; evidencia en `docs/verification/cierre-requisitos-2026-12-13.md`.
- Resultado esperado: RTM actualizada; cada ítem con estado honesto; los divergentes corregidos o justificados; los ausentes con decisión escrita.
- Evidencia de cierre: `docs/traceability/rtm.csv`, `docs/verification/confirmacion-requisitos.md` y pruebas nuevas.
- Prioridad: P0 para no sobreafirmar en la defensa.

## 1. Informe final, sección por sección

**1. Portada e índice**
- Estado: no hay portada ni índice consolidados.
- Qué falta: nombre del proyecto, asignatura, sección, integrantes, docente y fecha; índice con números de página.
- Resultado esperado: portada institucional y índice que permita llegar a cada sección y anexo.
- Evidencia de cierre: PDF con índice navegable.
- Prioridad: P1.

**2. Resumen ejecutivo**
- Estado: hay material en `vision.md`, pero no un resumen ejecutivo de una página.
- Qué falta: problema municipal, objetivos, usuarios, alcance y resultados en lenguaje no técnico.
- Resultado esperado: una página que una persona sin conocimiento del código entienda en dos minutos.
- Evidencia de cierre: sección 2 del PDF.
- Prioridad: P1.

**3. Requerimientos y funcionalidades**
- Estado: existe RTM y confirmación, pero no la relación necesidad del cliente → funcionalidad implementada → estado.
- Qué falta: agrupar por necesidad municipal y marcar completo, parcial o pendiente sin ambigüedad.
- Resultado esperado: matriz de trazabilidad legible, con 110 ítems y estado real; los parciales explican qué falta.
- Evidencia de cierre: sección 3 y anexo de matriz.
- Prioridad: P1.

**4. Diseño de interfaces**
- Estado: hay galería `/ui/` y tokens, pero no capturas ni análisis de adaptabilidad.
- Qué falta: navegación, identidad visual, validaciones, estados de error, responsive y accesibilidad.
- Resultado esperado: capturas comentadas de escritorio y móvil; explicación de decisiones visuales; prueba de zoom al 200 %.
- Evidencia de cierre: sección 4 con 20 capturas.
- Prioridad: P1.

**5. Documentación técnica actualizada**
- Estado: arquitectura, modelo de datos, reglas de cálculo y artefactos existen; falta diagrama de clases y fichas detalladas más completas.
- Qué falta: arquitectura de la solución, diagrama de requerimientos, caso de uso general, fichas de casos de uso, diagrama de clases, ERD, reglas de negocio y decisiones de normalización.
- Resultado esperado: sección autocontenida, coherente con el código y con el ERD; fichas con actor, precondición, flujo principal, alternos, postcondición y excepciones.
- Evidencia de cierre: sección 5 y fuentes editables en `docs/architecture/` y `docs/requirements/`.
- Prioridad: P1, salvo el diagrama de clases que es P0.

**6. Seguridad**
- Estado: hay controles implementados (MFA, RBAC, alcance por delegación, validadores, CSRF, archivos), pero la sección de seguridad del informe no está consolidada y OWASP no está probado.
- Qué falta: autenticación, recuperación, roles y permisos, restricción por delegación, validaciones de servidor, protección de datos y archivos, con evidencia por control.
- Resultado esperado: cada control con dónde está implementado, cómo se probó y qué limitación tiene; sin afirmar que hay pentest.
- Evidencia de cierre: sección 6 y anexo de pruebas de seguridad.
- Prioridad: P1.

**7. Trabajo colaborativo**
- Estado: la evidencia actual es de una sola persona y no hay PR.
- Qué falta: commits, ramas, pull requests, registro de tareas y contribución por integrante.
- Resultado esperado: evidencia verificable de que los tres integrantes participaron y que hubo revisión cruzada.
- Evidencia de cierre: sección 7 con enlaces y capturas.
- Prioridad: P0 por B07.

**8. Manual de usuario**
- Estado: `docs/manuals/manuales.md` tiene flujos resumidos, sin capturas y sin cubrir todos los perfiles.
- Qué falta: instrucciones paso a paso por perfil, con capturas de la versión final y casos de error.
- Resultado esperado: manual para admin, coordinador, delegado, funcionario, verificador y consulta; cada flujo con captura y resultado esperado.
- Evidencia de cierre: sección 8 o anexo identificado en el índice.
- Prioridad: P1.

**9. Manual de configuración e instalación**
- Estado: hay instalación local y notas de producción, pero faltan requisitos, versiones, dependencias, variables de entorno de ejemplo, base de datos, migraciones, datos de prueba, AWS y URL.
- Qué falta: manual reproducible de punta a punta, sin secretos.
- Resultado esperado: una persona puede levantar el sistema desde cero y desplegarlo en AWS siguiendo el documento; incluye URL pública y verificación de funcionamiento.
- Evidencia de cierre: sección 9 con comandos copiables y salida esperada.
- Prioridad: P1, con los ítems de AWS en P0.

**10. Plan y resultados de pruebas**
- Estado: no existe como documento final; hay baseline y confirmación.
- Qué falta: casos diseñados y ejecutados, esperado versus obtenido, evidencias, problemas detectados, correcciones y retesteo; pruebas exitosas, fallidas y no ejecutadas; OWASP.
- Resultado esperado: plan y bitácora completos, con números reales y fecha de ejecución.
- Evidencia de cierre: sección 10 y anexo de bitácora.
- Prioridad: P0 por B08.

**11. Conclusiones y recomendaciones**
- Estado: hay conclusiones dispersas; falta el cierre del informe.
- Qué falta: grado de cumplimiento de objetivos, limitaciones y recomendaciones para futuras versiones.
- Resultado esperado: conclusiones que no exageren; que digan qué está completo, qué es parcial y qué se haría después.
- Evidencia de cierre: sección 11.
- Prioridad: P1.

**12. Anexos**
- Estado: hay RTM y tablero de trazabilidad; faltan bitácora de pruebas, evidencias complementarias y enlace al repositorio.
- Qué falta: matriz de trazabilidad, bitácora, capturas, enlaces y manuales como anexos identificados.
- Resultado esperado: anexos referenciados desde el índice y desde el cuerpo.
- Evidencia de cierre: sección 12.
- Prioridad: P1.

## 2. Presentación y demostración en vivo

**P01 · Guion de 10 minutos**
- Estado: **guion listo** en `docs/entrega/guion-demo.md`; falta ensayo cronometrado.
- Qué falta: ensayar y ajustar tiempos.
- Resultado esperado: 1:00 problema municipal; 2:00 solución y usuarios; 4:00 demo; 1:30 resultados y estado; 1:30 cierre y decisiones que habilita.
- Evidencia de cierre: guion impreso y ensayo cronometrado.
- Prioridad: P0.

**P02 · Reparto de la exposición**
- Estado: **reparto propuesto** en el guion (Sebastián, Demina, Gabriel); falta confirmar disponibilidad y ensayar.
- Qué falta: confirmar el reparto y practicar las preguntas de cada bloque.
- Resultado esperado: los tres participan; nadie queda sin responder al menos una pregunta.
- Evidencia de cierre: guion con nombre por bloque y ensayo.
- Prioridad: P0.

**P03 · Caso de uso representativo**
- Estado: **caso definido** en el guion: Camila registra, Rodrigo verifica y Paula ve el resumen; falta ejecutarlo con datos.
- Qué falta: verificar los datos precargados y ensayar los clics.
- Resultado esperado: Camila Rojas registra o recibe el compromiso "Realizar 80 atenciones telefónicas durante el trimestre"; adjunta evidencia; Rodrigo Salas aprueba; el tablero muestra el avance; se explica dónde se ve la métrica.
- Evidencia de cierre: guion de clics y datos precargados.
- Prioridad: P0.

**P04 · Demostración de la app móvil**
- Estado: **app cubre el tubo del funcionario** con dashboard y cierre; la verificación y los tableros se muestran en web por alcance.
- Qué falta: ensayar el video de respaldo y explicar la diferencia web/móvil.
- Resultado esperado: carga de evidencia y aprobación visibles en móvil o web, sin ambigüedad.
- Evidencia de cierre: video de respaldo de 3 a 4 minutos.
- Prioridad: P0.

**P05 · Plan de contingencia**
- Estado: **plan escrito** en `guion-demo.md`; falta grabar el video y preparar las capturas.
- Qué falta: video, capturas y base SQLite local con semilla.
- Resultado esperado: la demo se puede sostener sin conexión.
- Evidencia de cierre: video y carpeta de capturas en el equipo de presentación.
- Prioridad: P0.

**P06 · Preguntas de la comisión**
- Estado: **15 preguntas con respuestas** en `guion-demo.md`; falta practicar.
- Qué falta: ensayo y ajuste de respuestas.
- Resultado esperado: respuestas sobre requisitos parciales, certificado, app móvil, una sola persona en los commits, pruebas, seguridad, base de datos y AWS.
- Evidencia de cierre: documento de preguntas y ensayo.
- Prioridad: P1.

## 3. AWS y operación

**A01 · URL y acceso**
- Estado: `https://18.209.251.129/login/` responde 200 y `http://` redirige 301; el certificado es autofirmado.
- Qué falta: URL estable, certificado válido y usuarios demo habilitados.
- Resultado esperado: URL pública sin advertencia, login por rol y datos de demo cargados.
- Evidencia de cierre: captura del navegador y lista de usuarios.
- Prioridad: P0.

**A02 · Configuración de producción**
- Estado: `DEBUG` viene `True` por defecto; `SECRET_KEY` vacío por defecto; `PRODUCCION_SEGURA` es opt-in; el `.env` local no lo activa.
- Qué falta: verificar el `.env` del servidor con `DEBUG=False`, `SECRET_KEY` real, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `PRODUCCION_SEGURA=1`, `MFA_ENCRYPTION_KEY` e `IOT_DEVICE_TOKEN`.
- Resultado esperado: `manage.py check --deploy` sin hallazgos críticos y configuración documentada sin secretos.
- Evidencia de cierre: salida de `check --deploy` y checklist de variables.
- Prioridad: P0.

**A03 · Persistencia y respaldo**
- Estado: no hay respaldo automatizado, monitoreo ni política de retención; las evidencias viven en `media/` local.
- Qué falta: respaldo de MariaDB y de `media/`, restauración probada, monitoreo de errores y disponibilidad.
- Resultado esperado: RPO y RTO declarados; respaldo y restauración demostrados; alerta si el servicio cae.
- Evidencia de cierre: script de respaldo, log de restauración y captura de monitoreo.
- Prioridad: P1, porque RNF-010 y RNF-018 están ausentes.

**A04 · Estáticos y despliegue**
- Estado: `collectstatic` escribe en el repo y Apache sirve desde `/var/www/abstergo-static/`, con `sudo cp` en cada despliegue.
- Qué falta: simplificar o documentar el paso; verificar que un cambio de CSS se vea en producción.
- Resultado esperado: despliegue reproducible sin pasos manuales frágiles.
- Evidencia de cierre: guion de despliegue y prueba de cambio visual.
- Prioridad: P2.

**A05 · Límite de intentos y caché**
- Estado: el rate limit usa la caché por defecto; sin `CACHES` configurado, es memoria local por proceso.
- Qué falta: caché compartida si hay más de un worker; documentar el alcance real.
- Resultado esperado: el límite se aplica de forma consistente en producción.
- Evidencia de cierre: configuración de caché y prueba con dos workers.
- Prioridad: P2.

## 4. Criterios binarios de cierre

- `git status` limpio en `main`.
- `bash scripts/verificar.sh` termina en `VERIFICACIÓN OK`.
- `python manage.py check --deploy` sin hallazgos críticos con el `.env` de producción.
- `curl` sin `-k` contra la URL pública devuelve 200.
- Login web y móvil con usuarios demo funciona.
- Demo de compromiso, evidencia y aprobación completa en menos de 4 minutos.
- Informe PDF con las doce secciones y anexos.
- Plan de pruebas con exitosos, fallidos y no ejecutados.
- Sección OWASP A01–A10 con evidencia.
- Diagrama de clases y ERD coherentes con el código.
- Evidencia de colaboración de los tres integrantes.
- Video de respaldo de la demo.
- Ningún P0 abierto.
