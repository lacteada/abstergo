# Sistema Municipal de Atención Ciudadana — Visión y Especificación

Documento rector del proyecto `abstergo`. Reemplaza a cualquier referencia de
planificación anterior: el proyecto se documenta como una unidad independiente.

- Fecha: 5 de octubre de 2026.
- Base de código: `/home/lct/code/ina/backend/abstergo` (Django + MariaDB).
- Estado: el modelo v2 y las reglas transversales están implementados. Lo que
  falta vive en `PLAN.md`.

---

## 1. Qué es

Un sistema para que una municipalidad registre la atención a vecinos, administre
sus delegaciones y mantenga la información personal bajo la Ley 21.719.

- El proyecto se construye sobre la base ya existente, no en un repositorio nuevo.
- El interés está en el modelo de datos: modular, fácil de extender, con
  orientación a objetos y la mínima complejidad que cumpla.
- No se reutiliza ni se referencia el trabajo de evaluaciones previas.

---

## 2. Alcance

**Dentro**

- Rework de los mantenedores: validación por expresión regular, confirmación y
  mensajes con SweetAlert, paginación y exportación a Excel.
- Modelo de datos v2: nueva tabla de atención, responsable en la delegación y
  las tablas que exige la Ley 21.719.
- Rol Funcionario: flujo "Crear Atención" con búsqueda de vecino e historial.
- Dashboard personalizado por rol, con estadísticas y accesos según el rol.
- Adecuación a la Ley 21.719 (Ley de Protección de Datos Personales).
- Matriz SGR: períodos, indicadores, metas, ponderadores, semáforo y tableros
  (`apps/sgr`, `documento_tecnico.md` §20).

**Fuera (por ahora)**

- Módulo Reportes. La API REST ya está implementada (`documento_tecnico.md` §18).

> Actualizado 2026-11-15: el cumplimiento de tareas y metas trimestrales **sí**
> está en alcance; lo implementa el módulo SGR.

---

## 3. Roles y permisos

Los roles se mantienen. `Rol` suma un `codigo` único y estable, para que el código
identifique el rol sin depender del nombre, que es editable.

- `admin` de Django sigue siendo el administrador del sistema, aparte del front.
- El rol Funcionario habilita el flujo "Crear Atención" y el historial de vecinos.
- El resto de roles solo ve los módulos que le correspondan en el dashboard.
- El código ramifica por `rol.codigo`, nunca por `rol.nombre`.
- El **cargo** (`Cargo`) es el puesto funcional dentro de la delegación: un
  catálogo global aparte del rol. Suma permisos al rol y el permiso se resuelve
  por unión (rol o cargo). Las funciones de cada cargo viven en
  `documentacion/descriptor_cargos_delegaciones.md`.

---

## 4. Modelo de datos v2

Principios de diseño.

- Una tabla por concepto; sin campos que mezclen responsabilidades.
- Llaves foráneas en `PROTECT` o `SET_NULL`, nunca en cascada.
- Borrado lógico en toda tabla de negocio (`eliminado`), salvo donde se indique.
- Cada tabla nueva que sea catálogo hereda de `BorradoLogico` en `apps/common`.

### 4.1 Tablas existentes (se conservan)

- `Rol`: nombre único, descripción.
- `Cargo`: nombre único, descripción (puesto funcional de la delegación).
- `Usuario`: correo como identificador, rol, cargo y delegación, activo/inactivo.
- `Delegacion`: código único, nombre, dirección, comuna.
- `Meta`: nombre, descripción, delegación.
- `TipoAtencion`: nombre, descripción.
- `SubAtencion`: nombre, tipo de atención.
- `Vecino`: nombre, RUT único, dirección, teléfono, territorio, tipo de gestión,
  estado.

### 4.2 Cambios a tablas existentes

- `Delegacion` suma `responsable`: FK a `Usuario`, `PROTECT`, un solo delegado.
- `Usuario` suma `cargo`: FK a `Cargo`, `PROTECT`, opcional. El rol es el acceso
  y el cargo el puesto funcional; el permiso se resuelve por unión de ambos.
