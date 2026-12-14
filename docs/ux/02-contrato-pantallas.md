# Contrato de pantallas — SGR Abstergo

- Fecha: 2026-12-13.
- Alcance: cinco roles operativos; `consulta` fuera.
- Fuente de rutas: `apps/*/urls.py`.
- Fuente de navegación: `apps/common/menu.py`.
- Fuente visual: `templates/`, `static/css/tokens.css`, `static/css/componentes.css` y la galería `/ui/`.
- Regla: cada pantalla declara una tarea principal, un permiso y un estado vacío.

## 1. Inventario por rol

**Funcionario**
- `/` · Inicio · Mi jornada.
- `/sgr/registros/nuevo/` · Registrar actividad.
- `/sgr/registros/` · Mis actividades.
- `/tubo/` · Mis compromisos o compromisos de la delegación.
- `/tubo/tareas/<pk>/cerrar/` · Cerrar con evidencia.
- `/mi-ficha/` · Mi avance.
- `/atenciones/crear/` · Registrar atención.
- `/sgr/evidencias/` · Mis evidencias.

**Delegado**
- `/` · Inicio · Mi delegación.
- `/tablero/` · Tablero de la delegación.
- `/tubo/` y `/tubo/tareas/` · Compromisos.
- `/tubo/tareas/nueva/` · Nuevo compromiso.
- `/tubo/agenda/` · Agenda.
- `/atenciones/crear/` · Registrar atención.
- `/vecinos/` · Vecinos.
- `/organizaciones/` · Organizaciones comunitarias.
- `/sgr/registros/` · Actividades del equipo.
- `/sgr/evidencias/` · Evidencias del equipo.
- `/sgr/alertas/` · Alertas.

**Coordinador**
- `/` · Inicio · Supervisión.
- `/periodo/` · Configuración del período.
- `/sgr/periodos/` · Catálogo de períodos.
- `/sgr/areas/` · Áreas.
- `/sgr/indicadores/` · Indicadores.
- `/sgr/metas/` · Metas y ponderadores.
- `/sgr/global/` · Tablero global.
- `/tablero/` · Tablero de delegación.
- `/tubo/por-verificar/` · Cola de verificación (lectura).
- `/sgr/alertas/` · Alertas.
- `/usuarios/` · Lectura de usuarios.
- `/delegaciones/` · Lectura de delegaciones.

**Verificador**
- `/` · Inicio · Verificación.
- `/tubo/por-verificar/` · Cola de verificación.
- `/tubo/tareas/<pk>/verificar/` · Decisión.
- `/sgr/evidencias/` · Evidencias.
- `/tubo/tareas/<pk>/historial/` · Historial.

**Administrador**
- `/` · Inicio · Administración.
- `/usuarios/` · Usuarios.
- `/roles/` · Roles.
- `/delegaciones/` · Delegaciones.
- `/cargos/` · Cargos.
- `/territorios/` · Territorios.
- `/tipos-atencion/` · Tipos de atención.
- `/sub-atenciones/` · Subatenciones.
- `/metas/` · Metas por delegación.
- `/sgr/periodos/` · Períodos.
- `/sgr/areas/` · Áreas.
- `/sgr/indicadores/` · Indicadores.
- `/sgr/metas/` · Metas SGR.
- `/periodo/` · Configuración del período.
- `/sgr/` · Tablero SGR.
- `/sgr/global/` · Tablero global.
- `/calidad/` · Calidad.
- `/admin/` · Auditoría y cumplimiento.

## 2. Componentes compartidos

- `base.html`: armazón, cabecera, contexto de delegación y período, menú de usuario.
- `listado.html`: contrato de tablas; URL como estado (`q`, `por`, `page`, `exportar`).
- `formulario.html` y `componentes/campo.html`: campo único, etiqueta arriba, ayuda y error.
- `componentes/resumen_errores.html`: resumen si hay más de dos errores.
- `consulta.html`: ficha de solo lectura.
- `tubo/cierre.html`: cierre con evidencia.
- `tubo/verificar.html`: decisión del verificador.
- `sgr/partials/tablero_tabla.html`: tabla de avance y semáforo.
- `ui/galeria.html`: contrato visual; si un componente no está, no existe.
- `static/js/ui.js`: atajos, foco, guardado y copia de códigos.

## 3. Contratos de pantallas críticas

