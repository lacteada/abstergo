# Workflow de IA para entregar el SGR

- Fecha: 2026-12-13.
- Objetivo: usar IA para avanzar rápido sin perder control, sin inventar evidencia y sin llegar a la defensa con afirmaciones que no se pueden sostener.
- Premisa: la IA acelera el trabajo mecánico; no reemplaza tu criterio, tu verificación ni tu responsabilidad sobre lo que firmas.

## 1. Diagnóstico de tu forma de pedir

- Tu último pedido tenía cuatro trabajos distintos en un solo mensaje: checklist, auditoría, workflow y análisis de calidad.
- Eso obliga a la IA a elegir, mezclar prioridades y gastar contexto en decisiones que deberías tomar tú.
- Usas etiquetas como `[do: ...]`, pero no defines formato, archivo de salida, criterio de aceptación ni qué no tocar.
- Dices "sé lo más duro posible", pero no defines el rol, la audiencia ni el estándar contra el que se compara.
- No indicas plazo, versión, entregable ni quién lee el resultado.
- No pides evidencia file:line ni salida de comandos; sin eso, la IA puede sonar convincente y estar equivocada.
- La buena noticia: el repositorio ya tiene `AGENTS.md`, `PLAN.md`, RTM, pruebas y puertas. La IA rinde mucho más cuando le das esas anclas.

## 2. Regla de oro

- La IA propone; la puerta dispone.
- Ningún cambio se cierra porque el modelo diga "listo".
- Se cierra cuando `bash scripts/verificar.sh` termina en `VERIFICACIÓN OK`.
- Ninguna afirmación del informe se escribe sin archivo, prueba o captura que la respalde.
- Si no hay evidencia, se escribe "parcial" o "no ejecutado"; no se rellena.

## 3. Ciclo de seis pasos

**Paso 1 · Encuadrar**
- Un solo objetivo por conversación.
- Escribir el resultado esperado en una frase.
- Decir qué queda fuera.

**Paso 2 · Explorar**
- Pedir a la IA que lea archivos concretos y devuelva hallazgos con ruta y línea.
- No pedir implementación en el mismo mensaje.
- Salir de la exploración con una lista de archivos y riesgos.

**Paso 3 · Planear**
- Pedir un plan de cinco a diez pasos, con archivos, pruebas y documentos a actualizar.
- Rechazar el plan si no incluye verificación.
- Aprobar el plan antes de tocar código.

**Paso 4 · Implementar**
- Un cambio pequeño por vez.
- Decir qué no tocar.
- Pedir diff, no explicación larga.
- Mantener el commit pequeño y con mensaje trazable.

**Paso 5 · Verificar**
- Ejecutar la puerta del proyecto.
- Pedir salida real, no "debería pasar".
- Revisar el diff como si lo hubiera escrito otra persona.
- Si falla, corregir antes de seguir.

**Paso 6 · Evidenciar**
- Guardar captura, log o commit.
- Actualizar el documento que corresponde.
- Anotar qué quedó parcial y qué no se probó.

## 4. Plantilla corta de seis líneas

Copia y completa:

```text
Objetivo: <una frase>
Alcance: <archivos o módulos>
No tocar: <lo que no debe cambiar>
Criterio de aceptación: <resultado observable>
Verificación: <comando o prueba>
Documento a actualizar: <ruta>
```

Esta plantilla evita el 80 % de los prompts ambiguos.

## 5. Plantilla larga para trabajo real

```text
Actúa como <rol: implementador, revisor, documentador, QA>.
Contexto: proyecto SGR en ~/code/ina/backend/abstergo. Lee AGENTS.md y PLAN.md antes de responder.
Objetivo: <qué debe existir al terminar>.
Problema actual: <qué falla o qué falta, con archivo y línea si lo sabes>.
Alcance: <archivos o apps que puedes tocar>.
No tocar: <migraciones históricas, datos, otros repos, secretos>.
Restricciones: <simplicidad, sin dependencias nuevas, compatibilidad, tiempo>.
Criterio de aceptación:
- <caso positivo observable>
- <caso negativo observable>
Plan: primero devuelve un plan de pasos con archivos y pruebas. No implementes hasta que lo apruebe.
Verificación obligatoria: bash scripts/verificar.sh y <prueba específica>.
Documentación: actualiza <ruta> antes de cerrar.
Salida esperada: diff resumido, comandos ejecutados, resultado real y riesgos.
Si algo no se puede verificar, dilo explícitamente y no lo inventes.
```

## 6. Plantilla de revisión dura

