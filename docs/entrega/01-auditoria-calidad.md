# Auditoría de calidad — SGR Abstergo

- Fecha: 2026-12-13.
- Alcance: backend Django, front web, cliente Android, documentación, pruebas, seguridad y despliegue AWS.
- Método: lectura de código y documentos, ejecución de la puerta local, inspección de git y verificación en vivo del host.
- Postura: este documento busca lo que se rompe en la entrega y en la defensa, no lo que halaga al equipo.

## 1. Veredicto ejecutivo

- El backend está en un estado serio: 216 pruebas documentadas (revisión 2026-12-13), `ruff` limpio, CI, smoke y un dominio SGR bien modelado. La galería de interfaz y la trazabilidad quedaron como herramientas opcionales.
- La entrega final, como producto académico completo, **no está lista**.
- Bloqueadores que se ven en la primera pregunta: el certificado de AWS es autofirmado, la evidencia de colaboración es de una sola persona y faltan capturas/PDF. La app móvil ya cubre el tubo del funcionario; verificación y tableros quedan en web por alcance.
- La documentación se migró a `docs/` el 2026-12-13 y existe el borrador del informe final; faltan el PDF y las capturas.
- **Actualización 2026-12-13:** se agregaron dashboard móvil, semilla sintética, plan de pruebas/OWASP, diagrama de clases y borrador de informe. Los P0 externos siguen siendo TLS, colaboración y capturas/PDF.
- El sistema **sobreafirma** si se presenta como "completo": tras el cierre del 2026-12-13 hay 81 de 110 requisitos verificados, 23 parciales y 6 declarados; los 8 abiertos y las 4 pruebas faltantes quedaron cerrados o declarados.
- Nota dura de la entrega tal como está: **5,0/10**.
- Potencial con los P0 corregidos: **7,5/10**, porque la base técnica es buena.
- La diferencia entre 5,0 y 7,5 no es reescribir el sistema; es cerrar demo, evidencia, documento y transporte seguro.

## 2. Nota por dimensión

**Backend y dominio — 7,5/10**
- Modelo SGR coherente: períodos, áreas, indicadores, metas, registros, evidencias, validaciones, ausencias y ajustes.
- Permisos por rol y cargo, alcance por delegación y borrado lógico están implementados y probados.
- Cálculos puros separados en `apps/sgr/calculos.py`, `validaciones.py` y `servicios.py`.
- Pierde nota por reglas fijas en código, divergencias de ponderadores y porcentaje, y falta de prueba en cuatro requisitos.

**Front web — 7/10**
- Hay sistema visual con tokens, componentes, galería `/ui/`, listado único y barrido de 27 listados.
- Hay estados vacíos, chips de filtro, accesibilidad básica y atajos de teclado.
- Pierde nota porque no hay capturas para el informe, no hay matriz formal de navegadores y la caminata con teclado sigue siendo manual.

**Android — 6/10 para el alcance acordado**
- La app tiene login, dashboard del tubo, compromisos, detalle, paso a `en_proceso` y cierre con evidencia; `assembleDebug` compila.
- El dashboard muestra conteos por estado y los próximos compromisos del funcionario.
- También conserva el módulo IoT (barrera, residentes, sensores e historial).
- La verificación, los tableros y las atenciones quedan en web por decisión de alcance, no por falta de implementación.
- Para la pauta, el dashboard y la carga de evidencia se pueden demostrar; la aprobación se muestra en web.

**Documentación — 6/10**
- Hay arquitectura, modelo de datos, reglas, artefactos, RTM, baseline y confirmación de requisitos.
- La documentación es honesta: declara parciales y ausentes en lugar de inventar.
- Ya existen plan de pruebas, diagrama de clases y borrador de informe final.
- Pierde nota por ausencia de PDF, capturas y manual completo.

**Pruebas — 7/10**
- 216 pruebas en verde (revisión 2026-12-13); la puerta local volvió a pasar con `VERIFICACIÓN OK`.
- Hay smoke de rutas web y API, pruebas de permisos y de reglas SGR.
- El plan de pruebas y OWASP ya está documentado; faltan capturas de los casos manuales.
- Pierde nota por correr solo sobre SQLite, no tener E2E, no tener pruebas móviles reales y no tener capturas de los casos manuales.

