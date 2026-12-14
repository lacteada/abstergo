# Criterios de aceptación y demo — SGR Abstergo

- Fecha: 2026-12-13.
- Alcance: cinco roles; `consulta` fuera.
- Regla: un criterio que no se puede observar en pantalla o medir con una tarea no sirve.
- Regla: “intuitivo” se reemplaza por éxito, tiempo, errores y ayuda requerida.

## 1. Criterios por rol

**Funcionario**
- Registra una actividad en menos de 90 segundos, sin ayuda, con un máximo de un error de validación.
- Cierra un compromiso con evidencia en menos de 120 segundos.
- Encuentra su avance y su semáforo en menos de 30 segundos.
- Identifica sus compromisos abiertos y el próximo a vencer en menos de 20 segundos.
- No ve configuración de período, metas globales, usuarios ni roles.

**Delegado**
- Identifica los tres compromisos más urgentes en menos de 30 segundos.
- Crea un compromiso con responsable y fecha en menos de 90 segundos.
- Reasigna un compromiso en menos de 20 segundos.
- Identifica las evidencias pendientes de su delegación en menos de 20 segundos.
- No ve usuarios, roles ni configuración SGR.

**Coordinador**
- Configura un período y una meta en menos de cinco minutos, sin leer el manual.
- Identifica la delegación con menor cumplimiento en menos de 30 segundos.
- Abre la cola de verificación en lectura y entiende el estado en menos de 60 segundos; no decide.
- Genera un informe filtrado en menos de 30 segundos.
- No modifica usuarios, roles ni delegaciones.

**Verificador**
- Abre la siguiente evidencia desde la cola en un clic.
- Revisa archivo y contexto sin salir de la pantalla.
- Aprueba o rechaza en menos de 60 segundos.
- Un rechazo exige observación y devuelve el compromiso a proceso.
- No ve configuración, usuarios ni metas.

**Administrador**
- Crea un usuario con rol, cargo y delegación en menos de dos minutos.
- Desactiva y reactiva un registro sin perder historia.
- Encuentra el estado de un período y su versión en menos de 30 segundos.
- Revisa el reporte de calidad y detecta si está viejo o alterado.
- No pierde datos por un borrado accidental.

## 2. Criterios transversales

- Ningún rol ve un enlace que termine en 403.
- Ningún rol ve un botón de escritura si solo tiene lectura.
- Cada pantalla tiene un título, una acción principal y un estado vacío.
- Cada formulario muestra errores junto al campo y un resumen si hay más de dos.
- Cada guardado exitoso muestra “Guardado · hora” y la siguiente acción.
- Cada listado conserva filtros al paginar, cambiar tamaño o exportar.
- Cada código visible se puede copiar.
- Cada tabla se adapta a móvil sin perder la acción principal.
- El contexto de delegación y período se cambia en un solo lugar.
- La navegación con teclado llega a todo; el foco es visible.
- El contraste cumple AA; el semáforo no depende solo del color.
- El zoom al 200 % no rompe el diseño.
- Los objetivos táctiles miden al menos 44 × 44 px.

## 3. Protocolo de prueba con personas

**Participantes**
- Cinco personas: dos funcionarios, un delegado, un coordinador y un administrador.
- Si no hay funcionarios reales, usar tres personas ajenas al proyecto y dos del equipo que no hayan programado la pantalla.
- No explicar la interfaz antes de la tarea; solo decir el objetivo.

**Tareas**
- T1: registrar una actividad con fecha, indicador y contacto.
- T2: cerrar un compromiso con una foto o PDF.
- T3: aprobar una evidencia y rechazar otra con observación.
- T4: encontrar los compromisos vencidos de la delegación.
- T5: configurar un período y una meta.
- T6: crear un usuario con rol y delegación.

**Métricas por tarea**
- Éxito: sí, con ayuda o no.
- Tiempo: desde que se da la instrucción hasta que termina.
- Errores: cantidad y tipo.
- Ayuda: cuántas veces pidió orientación.
- Satisfacción: 1 a 5.
- Comentario textual: qué esperaba y qué encontró.

**Criterio de aceptación**
- Cuatro de cinco participantes completan la tarea sin ayuda.
- Ningún error crítico: pérdida de datos, acción irreversible accidental, datos de otra delegación.
- El tiempo promedio no supera el criterio del rol.
- La satisfacción promedio es 4 o más.
- Si falla, se corrige y se repite con al menos dos participantes.

**Evidencia**
- Video de la sesión, captura del formulario y notas.
- Registro en `docs/verification/pruebas-ux.md` con fecha, participante anonimizado, tarea, tiempo, errores y resultado.

## 4. Guion de demo de cuatro minutos

**Datos**
- Funcionaria: Camila Rojas, Delegación Centro.
- Verificador/coordinador: Rodrigo Salas.
- Delegada: Paula Muñoz, Delegación Centro.
- Compromiso: “Realizar 80 atenciones telefónicas durante el trimestre”.
- Evidencia aprobada: PDF con el registro de llamadas y fecha.
- Evidencia rechazada: foto sin fecha visible.
- Período: “Trimestre 4 · 2026”.

