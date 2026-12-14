# Verificación manual de la demo — web y Android

- Fecha: 2026-12-13.
- Uso: ejecutar de arriba abajo después de terminar el prompt de implementación.
- Regla: cada casilla se marca solo si el resultado esperado se observa en pantalla.
- Regla: si falla, se anota en la última sección y no se marca.
- Entorno: AWS desplegado, usuarios demo, datos sintéticos, APK debug instalado.
- Prioridad: presentabilidad; no se prueba lo que no se va a mostrar.

## 0. Preparación

- [ ] La URL abre en el navegador y muestra el login.
- [ ] El certificado se acepta; si hay advertencia, queda documentada para el ensayo.
- [ ] Existe el usuario Camila Rojas con rol funcionario y delegación Centro.
- [ ] Existe el usuario Rodrigo Salas con rol verificador o coordinador y delegación Centro.
- [ ] Existe la delegada Paula Muñoz con delegación Centro.
- [ ] Existe el período “Trimestre 4 · 2026” abierto.
- [ ] Existe el compromiso “Realizar 80 atenciones telefónicas durante el trimestre”.
- [ ] El compromiso está asignado a Camila Rojas.
- [ ] Existe una evidencia válida en PDF o foto.
- [ ] Existe una evidencia incompleta para el rechazo.
- [ ] El APK debug está instalado y abre sin cerrarse.
- [ ] El teléfono tiene la hora correcta y conexión a internet.

## 1. Web · acceso y navegación

- [ ] Login con correo y contraseña correctos entra al inicio.
- [ ] Login con contraseña incorrecta muestra un error claro y no revela si el correo existe.
- [ ] Recuperación de contraseña envía el código y permite cambiarla.
- [ ] Cerrar sesión vuelve al login y no deja el botón “atrás” con sesión.
- [ ] El inicio muestra el nombre, el rol y la delegación activa.
- [ ] El inicio muestra una sola acción principal.
- [ ] El menú no muestra enlaces que terminen en 403.
- [ ] El cambio de delegación actualiza los listados.
- [ ] El cambio de período actualiza los tableros.

## 2. Web · funcionario

- [ ] El inicio muestra “Registrar actividad” como acción principal.
- [ ] Registrar actividad abre el formulario con fecha de hoy.
- [ ] El formulario muestra ayuda y errores junto al campo.
- [ ] Guardar una actividad válida muestra “Guardado · hora” y el código.
- [ ] El código visible se puede copiar.
- [ ] El listado de actividades muestra la actividad creada.
- [ ] “Mi ficha” muestra metas, avance, cumplimiento y semáforo.
- [ ] “Compromisos” muestra el compromiso asignado.
- [ ] El compromiso muestra estado, fecha, responsable y evidencia.
- [ ] “Cerrar” abre el formulario de cierre.
- [ ] Sin archivo ni vínculo, el formulario rechaza y explica qué falta.
- [ ] Con un PDF válido, el cierre guarda y deja el estado “Por verificar”.
- [ ] El historial muestra el cambio de estado y el autor.
- [ ] El funcionario no ve usuarios, roles ni configuración SGR.

## 3. Web · delegado

- [ ] El inicio muestra “Tablero de la delegación” como acción principal.
- [ ] El tablero muestra compromisos, abiertos, por verificar, realizados y vencidos.
- [ ] El tablero destaca los compromisos atrasados.
- [ ] “Compromisos” permite crear uno con responsable y fecha.
- [ ] “Compromisos” permite mover de estado.
- [ ] “Compromisos” permite reasignar responsable.
- [ ] “Agenda” ordena por fecha y permite exportar.
- [ ] “Atenciones” permite registrar una atención.
- [ ] “Vecinos” muestra el historial del vecino.
- [ ] “Organizaciones” permite consultar una organización.
- [ ] El delegado no ve usuarios, roles ni configuración SGR.

## 4. Web · coordinador y verificador