**P-01 · Inicio por rol**
- Ruta: `/`.
- Roles: los cinco.
- Objetivo: que cada persona sepa qué hacer hoy en menos de diez segundos.
- Entrada: después del login.
- Datos: nombre, rol, delegación y período activos; acción principal; dos o tres tarjetas; resumen SGR si aplica; últimas atenciones si aplica.
- Acción principal: una sola, distinta por rol.
- Acciones secundarias: máximo cuatro.
- Estados: sin período activo, sin delegación, sin datos, sin permiso para un bloque.
- Permiso: cada acción se filtra por módulo; el mantenedor solo aparece para admin.
- Postcondición: ninguna; es un punto de navegación.
- Criterio: el rol encuentra su acción principal sin abrir el menú.
- Implementación: `templates/inicio.html` y `apps/panel/servicios.py`.

**P-02 · Acceso y segundo factor**
- Rutas: `/login/`, `/login/segundo-factor/`, `/recuperar/`, `/validar/`, `/nueva-password/`.
- Roles: todos.
- Objetivo: entrar con identidad individual y recuperar el acceso.
- Datos: correo, contraseña, código de seis dígitos, nueva contraseña.
- Acción principal: ingresar.
- Estados: credencial inválida, cuenta bloqueada, código vencido, código ya usado, reenvío en espera.
- Permiso: público.
- Postcondición: sesión o token.
- Criterio: un error dice qué corregir sin revelar si el correo existe.
- Implementación: `templates/cuentas/`.

**P-03 · Registrar actividad**
- Ruta: `/sgr/registros/nuevo/`.
- Roles: funcionario, delegado, admin.
- Objetivo: dejar una actividad con código y que aporte al avance cuando se valide.
- Datos: fecha, área, indicador, solicitud, acción, contacto, teléfono, etapa, cantidad, observación.
- Acción principal: guardar.
- Estados: período cerrado, límite diario, campos obligatorios, fecha fuera de período, error de servidor.
- Permiso: `sgr_records` de escritura.
- Postcondición: registro con código visible; vuelve al listado filtrado por el código.
- Criterio: se completa en menos de 90 segundos; el código queda a la vista y se puede copiar.
- Implementación: `apps/sgr/forms.py`, `apps/sgr/views.py`, `templates/formulario.html`.

**P-04 · Mi ficha**
- Ruta: `/mi-ficha/`.
- Roles: funcionario; admin y coordinador para lectura.
- Objetivo: entender metas, avance, cumplimiento y semáforo.
- Datos: período, áreas, metas, avance, cumplido, semáforo, actividades y compromisos.
- Acción principal: cambiar período.
- Estados: sin período, sin metas, sin actividades, período cerrado.
- Permiso: `sgr_records` de lectura.
- Postcondición: solo lectura.
- Criterio: el funcionario identifica su estado y su siguiente acción en menos de 30 segundos.
- Implementación: `templates/panel/funcionario.html`, `apps/panel/dashboards.py`.

**P-05 · Compromisos en kanban y tabla**
- Rutas: `/tubo/` y `/tubo/tareas/`.
- Roles: funcionario, delegado, coordinador, admin.
- Objetivo: ver el flujo y mover un compromiso.
- Datos: código, título, responsable, delegación, fecha, estado, evidencia, atraso.
- Acción principal: abrir el compromiso o moverlo.
- Estados: columna vacía, sin compromisos, tarea atrasada, transición inválida, sin permiso de escritura.
- Permiso: `tasks` de lectura; mover exige escritura.
- Postcondición: estado e historial actualizados.
- Criterio: un compromiso atrasado se identifica en menos de 10 segundos.
- Implementación: `templates/tubo/tablero.html`, `templates/tubo/tareas_lista.html`, `static/js/tubo.js`.

**P-06 · Cerrar compromiso con evidencia**
- Ruta: `/tubo/tareas/<pk>/cerrar/`.
- Roles: funcionario, delegado, admin.
- Objetivo: demostrar el cumplimiento y enviarlo a verificación.
- Datos: compromiso, responsable, fecha, archivo o vínculo, observación.
- Acción principal: enviar a verificación.
- Estados: sin archivo ni vínculo, formato inválido, tamaño excedido, archivo cargando, error de servidor, éxito.
- Permiso: `tasks` de escritura y `evidence` de escritura.
- Postcondición: estado `por_verificar`; evidencia vinculada; historial.
- Criterio: se completa en menos de 120 segundos; el siguiente paso se explica al terminar.
- Implementación: `templates/tubo/cierre.html`, `apps/tubo/views.py` (`Cerrar`).