**Seguridad — 5/10**
- Bien: MFA TOTP, JWT con revocación, RBAC, alcance territorial, CSRF, validadores, archivos con extensión y tamaño, errores sin trazas en API.
- Mal: TLS autofirmado, `DEBUG` por defecto en `True`, `SECRET_KEY` vacío por defecto, `PRODUCCION_SEGURA` opt-in, rate limit en caché local, sin antivirus, sin retención y sin respaldo.
- La seguridad está bien resuelta en la aplicación y débil en la operación.

**AWS y operación — 5/10**
- El host responde: `https://18.209.251.129/login/` devuelve 200 y `http://` redirige 301.
- El certificado es autofirmado, con emisor igual al CN, vigente hasta 2029.
- No hay respaldo automatizado, monitoreo, alertas ni plan de recuperación.
- El despliegue depende de un `sudo cp` manual para estáticos.

**Colaboración — 2/10**
- 94 commits en backend: 92 de Sebastián y 2 de Codex.
- 19 commits en Android: todos de Sebastián.
- No hay pull requests ni ramas de otros integrantes.
- La pauta pide evidencia de trabajo de cada integrante; hoy no existe.

**Cumplimiento académico — 6/10**
- La estructura técnica está y ya existen diagrama de clases, plan de pruebas/OWASP y borrador de informe.
- Faltan PDF, capturas, manual completo y guion minutado.
- La presentación no tiene reparto por integrante.

## 3. Hallazgos críticos P0

**P0-01 · La app móvil cubre el tubo; verificación y tableros son web**
- Estado: **RESUELTO para el alcance acordado el 2026-12-13.** La app tiene login, dashboard del tubo, compromisos, detalle, paso a `en_proceso` y cierre con evidencia; `assembleDebug` compila.
- Por alcance: no incluye `review`, tableros, metas ni atenciones; se demuestran en web.
- Impacto: la comisión puede ver el dashboard y el cierre desde el móvil; la aprobación se muestra en la web.
- Cierre: video de 60 segundos con dashboard, cierre y aprobación web.

**P0-02 · Árbol de trabajo migrado, pendiente de commit**
- Estado: **resuelto el 2026-12-13.** `documentacion/` se reubicó en `docs/` (`requirements/`, `architecture/`, `manuals/`, `verification/`, `planning/`, `ux/` y `entrega/`) y se actualizaron `README.md`, `PLAN.md`, `AGENTS.md` y `docs/architecture/arquitectura.md`.
- Evidencia: `find docs` muestra la nueva estructura; `README.md` y `docs/README.md` apuntan a ella.
- Pendiente: commitear la migración y revisar referencias internas de los documentos históricos.
- Cierre: `git status` limpio y `grep` sin `documentacion/` en documentos vivos.

**P0-03 · Certificado autofirmado en la URL de demostración**
- Estado: **preparado, certificado pendiente.** `docs/manuals/tls.md` documenta Certbot y ACM; `scripts/verificar_tls.sh` detecta autofirmados; `PRODUCCION_SEGURA=1` ya activa HSTS, cookies seguras y redirección.
- Evidencia actual: `openssl s_client` muestra `subject=CN=18.209.251.129` e `issuer=CN=18.209.251.129`.
- Impacto: todo navegador muestra advertencia; el APK release no confía en ese certificado.
- Corrección: emitir el certificado, actualizar `BASE_URL` de release y verificar el APK.
- Cierre: `scripts/verificar_tls.sh` termina en 0 y el APK release inicia sesión sin certificados de desarrollo.

**P0-04 · Sin informe final, sin capturas y sin manual completo**
- Evidencia: no hay imágenes en `docs/`; `docs/manuals/manuales.md` tiene 99 líneas y no incluye capturas, URL, versiones, variables de ejemplo ni despliegue AWS completo.
- Impacto: la pauta pide un PDF con doce secciones y capturas de la versión final; no existe.
- Corrección: redactar el informe como producto nuevo, tomar capturas reales y completar los manuales.
- Cierre: PDF con índice, veinte capturas y manuales por perfil.

**P0-05 · Evidencia de colaboración insuficiente**
- Evidencia: `git shortlog -sne` muestra 92 commits de Sebastián y 2 de Codex en backend; 19 de Sebastián en Android; cero PR.
- Impacto: la pauta exige evidencia de cada integrante y que todos expongan; la comisión puede preguntar por la contribución de Demina y Gabriel.
- Corrección: ramas por integrante, PR revisados, tareas con responsable y evidencia de revisión; no inventar historial.
- Cierre: enlaces a PR y `git shortlog` con los tres nombres.