- [ ] El coordinador entra a “Configuración del período”.
- [ ] La consola muestra fechas, días, umbrales y topes.
- [ ] Guardar una configuración válida actualiza el período.
- [ ] Una suma de ponderadores distinta de 100 % se bloquea o se advierte de forma visible.
- [ ] “Metas” permite asignar meta y ponderador.
- [ ] “Tablero global” muestra delegaciones y semáforo.
- [ ] “Tablero global” permite abrir el detalle de un funcionario.
- [ ] El verificador ve “Por verificar” como acción principal.
- [ ] La cola muestra solo compromisos en “Por verificar”.
- [ ] La cola muestra el responsable, la delegación y la evidencia.
- [ ] Abrir una evidencia muestra el archivo o vínculo.
- [ ] Abrir una evidencia muestra el contexto de la actividad.
- [ ] Aprobar deja el compromiso en “Realizada” y registra la validación.
- [ ] Rechazar exige observación y devuelve el compromiso a “En proceso”.
- [ ] Pedir corrección exige observación y devuelve el compromiso a “En proceso”.
- [ ] El historial muestra la decisión, el verificador y la fecha.
- [ ] El coordinador puede aprobar si la matriz se corrigió; si no, se usa el verificador en la demo.
- [ ] El delegado no ve el botón de decisión si solo tiene lectura.

## 5. Web · administrador

- [ ] Crear un usuario con rol, cargo y delegación funciona.
- [ ] La invitación por correo se envía o se muestra en consola.
- [ ] El usuario creado puede iniciar sesión.
- [ ] Desactivar un registro lo saca de circulación sin borrarlo.
- [ ] Reactivar lo devuelve a circulación.
- [ ] Eliminar un registro en uso se bloquea.
- [ ] Crear una delegación, un cargo y un territorio funciona.
- [ ] Crear un tipo y una subatención funciona.
- [ ] La subatención de otro tipo se rechaza.
- [ ] El período se puede cerrar y reabrir con motivo.
- [ ] El panel de calidad muestra fecha, commit, pruebas y fallos.
- [ ] El panel de calidad detecta un reporte viejo o alterado.

## 6. App · acceso y hogar

- [ ] La app abre en el login.
- [ ] Login con Camila Rojas entra al hogar.
- [ ] El hogar muestra el nombre y el rol.
- [ ] El hogar muestra “Mis compromisos” como acción principal.
- [ ] El hogar muestra “Por verificar” solo si el rol puede verificar.
- [ ] El hogar no muestra el menú IoT a un usuario SGR.
- [ ] Cerrar sesión vuelve al login.
- [ ] Si el token expira, la app vuelve al login sin cerrarse.

## 7. App · funcionario

- [ ] “Mis compromisos” lista el compromiso de 80 atenciones.
- [ ] La tarjeta muestra título, código, estado, fecha y atraso.
- [ ] Abrir el compromiso muestra el detalle y la evidencia existente.
- [ ] “Cerrar con evidencia” está visible solo si el compromiso está abierto.
- [ ] Adjuntar un PDF desde el teléfono funciona.
- [ ] Tomar una foto con la cámara funciona.
- [ ] Se ve el nombre del archivo y su tamaño antes de enviar.
- [ ] Sin archivo ni vínculo, la app rechaza y explica qué falta.
- [ ] Un archivo de formato inválido se rechaza con mensaje claro.
- [ ] Un archivo de más de 25 MB se rechaza con mensaje claro.
- [ ] Enviar una evidencia válida deja el compromiso en “Por verificar”.
- [ ] La app muestra el estado actualizado sin cerrar sesión.
- [ ] El compromiso aparece en la cola web del verificador.
- [ ] El funcionario no ve la cola de verificación.

## 8. App · verificador