**P-07 · Cola de verificación**
- Ruta: `/tubo/por-verificar/`.
- Roles: verificador, admin; coordinador en lectura si tiene `validation.read`.
- Objetivo: ver qué evidencias esperan decisión.
- Datos: compromiso, responsable, delegación, fecha de cierre, evidencia, días en cola.
- Acción principal: abrir la verificación.
- Estados: cola vacía, sin delegación autorizada, evidencia sin archivo, error de carga.
- Permiso: `validation` de lectura; el botón de decisión exige escritura.
- Postcondición: solo lectura.
- Criterio: el verificador abre la siguiente evidencia en un clic.
- Implementación: `templates/tubo/por_verificar.html`, `apps/tubo/views.py` (`PorVerificar`).

**P-08 · Decisión de verificación**
- Ruta: `/tubo/tareas/<pk>/verificar/`.
- Roles: verificador, admin.
- Objetivo: aprobar, rechazar o pedir corrección con una razón.
- Datos: compromiso, actividad, responsable, evidencia, historial, decisión, observación.
- Acción principal: guardar decisión.
- Estados: sin evidencia, decisión vacía, observación faltante en rechazo, conflicto de versión, éxito.
- Permiso: `validation` de escritura; quien registró no puede validar.
- Postcondición: `realizada` si aprueba; `en_proceso` si rechaza o corrige; historial.
- Criterio: se decide en menos de 60 segundos y el estado cambia sin recargar dos veces.
- Implementación: `templates/tubo/verificar.html`, `apps/tubo/views.py` (`Verificar`).

**P-09 · Tablero de la delegación**
- Ruta: `/tablero/`.
- Roles: delegado, coordinador, admin.
- Objetivo: detectar riesgos y decidir a quién apoyar.
- Datos: compromisos, abiertos, por verificar, realizados, vencidos, evidencias pendientes, áreas, próximos.
- Acción principal: abrir un compromiso o una ficha.
- Estados: sin delegación activa, sin compromisos, sin evidencias, período cerrado.
- Permiso: `tasks` de lectura.
- Postcondición: solo lectura.
- Criterio: el delegado identifica los tres compromisos más urgentes en menos de 30 segundos.
- Implementación: `templates/panel/delegacion.html`, `apps/panel/dashboards.py`.

**P-10 · Consola del período**
- Ruta: `/periodo/`.
- Roles: coordinador, admin.
- Objetivo: configurar el período y ver su estado.
- Datos: fechas, días, umbrales, topes, metas, ajustes, resumen.
- Acción principal: guardar configuración o abrir metas.
- Estados: sin período, período cerrado, suma de ponderadores incompleta, error de validación.
- Permiso: `sgr` de escritura.
- Postcondición: período actualizado; cambios versionados.
- Criterio: el coordinador entiende qué falta para cerrar la configuración.
- Implementación: `templates/panel/periodo.html`, `apps/panel/views.py` (`ConsolaPeriodo`).

**P-11 · Tablero global**
- Ruta: `/sgr/global/`.
- Roles: coordinador, admin.
- Objetivo: comparar delegaciones, cargos y funcionarios.
- Datos: áreas, avance, meta al día, cumplido, semáforo, promedios.
- Acción principal: abrir detalle por cargo o funcionario.
- Estados: sin período, sin datos, período cerrado.
- Permiso: `sgr` de lectura.
- Postcondición: solo lectura.
- Criterio: el coordinador identifica la delegación con menor cumplimiento en menos de 30 segundos.
- Implementación: `templates/sgr/global.html`, `apps/sgr/views.py` (`TableroGlobal`).

**P-12 · Usuarios**
- Ruta: `/usuarios/`, `/usuarios/nuevo/`, `/usuarios/<pk>/invitar/`.
- Roles: admin; coordinador solo lectura.
- Objetivo: dar acceso correcto y mínimo.
- Datos: nombre, correo, rol, cargo, delegación principal, delegaciones autorizadas, estado.
- Acción principal: invitar o guardar.
- Estados: correo duplicado, sin rol, sin delegación, invitación vencida, usuario inactivo.
- Permiso: `users` de lectura; escritura solo admin.
- Postcondición: usuario creado y correo de activación enviado.
- Criterio: se crea un usuario con rol y delegación en menos de dos minutos.
- Implementación: `templates/cuentas/usuarios_lista.html`, `apps/cuentas/views.py`.