- `Rol` suma `codigo`: único y estable, para ramificar por rol sin depender del nombre.
- En el formulario de delegación se pide nombre y responsable.
- `Delegacion.responsable` se rotula "Delegado(a)" en la interfaz, para no
  confundirlo con el Delegado de Protección de Datos de la ley.

### 4.3 Tablas nuevas — operación

**Atencion**

- `vecino`: FK a `Vecino`, `PROTECT`.
- `tipo_atencion`: FK a `TipoAtencion`, `PROTECT`.
- `sub_atencion`: FK a `SubAtencion`, `PROTECT`, opcional.
- `delegacion`: FK a `Delegacion`, `PROTECT`.
- `funcionario`: FK a `Usuario`, `PROTECT`.
- `fecha`: fecha y hora de la atención.
- `motivo`: texto breve.
- `detalle`: texto libre.
- `estado`: ingresada, en proceso, cerrada, derivada.
- `canal`: presencial, teléfono, web, opcional.

El historial de un vecino es una consulta, no una tabla aparte: se piden las
`Atencion` de ese `Vecino` y se muestran ordenadas por fecha.

### 4.4 Tablas nuevas — Ley 21.719

**ActividadTratamiento** (registro de actividades, RAT)

- `nombre`, `finalidad`, `base_licitud`, `categorias_datos`.
- `destinatarios`, `plazo_conservacion_dias`, `medidas_seguridad`.
- `responsable`: FK a `Usuario`.

**SolicitudTitular** (derechos ARCOP + bloqueo)

- `vecino`: FK a `Vecino`, `PROTECT`.
- `tipo`: acceso, rectificación, supresión, oposición, portabilidad, bloqueo.
- `fecha_solicitud`, `fecha_limite` (solicitud + 30 días corridos).
- `estado`, `fecha_respuesta`, `detalle`, `respondido_por` FK a `Usuario`.

**IncidenteSeguridad** (vulneraciones)

- `fecha_deteccion`, `descripcion`, `datos_afectados`, `gravedad`.
- `notificado_apdp` y `fecha_notificacion_apdp`.
- `notificado_titulares`.

**RegistroAuditoria** (accountability y acceso)

- `usuario`, `accion`, `tabla`, `objeto_id`, `fecha`, `ip`, `detalle`.
- Registra siempre las escrituras (crear, editar, eliminar).
- Registra además los accesos y exportaciones que expongan `Vecino` o `Atencion`,
  que son datos personales.

**Consentimiento** (solo si un tratamiento se funda en consentimiento)

- `vecino`, `actividad`, `otorgado`, `fecha`, `version_politica`, `revocado`.

### 4.5 Relaciones nuevas

- `Delegacion` 1 —— N `Atencion`.
- `Vecino` 1 —— N `Atencion`.
- `Usuario` 1 —— N `Atencion` (funcionario).
- `Usuario` 1 —— N `Delegacion` (responsable).
- `Vecino` 1 —— N `SolicitudTitular`.
- `Usuario` 1 —— N `RegistroAuditoria`.

---

## 5. Cumplimiento Ley 21.719

### 5.1 Contexto

- Ley 21.719, publicada el 13-dic-2024, vigencia plena el 1-dic-2026.
- Aplica a los órganos públicos, incluidas las municipalidades.
- Para un órgano público la base de licitud habitual es el cumplimiento de un
  deber legal o el ejercicio de funciones, no el consentimiento. El
  consentimiento se guarda solo cuando corresponde.
- La situación socioeconómica y los datos de salud son sensibles: el `motivo` y
  el `detalle` de una atención pueden contenerlos.

### 5.2 Mapeo obligación — implementación

- Registro de actividades: tabla `ActividadTratamiento`.
- Base de licitud por tratamiento: campo `base_licitud` en `ActividadTratamiento`.
- Derechos ARCOP + bloqueo: tabla `SolicitudTitular`, con plazo de 30 días.
- Seguridad y brechas: tabla `IncidenteSeguridad` y medidas técnicas.
- Accountability: tabla `RegistroAuditoria`.
- Informar al titular: política de privacidad enlazada en el login y en el sitio.
- Minimización: `Vecino` conserva solo los campos necesarios.
- Plazo de conservación: `plazo_conservacion_dias` por actividad.

