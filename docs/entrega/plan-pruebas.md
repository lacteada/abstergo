# Plan de pruebas y OWASP Top 10

- Fecha: 2026-12-13.
- Alcance: backend Django, API v1, web y app Android del tubo del funcionario.
- Base automatizada: `bash scripts/verificar.sh` → **216 pruebas**, `ruff` y smoke; interfaz y trazabilidad son opcionales.
- Convención: **A** = automatizado; **M** = manual; **P** = pendiente de captura/evidencia.
- Entorno automatizado: SQLite temporal fuera del repositorio, sin MariaDB local.
- Entorno manual: demo con `admin@demo.cl`, `paula.munoz@demo.cl`, `camila.rojas@demo.cl` y `rodrigo.salinas@demo.cl`, contraseña de `USUARIOS_PASSWORD_INICIAL`.

## 1. Matriz de casos

| ID | Módulo | Objetivo | Evidencia | Estado |
|---|---|---|---|---|
| A01 | Autenticación | Login web válido e inválido | `apps/common/test_web.py` | A · aprobado |
| A02 | Autenticación | Login API con JWT | `apps/api/tests.py::test_login_y_me` | A · aprobado |
| A03 | Autenticación | MFA obligatorio y token previo rechazado | `apps/cuentas/test_mfa.py` | A · aprobado |
| A04 | Autenticación | Recuperación, código y nueva contraseña | `verificar.sh` smoke | A · aprobado |
| A05 | Autenticación | Logout revoca refresh | `apps/api/tests.py` | A · aprobado |
| A06 | Autenticación | Cambio de contraseña revoca tokens | `apps/cuentas/test_mfa.py` | A · aprobado |
| P01 | Permisos | Admin lee y escribe todos los módulos | `apps/common/tests.py` | A · aprobado |
| P02 | Permisos | Coordinador lee todo y no valida evidencias | `apps/common/tests.py` | A · aprobado |
| P03 | Permisos | Delegado gestiona su delegación sin usuarios/roles | `apps/common/tests.py` | A · aprobado |
| P04 | Permisos | Gestor social crea atención y caso social | `apps/atenciones/tests.py`, `apps/casos/tests.py` | A · aprobado |
| P05 | Permisos | Funcionario raso no crea atenciones ni casos | `apps/common/tests.py` | A · aprobado |
| P06 | Permisos | Verificador valida y lee contexto | `apps/api/tests.py`, `apps/tubo/tests.py` | A · aprobado |
| P07 | Permisos | Consulta solo lee | `apps/common/tests.py` | A · aprobado |
| P08 | Permisos | Acceso horizontal acotado a delegación | `apps/api/tests.py`, `verificar.sh` | A · aprobado |
| P09 | Permisos | Acciones ocultas sin escritura | `apps/common/tests.py` | A · aprobado |
| P10 | Permisos | Quien registra no valida su evidencia | `apps/tubo/tests.py`, `apps/api/tests.py` | A · aprobado |
| C01 | Ciudadanos | Alta de vecino y RUT único | `apps/ciudadanos/tests.py` | A · aprobado |
| C02 | Ciudadanos | Búsqueda por nombre/RUT | `apps/ciudadanos/tests.py` | A · aprobado |
| C03 | Atenciones | Alta de atención con tipo/subtipo | `apps/atenciones/tests.py` | A · aprobado |
| C04 | Atenciones | Catálogo de tipos y subtipos | `apps/catalogos/tests.py` | A · aprobado |
| C05 | Casos | Caso social con tres gestiones | `apps/atenciones/tests.py` | A · aprobado |
| C06 | Casos | Cuarta gestión rechazada | `apps/atenciones/tests.py` | A · aprobado |
| C07 | Casos | Ficha del caso muestra gestiones e hitos | `apps/casos/tests.py` | A · aprobado |
| C08 | Casos | Llamada preventiva y cierre | `apps/casos/tests.py` | A · aprobado |
| S01 | SGR | Período activo y cierre | `apps/sgr/tests.py` | A · aprobado |
| S02 | SGR | Área por cargo y responsable | `apps/sgr/tests.py` | A · aprobado |
| S03 | SGR | Indicador y ponderador | `apps/sgr/tests.py` | A · aprobado |
| S04 | SGR | Meta por área y por funcionario | `apps/sgr/tests.py` | A · aprobado |
| S05 | SGR | Registro de gestión y avance | `apps/sgr/tests.py` | A · aprobado |
| S06 | SGR | Topes de ítem y total | `apps/sgr/tests.py` | A · aprobado |
| S07 | SGR | Ejemplo del cliente `2.944` | `apps/sgr/test_informes.py` | A · aprobado |
| S08 | SGR | Pestañas por cargo y funcionario | `apps/sgr/test_informes.py` | A · aprobado |
| S09 | SGR | Exportación Excel con columnas del cliente | `apps/sgr/test_informes.py` | A · aprobado |
| S10 | SGR | Semáforo y resumen de delegación | `apps/sgr/test_informes.py` | A · aprobado |
| T01 | Tubo | Alta de compromiso | `apps/tubo/tests.py` | A · aprobado |
| T02 | Tubo | Mover estado y registrar historial | `apps/tubo/tests.py` | A · aprobado |
| T03 | Tubo | Cerrar con evidencia | `apps/tubo/tests.py` | A · aprobado |
| T04 | Tubo | Aprobar evidencia ajena | `apps/tubo/tests.py`, `apps/api/tests.py` | A · aprobado |
| T05 | Tubo | Rechazar evidencia y volver a proceso | `apps/tubo/tests.py` | A · aprobado |
| T06 | Tubo | Revisión propia devuelve 403 | `apps/tubo/tests.py`, `apps/api/tests.py` | A · aprobado |
| T07 | Tubo | “Mis compromisos” filtra por responsable | `apps/tubo/tests.py` | A · aprobado |
| T08 | Tubo | Agenda colectiva acotada | `apps/tubo/tests.py` | A · aprobado |
| T09 | Tubo | Cartas y kanban | `apps/tubo/test_cartas.py` | A · aprobado |
| AP01 | API | Esquema OpenAPI disponible | `verificar.sh` smoke | A · aprobado |
| AP02 | API | `/auth/me/` devuelve rol y módulos | `apps/api/tests.py` | A · aprobado |
| AP03 | API | Resumen SGR calculado | `apps/api/tests.py` | A · aprobado |
| AP04 | API | Revisión de tarea por verificador | `apps/api/tests.py` | A · aprobado |
| AP05 | API | Sin token devuelve 401 | `verificar.sh` smoke | A · aprobado |
| U01 | UI | Navegación por rol y shell del cliente | M · P |
| U02 | UI | Foco visible y teclado | M · P |
| U03 | UI | Estados vacíos y errores | M · P |
| U04 | UI | Responsive y zoom 200 % | M · P |
| U05 | Móvil | Dashboard y tubo del funcionario | `./gradlew assembleDebug` | M · P |