**0:00–0:30 · Problema y roles**
- Decir: el municipio mide en planillas dispersas; el SGR centraliza actividad, compromiso, evidencia y resultado.
- Nombrar los cinco roles y el ámbito por delegación.

**0:30–1:00 · Funcionaria entra**
- Abrir `/login/`, entrar como Camila Rojas.
- Mostrar el inicio: acción principal “Registrar actividad”, tarjetas “Mis actividades” y “Mis compromisos abiertos”.
- Abrir `/tubo/` y ubicar el compromiso “Realizar 80 atenciones telefónicas durante el trimestre”.

**1:00–2:00 · Cierre con evidencia**
- Abrir el compromiso y pulsar “Cerrar”.
- Adjuntar el PDF; mostrar el nombre, el tamaño y la vista previa.
- Escribir observación: “Se adjunta registro de llamadas del trimestre”.
- Guardar; mostrar el estado “Por verificar” y el código del compromiso.
- Mostrar la cola `/tubo/por-verificar/`.

**2:00–3:00 · Verificación**
- Entrar como Rodrigo Salas.
- Abrir la cola; abrir la evidencia aprobada; mostrar archivo y contexto.
- Aprobar; mostrar el estado “Realizada” y el historial.
- Abrir la segunda evidencia; rechazar con observación “Falta fecha visible”; mostrar el retorno a “En proceso”.

**3:00–3:30 · Resultados**
- Entrar como Paula Muñoz o usar el tablero del coordinador.
- Abrir `/tablero/`; mostrar compromisos abiertos, por verificar, realizados, vencidos y evidencias pendientes.
- Abrir `/mi-ficha/` de Camila; mostrar avance, meta al día, cumplimiento y semáforo.

**3:30–4:00 · Cierre**
- Decir qué decisiones habilita: priorizar territorios, detectar atrasos, validar evidencia, comparar delegaciones.
- Cerrar con la idea: “el sistema no mide por medir; muestra dónde intervenir”.

**Plan B**
- Si falla AWS o internet: reproducir el video grabado de cuatro minutos.
- Si falla el login: usar capturas y el video.
- Si falla el archivo: usar un PDF local y el vínculo.
- Si falla el proyector: narrar con capturas impresas.

## 5. Guion de diez minutos

- 0:00–1:00 · Problema municipal y por qué el Excel no alcanza.
- 1:00–3:00 · Solución, cinco roles y ámbito por delegación.
- 3:00–7:00 · Demo de cuatro minutos.
- 7:00–8:30 · Resultados: qué está completo, qué es parcial y qué falta.
- 8:30–10:00 · Cierre: decisiones que habilita y aprendizajes.
- 10:00–15:00 · Preguntas; cada respuesta en menos de 30 segundos.

## 6. Checklist previo a la demo

- URL pública abre sin advertencia de certificado.
- Usuarios demo habilitados y con contraseña probada.
- Datos de demo cargados: cinco usuarios, un período, tres compromisos, dos evidencias.
- El compromiso aprobado y el rechazado existen y se pueden repetir.
- La app móvil abre y muestra el flujo que se va a demostrar.
- El video de respaldo está descargado en el equipo.
- Las capturas están en una carpeta local.
- El PDF del informe está descargado.
- El navegador tiene la sesión cerrada antes de empezar.
- El zoom está al 100 % y la resolución es legible.
- El cronómetro está visible.
- Cada integrante sabe qué bloque dice y qué pregunta responde.

## 7. Preguntas probables de la comisión

- ¿Por qué el coordinador no puede aprobar si el enunciado lo pide? Responder con la corrección de matriz o con el rol verificador.
- ¿Qué pasa si dos personas cierran el mismo compromiso? Mostrar bloqueo optimista e historial.
- ¿Dónde se ve que una evidencia fue rechazada? Mostrar estado, observación e historial.
- ¿Cómo se evita que un funcionario vea otra delegación? Mostrar `AcotadoMixin` y una prueba.
- ¿Qué requisitos quedaron parciales? Decir los cuatro divergentes y los cuatro ausentes sin excusas.
- ¿Cómo se protege la evidencia? Extensiones, tamaño, permiso y limitación de antivirus.
- ¿Cómo se recupera la base? Responder con el estado real y la recomendación.
- ¿Por qué la app móvil no hace todo? Explicar alcance y flujo crítico.
- ¿Qué decisiones permite tomar el tablero? Priorizar, reasignar, validar y comparar.
- ¿Qué harían con más tiempo? Cerrar RNF-001, RNF-010, RNF-013 y RNF-018.

## 8. Registro de la prueba

- Crear `docs/verification/pruebas-ux.md` con una entrada por sesión.
- Anotar fecha, rol, tarea, tiempo, errores, ayuda, satisfacción y observación.
- Adjuntar video o captura.
- No borrar las sesiones fallidas; son evidencia de mejora.
- Cada corrección debe tener una segunda sesión que la valide.