### 5.3 Mínimo viable y opcional

Mínimo para poder sostener cumplimiento.

- `SolicitudTitular`, `RegistroAuditoria`, `IncidenteSeguridad`.
- `ActividadTratamiento` con base de licitud y plazo de conservación.
- Política de privacidad publicada y enlazada.
- Acceso al sistema por rol y sobre HTTPS.

Opcional, según se decida.

- `Consentimiento`, si algún tratamiento se funda en él.
- Bloqueo temporal como estado de la solicitud.
- Notificación automática de brechas.

---

## 6. Reglas de negocio transversales

Todas las reglas viven una sola vez en `apps/common` y las heredan los siete
mantenedores y los módulos nuevos.

### 6.1 Validación por expresión regular

Cada campo de entrada se valida en el formulario y, cuando aplica, en el modelo.

```text
RUT            ^\d{7,8}-[\dkK]$          + validación dígito verificador (módulo 11)
Nombre         ^[A-Za-zÁÉÍÓÚÑáéíóúñÜü' -]{2,60}$
Email          ^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$
Teléfono       entre 8 y 13 dígitos (^\d{8,13}$, tras quitar separadores)
Dirección      ^[A-Za-z0-9ÁÉÍÓÚÑáéíóúñ°#.,\- ]{5,200}$
Comuna         ^[A-Za-zÁÉÍÓÚÑáéíóúñ' ]{3,80}$
Código         letras, números y guiones (^[A-Za-z0-9-]{2,40}$)
Catálogo       ^.{2,120}$
OTP            ^\d{6}$
```

- El RUT se normaliza (sin puntos, con guion) antes de validar y de buscar.
- El dígito verificador se calcula por módulo 11; un RUT con DV inválido se rechaza.

### 6.2 SweetAlert, modales e iconos

- Confirmación antes de eliminar cualquier registro.
- Aviso de éxito o de error tras crear, editar o eliminar.
- Los errores de validación se muestran en el formulario y, si son generales,
  también con SweetAlert.
- Alta y edición de los mantenedores se abren en un modal (`<dialog>` nativo),
  no en una página aparte: el formulario se pide por `fetch` con el encabezado
  `X-Modal: 1` y la vista devuelve el fragmento (`modal/formulario.html`); sin
  ese encabezado sirve la página completa, que es el respaldo sin JavaScript.
- Al guardar no se recarga: se refrescan las filas, el contador y el paginador
  del listado, y el aviso se muestra como toast.
- Los botones de las tablas y del CRUD son iconos SVG (partials en
  `templates/iconos/`), con `title` y `aria-label`.
- "Crear Atención" (buscar vecino, ver su historial y el formulario) también vive
  en el modal: su buscador y la elección del vecino recargan el diálogo, no la página.
- La librería se vendoriza en `static/js` para no depender de un CDN.

### 6.3 Paginación

- Listados paginados con un **selector de filas por página** (`?por=`): 8, 16,
  32 o 64. Por defecto, 8 filas por página.
- Controles de página al pie, junto al contador de registros.
- La búsqueda y el tamaño de página se conservan al cambiar de página.

### 6.4 Exportación a Excel

- Formato `.xlsx`, generado con `openpyxl`.
- Un `ExportarExcelMixin` (en `apps/common/vistas_base.py`) que reutiliza el
  mismo `get_queryset()` de la vista.
- Respeta el filtro de búsqueda y exporta todas las páginas, no solo la actual.
- Sin búsqueda: exporta todos los registros.
- Con búsqueda: exporta todos los registros que calzan con el filtro.
- El botón "Exportar" va junto al de "Nuevo" en la cabecera del listado.

### 6.5 Búsqueda de vecino

- Un solo campo: por RUT (normalizado) o por nombre y apellido.
- El resultado muestra los datos del vecino y su historial; si no existe, se
  ofrece crearlo y se vuelve a Crear Atención con el vecino ya elegido.

### 6.6 Flujo y usabilidad

- Los campos de fecha usan un **calendario** (flatpickr local) y los campos que
  eligen de una lista de la base tienen **buscador**; ambos son centrales, así que
  valen para todos los formularios.