**P0-06 · Requisitos abiertos, cerrados o declarados**
- Estado: **revisión 2026-12-13.** Se cerraron con prueba RF-006/RN-001, RF-023, RF-030, RF-035/HU-24, RNF-002, RF-012/HU-09, RF-021/HU-19 y HU-03. Se declararon operativos RNF-001, RNF-010, RNF-013 y RNF-018; RNF-015 quedó parcial declarado y RF-002 fuera de alcance.
- Evidencia: `docs/verification/cierre-requisitos-2026-12-13.md`.
- Pendiente: emitir el certificado TLS y ejecutar las verificaciones operativas en AWS; la RTM ya está en 100/110 verificados y 10 declarados.
- Impacto: la presentación debe decir "cerrado/declarado", no "todo funciona".
- Cierre: RTM actualizada y pruebas nuevas en verde.

## 4. Hallazgos altos P1

**P1-01 · Configuración insegura por defecto**
- `config/settings.py` usa `DEBUG = env_bool("DEBUG", True)` y `SECRET_KEY = env("SECRET_KEY")` sin valor por defecto seguro.
- `PRODUCCION_SEGURA` está apagado por defecto; el `.env` local no lo activa.
- Riesgo: un despliegue sin `.env` completo arranca en modo debug o falla de forma poco clara.
- Corrección: fallar cerrado en producción y documentar el `.env` mínimo.

**P1-02 · `check --deploy` no corre en CI**
- Evidencia: `scripts/verificar.sh` corre `manage.py check`, migraciones, `ruff`, interfaz, trazabilidad, `pytest` y smoke; no corre `check --deploy`.
- Evidencia: `scripts/verificar_calidad.py` corre `manage.py check` y `pip_audit`, no `check --deploy`.
- Riesgo: los errores de producción no se detectan hasta el despliegue.
- Corrección: agregar un paso con `DJANGO_SETTINGS_MODULE` de producción y `DEBUG=False`.

**P1-03 · Rate limit con caché local**
- Evidencia: `apps/common/ratelimit.py` usa `django.core.cache.cache`; `config/settings.py` no declara `CACHES`.
- Con la caché por defecto, cada worker de gunicorn tiene su propio contador.
- Riesgo: el límite se diluye con varios workers.
- Corrección: configurar una caché compartida (Redis o MariaDB) y probar con dos workers.

**P1-04 · Evidencias sin antivirus ni retención**
- Evidencia: `MEDIA_ROOT` es local; `docs/architecture/arquitectura.md` reconoce que falta antivirus y retención.
- Riesgo: un archivo malicioso o una evidencia vieja sin política.
- Corrección: escaneo, cuarentena, retención y borrado documentados; o declararlo fuera de alcance.

**P1-05 · Pruebas solo sobre SQLite**
- Evidencia: `scripts/verificar.sh` crea `settings_verif` con SQLite temporal.
- Riesgo: diferencias de MariaDB en constraints, collation, transacciones y `utf8mb4`.
- Corrección: job de CI contra MariaDB y una corrida documentada.

**P1-06 · Sin pruebas E2E ni móviles reales**
- Evidencia: Android solo tiene `ExampleUnitTest.kt` y `ExampleInstrumentedTest.kt`.
- Evidencia: no hay suite de navegador.
- Riesgo: los flujos críticos se prueban por partes, no de punta a punta.
- Corrección: un E2E de login, alta de atención, compromiso, evidencia y aprobación.

**P1-07 · OWASP evaluado, con ejecución pendiente**
- Estado: `docs/entrega/plan-pruebas.md` contiene A01–A10 con control, evidencia y conclusión; A01, A03, A04 y A10 están cubiertos; el resto es parcial o pendiente.
- Riesgo: la pauta pide pruebas básicas de seguridad basadas en OWASP Top 10.
- Corrección: ejecutar y capturar los casos parciales; no afirmar pentest.

**P1-08 · Documentación inconsistente**
- `PLAN.md` dice que la app "no está hecha" y que es un esqueleto parcial, cuando el repositorio tiene 216 pruebas y módulos operativos.
- La revisión 2026-12-13 confirma 216 pruebas; el baseline histórico es 153 y la cifra de 131 quedó obsoleta.
- `README.md` raíz aún marca "Dashboard por rol — Parcial"; `docs/README.md` ya refleja el estado implementado y la semilla sintética.
- `docs/README.md` ya no presenta la Fase 5 como siguiente; quedó documentada como hecha.
- Riesgo: un lector externo no sabe qué versión es la verdad.
- Corrección: una sola fuente de estado; actualizar la tabla del README raíz y commitear.