```text
Actúa como revisor adversarial. No escribas código.
Revisa <commit, rama o archivos> contra <requisito o pauta>.
Busca: errores funcionales, huecos de autorización, datos inconsistentes, pruebas débiles, enlaces rotos y afirmaciones sin evidencia.
Devuelve:
- Hallazgos ordenados por severidad P0/P1/P2.
- Para cada uno: archivo:línea, impacto y corrección mínima.
- Qué está bien y no hay que tocar.
- Qué no pudiste verificar.
No propongas refactors estéticos. No inventes resultados de pruebas.
```

## 7. Cómo dar contexto sin gastar tokens

- Una conversación por tarea; no arrastres una auditoría dentro de una implementación.
- Pasa rutas exactas, no párrafos gigantes.
- Usa `AGENTS.md`, `PLAN.md` y la RTM como anclas; no repitas su contenido en el prompt.
- Pide "lee estos archivos y responde con ruta:línea"; no pegues el repositorio completo.
- Cierra la conversación cuando cambie el objetivo.
- Nunca pegues `.env`, llaves, contraseñas ni datos personales.
- Si el modelo empieza a divagar, pide "resume en cinco bullets y vuelve al objetivo".

## 8. Verificación y anti-alucinación

- Exige tres cosas en cada entrega: diff, comando ejecutado y salida real.
- Prohíbe frases como "debería funcionar", "probablemente pasa" o "queda listo".
- Pide que separe "verificado", "inferido" y "no comprobado".
- Pide contraejemplos: "¿qué caso rompe esto?".
- Pide que cite archivo y línea; si no puede, no lo afirmes.
- Revisa los números: pruebas, requisitos, commits y fechas deben venir de una fuente.
- Si la IA dice "153 pruebas", pide el comando y la salida.
- Si la IA dice "todo está completo", contrasta con `docs/verification/confirmacion-requisitos.md`.

## 9. Subagentes y separación de roles

- Un agente explora; otro implementa; otro revisa.
- El que revisa no debe ser el que escribió.
- Para una auditoría, pide tres miradas: backend, seguridad y documentación.
- Para una sección del informe, pide primero un esqueleto y luego la redacción.
- Para una demo, pide un guion de clics y ensuite un ensayo de preguntas.
- No dejes que el mismo agente invente el requisito, lo implemente y lo declare probado.

## 10. Git y evidencia

- Antes de un cambio grande de IA, crea una rama.
- Haz commits pequeños con `Requisito: RF-xxx` o `Requisito: —`.
- Aunque trabajes solo, abre un PR y pide revisión a otro integrante.
- No presentes trabajo sin commit como evidencia.
- No reescribas la historia para simular colaboración.
- Guarda capturas y logs en la carpeta de entrega, no solo en el chat.
- Al cerrar, anota: qué cambió, qué se verificó, qué quedó pendiente y el hash.

## 11. Puntos débiles que la IA no cubre por ti

**Criterio municipal y reglas de negocio**
- La IA puede implementar una regla, pero no sabe si el municipio realmente usa ese ponderador, ese tope o ese plazo.
- Lo que debes hacer: validar con el cliente o el docente cada regla inventada; dejar las propuestas marcadas como propuesta.
- Cómo ayuda la IA: ordenar la pregunta, preparar la tabla de reglas y detectar contradicciones.

**Cumplimiento legal y privacidad**
- Ley 21.719, consentimiento, retención, ARCOP e incidentes no se resuelven con código generado.
- Lo que debes hacer: revisar con alguien de legal o con el docente; documentar decisiones y límites.
- Cómo ayuda la IA: redactar borradores y checklists, nunca certificar cumplimiento.

**Seguridad de producción**
- TLS, respaldo, monitoreo, rate limit compartido y respuesta a incidentes son operación, no prompts.
- Lo que debes hacer: ejecutar `check --deploy`, probar restauración, medir el límite con dos workers y revisar logs.
- Cómo ayuda la IA: generar el runbook y las pruebas, pero tú ejecutas y verificas.

**UX con funcionarios reales**
- La IA puede proponer pantallas, pero no sabe si una persona de 60 años entiende el flujo.
- Lo que debes hacer: probar con tres personas, cronometrar tareas y anotar dónde se pierden.
- Cómo ayuda la IA: convertir observaciones en mejoras concretas.

**Colaboración y autoría**
- Los commits, ramas y PR no se pueden fabricar éticamente.
- Lo que debes hacer: que cada integrante implemente, revise y firme su parte.
- Cómo ayuda la IA: repartir tareas, preparar plantillas de PR y registrar revisiones.

**Defensa oral**
- La IA puede escribir el guion, pero no responde por ti.
- Lo que debes hacer: ensayar en voz alta, con cronómetro y preguntas hostiles.
- Cómo ayuda la IA: hacer de comisión y preguntar lo incómodo.