**P-13 · Registrar atención**
- Ruta: `/atenciones/crear/`.
- Roles: funcionario, delegado, admin.
- Objetivo: registrar la atención y dejar historial del vecino.
- Datos: vecino, tipo, subatención, fecha, motivo, observación, delegación.
- Acción principal: guardar.
- Estados: subatención de otro tipo, vecino sin RUT válido, límite de gestiones, período cerrado.
- Permiso: `cases` de escritura.
- Postcondición: atención con identificador; vuelve al listado filtrado.
- Criterio: se completa en menos de 90 segundos y el identificador queda visible.
- Implementación: `templates/atenciones/crear.html`, `apps/atenciones/views.py`.

**P-14 · Configuración de la matriz**
- Rutas: `/sgr/periodos/`, `/sgr/areas/`, `/sgr/indicadores/`, `/sgr/metas/`.
- Roles: admin, coordinador.
- Objetivo: dejar la matriz lista para medir.
- Datos: período, área, cargo, indicador, meta, ponderador, vigencia, tipo de cálculo, evidencia requerida.
- Acción principal: guardar y publicar.
- Estados: suma de ponderadores distinta de 100 %, meta cero, área sin cargo, período cerrado, meta duplicada.
- Permiso: `sgr` de escritura.
- Postcondición: matriz versionada.
- Criterio: el coordinador no puede guardar una suma inválida; el error dice cuánto falta.
- Implementación: `apps/sgr/forms.py`, `apps/sgr/views.py`.

**P-15 · Evidencias**
- Ruta: `/sgr/evidencias/`, `/sgr/evidencias/<pk>/`.
- Roles: verificador, coordinador, delegado, funcionario, admin.
- Objetivo: revisar el respaldo de una actividad o compromiso.
- Datos: archivo o vínculo, autor, fecha, estado de revisión, actividad, compromiso.
- Acción principal: abrir el archivo o el vínculo.
- Estados: archivo faltante, formato no permitido, tamaño excedido, sin permiso, evidencia rechazada.
- Permiso: `evidence` de lectura.
- Postcondición: solo lectura.
- Criterio: el verificador ve el archivo y el contexto sin salir de la pantalla.
- Implementación: `templates/sgr/evidencias_lista.html`, `apps/sgr/views.py`.

**P-16 · Calidad**
- Ruta: `/calidad/`.
- Roles: admin, coordinador.
- Objetivo: comprobar que la verificación está en verde.
- Datos: fecha, commit, duración, pruebas, fallos, dependencias, firma.
- Acción principal: revisar el reporte.
- Estados: reporte ausente, firma inválida, código distinto, reporte viejo.
- Permiso: `quality` de lectura; escritura solo admin.
- Postcondición: solo lectura.
- Criterio: el reporte no se puede alterar sin que la pantalla lo detecte.
- Implementación: `templates/panel/calidad.html`, `apps/panel/calidad.py`.

**P-17 · Metas por cargo**
- Ruta: `/sgr/metas-por-cargo/`.
- Roles: admin, coordinador, delegado, funcionario (solo su área).
- Objetivo: leer la matriz por cargo y por funcionario, con ponderación, avance y semáforo.
- Datos: cargos, pestañas por responsable, ítems, ponderador, meta, avance, cumplimiento, ponderado, felicitaciones, reclamos, ausencias, actividades recientes, resumen de la delegación y del tubo.
- Acción principal: cambiar de cargo o de funcionario; exportar Excel.
- Estados: sin período, sin áreas, suma de ponderadores distinta de 100 %, sin metas, exportación fallida.
- Permiso: `sgr_records` de lectura; la vista restringe por rol y delegación.
- Postcondición: solo lectura.
- Criterio: el funcionario solo ve su área; el delegado su delegación; el admin y el coordinador ven todo.
- Implementación: `apps/sgr/views.py`, `apps/sgr/informes.py`, `templates/sgr/metas_por_cargo.html`.
- Lenguaje: pestañas por hoja del Excel (`AP ADM.`, `G. SOCIAL`, `T. OO.CC.`, `COOR. DISERCO`, `PLAN y CON`, `G. COMPRAS`) y columnas del cliente; ver `05-shells-por-rol.md`.