**P1-09 · Manual de configuración incompleto**
- Falta tabla de versiones, requisitos de hardware y software, dependencias del sistema, variables de entorno de ejemplo, configuración de MariaDB, migraciones, datos de prueba, despliegue AWS paso a paso y verificación.
- Falta la URL pública en el manual.
- Corrección: completar `docs/manuals/manuales.md` o separar instalación y usuario.

**P1-10 · Sin respaldo, monitoreo ni disponibilidad**
- RNF-001, RNF-010 y RNF-018 están ausentes.
- No hay health check, alerta, backup ni restauración probada.
- Corrección: script de respaldo, restauración documentada y monitoreo mínimo.

## 5. Hallazgos medios P2

- `drf-spectacular` no infiere serializer en tres vistas IoT; el esquema las ignora.
- Hay seis warnings de pytest que no se revisan.
- El smoke genera trazas de `PermissionDenied` esperadas; en producción ensucian el log.
- `STATIC_ROOT` vive dentro del repositorio y Apache sirve desde otra ruta; el `sudo cp` es frágil.
- No hay `CONN_MAX_AGE` ni configuración de pooling para MariaDB.
- El correo por defecto es consola; en producción depende de SMTP y entregabilidad.
- `IOT_DEVICE_TOKEN` vacío deja endpoints de dispositivo abiertos en desarrollo; hay que verificar producción.
- No hay diagrama de clases ni diagrama de despliegue.
- No hay matriz formal de navegadores ni de resoluciones.
- No hay versión de API v2 ni política de deprecación; para el alcance actual es aceptable.

## 6. Lo que sí está bien y conviene defender

- La separación de capas del dominio SGR es real, no decorativa.
- El cálculo de avance, semáforo, meta al día y ajustes está aislado y probado.
- El RBAC por rol y cargo, con alcance por delegación, es uno de los puntos más fuertes.
- El borrado lógico, las referencias visibles y la recuperación de registros están bien resueltos.
- La puerta `scripts/verificar.sh` es una buena práctica poco común en proyectos de curso.
- La galería `/ui/` y el barrido de formularios y listados muestran disciplina de interfaz.
- La documentación de requisitos es honesta; eso vale más que un "100 %" inventado.
- El sistema está desplegado y responde; no es una maqueta local.

## 7. Preguntas que la comisión hará y hoy duelen

- "Muéstreme la verificación desde la aplicación móvil." La carga de evidencia sí se puede; la cola de verificación aún no.
- "¿Por qué el navegador dice que el certificado no es confiable?" Hoy no hay buena respuesta.
- "¿Por qué todos los commits son de una persona?" Hoy no hay evidencia de los otros integrantes.
- "¿Cuál es el diagrama de clases?" Hoy no existe.
- "¿Qué requisitos quedaron parciales y por qué?" Hay respuesta, pero el guion no la tiene.
- "¿Cómo probaron seguridad?" Hay controles, pero no un plan OWASP.
- "¿Cómo se recupera la base si se cae?" No hay respaldo probado.
- "¿La app móvil es la del SGR o la del condominio?" Tiene SGR (compromisos y cierre) y un módulo IoT separado; falta la verificación.

## 8. Orden de corrección

**Primero, en 24 horas**
- Cerrar la migración documental: commitear `docs/` y actualizar los enlaces residuales de los documentos históricos.
- Congelar datos de demo y usuarios.
- Grabar un video de respaldo de la demo web.
- Emitir certificado válido o conseguir dominio.

**Segundo, antes del informe**
- Implementar o decidir el flujo móvil SGR.
- Tomar capturas de la versión final.
- Redactar el plan de pruebas y la sección OWASP.
- Crear el diagrama de clases.
- Completar manuales.

**Tercero, antes de la presentación**
- Ensayar el guion de 10 minutos con cronómetro.
- Repartir bloques y preguntas.
- Verificar la URL, los usuarios y el APK release.
- Tener video, capturas y PDF fuera de línea.

## 9. Criterio de "listo para entregar"

- Cero P0 abiertos.
- `git status` limpio en `main`.
- `VERIFICACIÓN OK` en la última corrida.
- `check --deploy` sin hallazgos críticos.
- URL sin advertencia de certificado.
- Demo web y móvil de punta a punta.
- Informe PDF con doce secciones y anexos.
- Plan de pruebas con exitosos, fallidos y no ejecutados.
- OWASP A01–A10 con evidencia.
- Evidencia de colaboración de los tres integrantes.
- Ensayo cronometrado bajo 10 minutos.