## 2. Fallos reales, corrección y retesteo

- **Falló**: al restringir atenciones por cargo, tres pruebas de `apps/atenciones` usaban un funcionario sin cargo.
  - Corrección: la fixture `crear_usuario` acepta `cargo`; las pruebas usan `apoyo-administrativo`.
  - Retesteo: 87 pruebas del bloque, luego 216 en la puerta completa.
- **Falló**: la API `review` exigía `tasks` de escritura y el verificador no lo tenía.
  - Corrección: `TareaTuboViewSet.get_permissions` autoriza la acción con `validation`.
  - Retesteo: pruebas de aprobación y rechazo de evidencia ajena.
- **Falló**: la auto-validación no se ejecutaba al crear `Validacion` con `objects.create`.
  - Corrección: `full_clean()` en web/API y comparación de autor, responsable y registro.
  - Retesteo: 403 en web y API; cero validaciones creadas.
- **Falló**: el cargo `delegado` duplicaba el rol y ampliaba permisos de otros roles.
  - Corrección: se eliminó el cargo, se conservó el rol; migración `sgr/0013` y guardas en modelo/API.
  - Retesteo: rol delegado conserva escrituras; cargo delegado no se puede crear.

## 3. OWASP Top 10

| Control | Evidencia | Conclusión |
|---|---|---|
| A01 Control de acceso | Matriz rol/cargo, pruebas de permisos, acotamiento por delegación | Cubierto |
| A02 Fallas criptográficas | MFA, TLS pendiente, contraseñas con hasher de Django | Parcial: TLS es P0 |
| A03 Inyección | ORM, validadores, sin SQL crudo en vistas | Cubierto |
| A04 Diseño inseguro | Separación registrar/validar, auto-validación bloqueada | Cubierto |
| A05 Mala configuración | `DEBUG`, `SECURE_*`, `check --deploy` no corre en CI | Parcial |
| A06 Componentes vulnerables | Dependencias fijadas; falta `pip audit` | Pendiente |
| A07 Fallas de autenticación | MFA, bloqueo por intentos, rate limit local | Parcial: caché compartida pendiente |
| A08 Integridad de datos | Evidencias con huella, validación y auditoría | Parcial: antivirus/retención pendiente |
| A09 Registro y monitoreo | Eventos de acceso y auditoría; falta monitoreo | Parcial |
| A10 SSRF | Sin llamadas salientes controladas por usuario | Cubierto |

## 4. Criterio de cierre

- 40 casos documentados: cumplido en esta matriz.
- 3 fallos con corrección y retesteo: cuatro documentados.
- OWASP A01–A10 con control y conclusión: cumplido; los parciales quedan como P0/P1.
- Capturas de los casos manuales: pendientes.
- Este plan se actualiza con el resultado de cada corrida y la captura correspondiente.