## 4. Matriz de permisos por pantalla

- `/` → cualquiera autenticado; bloques filtrados por módulo.
- `/mi-ficha/` → `sgr_records` lectura; funcionario, coordinador, admin.
- `/sgr/registros/nuevo/` → `sgr_records` escritura; funcionario, delegado, admin.
- `/sgr/metas-por-cargo/` → `sgr_records` lectura; admin, coordinador, delegado, funcionario; `consulta` y `verificador` reciben 403.
- `/atenciones/crear/?caso=<pk>` → `cases` escritura; admin, delegado y cargos de atención.
- `/casos/<pk>/` → `cases` lectura; muestra las gestiones y el enlace para registrar la siguiente.
- `/tubo/` → `tasks` lectura; funcionario, delegado, coordinador, admin.
- `/tubo/tareas/<pk>/cerrar/` → `tasks` escritura; funcionario, delegado, admin.
- `/tubo/por-verificar/` → `validation` lectura; verificador, coordinador (lectura), admin.
- `/tubo/tareas/<pk>/verificar/` → `validation` escritura; verificador, admin.
- `/tablero/` → `tasks` lectura o rol delegado; delegado, coordinador, admin.
- `/periodo/` → `sgr` escritura; coordinador, admin.
- `/sgr/global/` → `sgr` lectura; coordinador, admin.
- `/usuarios/` → `users` lectura; admin, coordinador; escritura solo admin.
- `/atenciones/crear/` → `cases` escritura; funcionario, delegado, admin.
- `/sgr/periodos/`, `/sgr/areas/`, `/sgr/indicadores/`, `/sgr/metas/` → `sgr` escritura; admin, coordinador.
- `/sgr/evidencias/` → `evidence` lectura; verificador y roles operativos.
- `/calidad/` → `quality` lectura; admin, coordinador.
- `/admin/` → staff; admin.

## 5. Estados obligatorios

- **Vacío**: explica qué falta y ofrece la acción para crear el primer registro.
- **Cargando**: botón deshabilitado con texto “Guardando…” o esqueleto en listados.
- **Error de campo**: mensaje junto al campo, `aria-invalid` y `aria-describedby`.
- **Error de servidor**: mensaje general, opción de reintentar y código de correlación si existe.
- **Sin permiso**: página 403 con explicación y enlace a la pantalla permitida.
- **Período cerrado**: banner de solo lectura y, si corresponde, botón de reapertura.
- **Sin delegación**: banner con selector; no mostrar datos de otra delegación.
- **Éxito**: línea “Guardado · hora” y siguiente acción visible.
- **Conflicto**: “Otro usuario cambió este registro”; recargar o comparar.

## 6. Responsive

- **Escritorio ≥1280 px**: sidebar fijo, contenido de 12 columnas, tablas completas.
- **Tablet 768–1279 px**: sidebar plegable, tablas con desplazamiento horizontal, acciones en barra.
- **Móvil 360–767 px**: menú hamburguesa o barra inferior; listados como tarjetas; acción principal fija al pie; objetivos táctiles de 44 px.
- **Flujos móviles críticos**: login, mis compromisos, cierre con evidencia, cola de verificación y decisión.
- **Prohibido**: tabla de 10 columnas en móvil sin adaptación; modal que no cabe; botón de 24 px.

## 7. Accesibilidad

- Enlace “Saltar al contenido” como primer tabulador.
- Foco visible en todos los controles.
- Etiqueta asociada a cada campo; ayuda y error con id.
- Contraste AA; no usar color como único indicador del semáforo.
- Zoom al 200 % sin pérdida de contenido.
- Diálogos con foco atrapado y cierre con Esc.
- Atajos `/` para buscar y `?` para ayuda, sin interceptar mientras se escribe.
- Mensajes de estado con `role="status"`.
- Errores en texto, no solo en rojo.

## 8. Regla de implementación

- Antes de crear una pantalla, se reutiliza un componente de `/ui/`.
- Antes de agregar CSS, se usa un token de `tokens.css`.
- Antes de agregar un enlace, se comprueba el módulo y la acción.
- Antes de cerrar, se corre `scripts/barrido_ui.py` y `scripts/verificar_ui.py`.
- Si la pantalla no tiene caso de uso en `01-arbol-casos-uso.md`, no se implementa.