- Las **acciones** de cada fila son botones y su **pop-up no se cierra al hacer clic
  fuera** (solo con el botón o Escape), para no perder lo escrito.
- La **directiva** de una organización son **personas reales**: vecinos con RUT. En
  el mismo formulario se busca el vecino o se crea si no existe.
- El **paso al tubo es manual**: atención, carta y actividad tienen un botón
  «Enviar al tubo»; nada entra solo. El **kanban** permite arrastrar y ordenar las
  tarjetas sin recargar la página.
- Las **cartas** se clasifican por tipo (correspondencia, felicitación, regaño).
- El **período activo** se muestra siempre en la barra superior y se elige desde
  ahí; el **tablero SGR** del período es visible en el panel de inicio.

### 6.7 Cierre de compromiso y verificación de evidencias

- **La evidencia se adjunta al cerrar el compromiso**, no al registrar la
  actividad. Es uno de varios tipos de archivo (imagen, PDF, Office, texto, video
  o audio), o un vínculo.
- El flujo del compromiso es `ingresada → pendiente → en_proceso →
  por_verificar → realizada`. Pasar a «Por verificar» exige la evidencia; solo el
  **verificador** puede dar el paso a «Realizada».
- Si el verificador **rechaza o pide corrección**, el compromiso vuelve a «En
  proceso» para rehacerlo. Quien registra no valida su propia evidencia.
- El verificador tiene una **cola simple** (`/tubo/por-verificar/`) con lo que está
  a la espera de revisión.

### 6.8 Metas, límites de puntaje y tableros por rol

- Las **metas** se asignan por período, área e indicador, y pueden ser **generales
  o de un funcionario específico** de la delegación.
- El período fija sus **límites de puntaje**: cuántos reclamos y felicitaciones
  cuentan, cuánto vale cada uno, y un tope de ajuste neto. La resta o suma de
  puntaje por reclamos y recomendaciones nunca excede ese tope.
- Cada rol tiene su **tablero**: el delegado ve su delegación; el coordinador, la
  consola de configuración de períodos y metas; el verificador, la cola de
  evidencias; y el funcionario, su ficha, sus metas y su kanban.

---

## 7. Flujo "Crear Atención" (rol Funcionario)

1. El funcionario entra a "Crear Atención".
2. Un solo campo busca por RUT, nombre o apellido.
3. Si el vecino existe, se muestran sus datos y su historial de atenciones.
4. Con el vecino a la vista, el funcionario completa tipo, subatención, motivo y
   detalle, y registra la atención.
5. Si no existe, se ofrece agregarlo; al guardarlo se vuelve a Crear Atención con
   el vecino ya elegido.
6. La **atención** queda asociada a la delegación del funcionario o, si no tiene
   una, al territorio del vecino. El vecino no se modifica.

---

## 8. Plan por fases

- Fase A — Modelo v2. `Atencion`, `Delegacion.responsable` y tablas de la ley,
  con migraciones y registro en el Admin.
- Fase B — Reglas transversales. Mixin de regex, paginación, SweetAlert y export
  a Excel, una sola vez en `apps/common`.
- Fase C — Mantenedores. Se aplican las reglas a los siete CRUD, y la delegación
  pasa a pedir nombre y responsable.
- Fase D — Crear Atención. Flujo del funcionario e historial de vecino.
- Fase E — Ley 21.719. Registro ARCOP, auditoría, incidentes y política de
  privacidad.
- Fase F — Dashboard por rol. Estadísticas y accesos según el rol. Es lo último
  porque todavía no hay datos que mostrar. No incluye cumplimiento trimestral.

---

## 9. Decisiones

- Identificación de rol: `Rol` suma `codigo` estable y el código ramifica por él.
- `RegistroAuditoria`: escrituras siempre, más accesos y exportaciones a `Vecino`
  y `Atencion`.
- Tablas de la ley: se exponen solo en el Admin, no como CRUD del front.
- `SolicitudTitular`: la gestiona solo el administrador.
- SweetAlert: vendorizado en `static/js`.

---

## 10. Fuentes