- [ ] Login con Rodrigo Salas entra al hogar.
- [ ] El hogar muestra “Por verificar” como acción principal.
- [ ] La cola lista el compromiso cerrado por Camila.
- [ ] La tarjeta muestra título, responsable, delegación y fecha.
- [ ] Abrir la evidencia muestra el archivo o vínculo.
- [ ] Se ve el contexto de la actividad o el compromiso.
- [ ] Aprobar deja el compromiso en “Realizada”.
- [ ] Rechazar exige observación.
- [ ] Rechazar devuelve el compromiso a “En proceso”.
- [ ] La decisión se refleja en la web sin recargar dos veces.
- [ ] El verificador no ve configuración, usuarios ni metas.

## 9. Consistencia web ↔ app

- [ ] El compromiso creado en web aparece en la app.
- [ ] El cierre hecho en la app aparece en la web.
- [ ] La aprobación hecha en la app cambia el estado en la web.
- [ ] La aprobación hecha en la web cambia el estado en la app.
- [ ] El historial coincide en ambos.
- [ ] El tablero de la delegación refleja el cambio.
- [ ] “Mi ficha” refleja el avance actualizado.
- [ ] La evidencia se puede abrir desde ambos.
- [ ] Los códigos visibles coinciden.
- [ ] No hay datos de otra delegación en ninguno de los dos.

## 10. Errores y permisos

- [ ] Un funcionario no puede abrir `/usuarios/` ni `/periodo/`.
- [ ] Un delegado no puede aprobar evidencias.
- [ ] Un verificador no puede crear usuarios.
- [ ] Un coordinador no puede editar usuarios.
- [ ] Un usuario sin delegación no ve datos de otra delegación.
- [ ] Un período cerrado bloquea el registro y lo explica.
- [ ] Una transición inválida de compromiso se rechaza.
- [ ] Dos usuarios editando el mismo registro reciben conflicto, no sobrescritura.
- [ ] Un archivo sin permisos se rechaza.
- [ ] Un enlace inválido se rechaza.
- [ ] Un error de servidor muestra un mensaje comprensible.
- [ ] Un 401 devuelve al login.
- [ ] Un 403 muestra “no tienes permiso” y una salida.

## 11. Presentación para personas mayores

- [ ] El texto principal se lee sin zoom en un teléfono y en un proyector.
- [ ] Los botones miden al menos 44 × 44 px.
- [ ] Cada pantalla tiene una acción principal clara.
- [ ] Los labels usan lenguaje municipal, no técnico.
- [ ] No hay siglas sin explicar: SGR, KPI, DTO.
- [ ] Los mensajes de error dicen qué hacer, no solo qué falló.
- [ ] Los estados usan texto además de color.
- [ ] La navegación no tiene más de cinco secciones.
- [ ] El formulario se completa sin escribir de más.
- [ ] La confirmación de guardado se ve y desaparece sola.
- [ ] El flujo crítico se completa sin usar el menú.
- [ ] La demo se entiende sin explicar la arquitectura.

## 12. Ensayo y plan B

- [ ] La demo completa se hace en menos de cuatro minutos.
- [ ] Los tres integrantes saben qué bloque dicen.
- [ ] Cada integrante responde al menos una pregunta.
- [ ] El video de respaldo está descargado y se reproduce.
- [ ] Las capturas están en una carpeta local.
- [ ] El PDF del informe está descargado.
- [ ] La sesión está cerrada antes de empezar.
- [ ] El cronómetro está visible.
- [ ] El plan B cubre caída de AWS, internet, login, archivo y proyector.
- [ ] Se hizo un ensayo completo con cronómetro.
- [ ] Se corrigió lo que falló y se repitió.

## 13. Registro de fallos

- [ ] Fecha, hora y usuario.
- [ ] Pantalla y paso.
- [ ] Resultado esperado.
- [ ] Resultado obtenido.
- [ ] Captura o video.
- [ ] Corrección aplicada.
- [ ] Retesteo.
- [ ] Estado final: cerrado o pendiente.