**Responsabilidad final**
- El informe lo firma el equipo; un error de la IA es un error tuyo.
- Lo que debes hacer: leer cada afirmación y exigir evidencia.
- Cómo ayuda la IA: señalar dónde no hay evidencia, si se lo pides.

## 12. Prompts listos para esta entrega

**P1 · Auditoría de un módulo**
```text
Actúa como revisor adversarial. Lee <rutas> y contrasta con docs/verification/confirmacion-requisitos.md.
Devuelve solo hallazgos P0/P1/P2 con archivo:línea, impacto y corrección mínima.
No propongas refactors estéticos. No inventes pruebas. Separa verificado de inferido.
```

**P2 · Implementar el flujo móvil de evidencia**
```text
Objetivo: que el funcionario cierre un compromiso con evidencia desde Android y que el coordinador lo apruebe.
Alcance: app/src/main/java/cl/lacteada/abstergo y data/ApiService.kt.
No tocar: el módulo IoT ni el paquete.
Criterio: el compromiso pasa a por_verify al cerrar y a realizada al aprobar; el rechazo vuelve a en_proceso.
Verificación: ./gradlew :app:assembleDebug y prueba del endpoint contra AWS.
Primero devuelve un plan con pantallas, DTO y llamadas. No implementes hasta aprobarlo.
```

**P3 · Plan de pruebas**
```text
Actúa como QA. Lee los requisitos y el código. Genera un plan con 40 casos.
Cada caso: ID, requisito, precondición, pasos, resultado esperado, resultado obtenido, estado y evidencia.
Incluye casos negativos de permisos, alcance por delegación, archivos inválidos y período cerrado.
Marca explícitamente los no ejecutados. No inventes resultados.
```

**P4 · OWASP Top 10**
```text
Evalúa el sistema contra A01–A10 de OWASP Top 10 2021.
Para cada control: cómo aplica, qué se probó, resultado, evidencia y limitación.
Distingue control implementado, probado y no cubierto.
No afirmes pentest ni certificación. Si falta evidencia, dilo.
```

**P5 · Sección del informe**
```text
Redacta la sección <n> del informe final para una comisión académica y municipal.
Audiencia: personas que no conocen el código.
Usa solo evidencia de <rutas>. Cada afirmación debe poder rastrearse.
Formato: párrafos cortos, bullets y capturas referenciadas.
Marca como parcial lo que la RTM declare parcial. No exageres.
```

**P6 · Manual de usuario**
```text
Redacta el manual del perfil <rol> con pasos numerados y capturas.
Cubre el flujo feliz y dos errores frecuentes.
Cada paso: acción, resultado esperado y dónde se ve.
No inventes botones ni rutas; usa las rutas reales del proyecto.
```

**P7 · Guion de demo**
```text
Arma un guion de 4 minutos para demostrar compromiso, evidencia y aprobación.
Actores: Camila Rojas, Rodrigo Salas y Paula Muñoz.
Incluye clics exactos, datos de demo y qué decir en cada paso.
Agrega un plan B si falla AWS. No recorras módulos irrelevantes.
```

**P8 · Evidencia de colaboración**
```text
Revisa git log, ramas y PR. Genera una tabla de contribución por integrante.
No inventes autoría. Si no hay evidencia, dilo y propone cómo generarla éticamente.
Incluye comandos para reproducir la evidencia.
```

## 13. Rutina semanal

**Lunes**
- Elegir tres objetivos de la semana.
- Convertir cada uno en una tarjeta con criterio de aceptación.
- Crear ramas y asignar responsable.

**Martes a jueves**
- Un cambio por rama; un commit por cambio; una verificación por commit.
- Revisión cruzada antes de merge.
- Actualizar RTM y documento técnico el mismo día.

**Viernes**
- Correr la puerta completa.
- Congelar capturas y evidencias.
- Actualizar el informe y el estado de requisitos.
- Anotar qué quedó parcial y qué se hará la próxima semana.

## 14. Métricas para saber si vas bien

- Porcentaje de requisitos verificados, no de requisitos escritos.
- Número de P0 abiertos; debe ser cero antes de presentar.
- Número de pruebas en verde y fecha de la última corrida.
- Número de capturas incorporadas al informe.
- Número de PR revisados por otra persona.
- Número de enlaces rotos en la documentación; debe ser cero.
- Minutos reales del ensayo de la demo; deben ser menos de diez.
- Preguntas de la comisión que no puedes responder; cada una es una tarea.

## 15. La regla que más te va a servir

- No pidas "haz todo".
- Pide "haz esta parte, con este criterio, verifícala así y dime qué no pudiste probar".
- Si el pedido no cabe en seis líneas, todavía no está claro.
- Si la IA no puede citar archivo y línea, no es un hallazgo; es una opinión.
- Si no puedes defenderlo sin el chat, no lo pongas en el informe.