- Ley 21.719, texto oficial: <https://www.bcn.cl/leychile/navegar?idNorma=1209272>
- EIPD Chile, explicación de la ley: <https://eipd.cl/ley-21719-explicada>
- PrivacidadWeb, guía 2026: <https://www.privacidadweb.cl/aprende/ley-21719>


## Seguridad y calidad demostrables del 25 de noviembre de 2026
Base de trabajo: origin/main 164eef7. No se trasladan automáticamente los dos commits locales anteriores, porque el usuario declaró al repositorio remoto como fuente actual.

- RNF-003/R9: segundo factor TOTP optativo por cuenta, con alta confirmada por contraseña y código, QR generado localmente, semilla cifrada mediante Fernet y ocho recuperaciones con hash de un solo uso. Clave independiente MFA_ENCRYPTION_KEY. Bloqueo persistente de cinco minutos tras cinco fallos; rechazo de pasos TOTP ya consumidos. No hay generación de códigos en la pantalla de acceso.
- La web crea la sesión solo después del factor. El acceso alternativo del Admin redirige al flujo general. API login admite otp cuando la cuenta tiene MFA; JWT, refresh y sesiones API comprueban la versión de la credencial. Altas y bajas invalidan credenciales anteriores; cambios de contraseña revocan JWT mediante CHECK_REVOKE_TOKEN.
- Registro privado de activación, desactivación, rechazos, bloqueos y accesos del propio usuario. Nunca guarda contraseñas, semillas ni códigos. Las páginas sensibles llevan no-store. La baja exige contraseña más TOTP o recuperación.
- Corrección de aislamiento: si un perfil territorial no tiene delegación autorizada, acotar devuelve un queryset vacío. Conserva el alcance global de admin/coordinador.
- Calidad: /calidad/ solo para admin/coordinador, accesible desde el menú. Consume un reporte JSON firmado, verifica la huella del código, muestra ejecución, revisión, duración, pruebas y fallos; rechaza contenido alterado y advierte diferencias de código o antigüedad. No ejecuta comandos desde HTTP ni inventa resultados.
- scripts/verificar_calidad.py ejecuta check, comprobación/aplicación de migraciones, carga de catálogos, Ruff, pytest/JUnit, pip-audit y el bloque smoke oficial sobre SQLite temporal. Requiere requirements-dev.txt. Logs y reportes en var/ (ignorado). La firma usa SECRET_KEY del entorno que mostrará el reporte; la evidencia de CI se conserva como artefacto y debe regenerarse con la configuración del destino antes de publicarse en ese panel.
- Criterios seleccionados del modelo ISO/IEC 25010:2023: adecuación funcional (flujos y validaciones), fiabilidad (regresión y migraciones), mantenibilidad (análisis estático y comprobación reproducible) y seguridad (MFA, permisos, CSRF y revocación). Es una evaluación parcial del producto, no una certificación ni conformidad integral con ISO.
- Migración cuentas/0009: SegundoFactor y EventoAcceso. Los usuarios existentes siguen sin MFA hasta vincular un autenticador. No existe un reinicio de MFA por correo ni una puerta de omisión; conservar recuperaciones y respaldar la llave. Producción necesita HTTPS válido, reloj sincronizado, DEBUG=False y caché compartida para el límite general por IP. La comprobación --deploy incorpora cuentas.E001 si falta una llave MFA válida.


### Verificación observada de seguridad y calidad
148 pruebas aprobadas, cero fallos y errores. Ocho comprobaciones aprobadas, incluida auditoría de dependencias sin vulnerabilidades conocidas y smoke oficial. Validación visual del desafío, rechazo de código, acceso válido, estado de MFA y panel; descarga JSON comprobada. Evidencias en documentacion/evidencias/seguridad_calidad y guía en documentacion/seguridad_calidad.md. Bash no ejecutado en Windows: descarga/ejecución de Git portable rechazada por revisión automática; se ejecutó la puerta Python y el mismo bloque smoke original. Implementación f5e4570 publicada en main con Demiannnn18; GitHub Actions 45665505999 aprobó Bash, evidencia de calidad y artefactos con 148 pruebas. Se actualiza upload-artifact a v7.0.2 para retirar el aviso de Node 20. AWS sigue pendiente por falta de llave SSH.
