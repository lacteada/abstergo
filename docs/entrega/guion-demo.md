# Guion de demostración — 10 minutos

- Versión: 2026-12-13.
- Objetivo: mostrar el flujo completo del SGR y la app del funcionario sin depender de datos reales.
- Usuarios demo: `admin@demo.cl`, `paula.munoz@demo.cl`, `camila.rojas@demo.cl`, `rodrigo.salinas@demo.cl`, `ignacio.herrera@demo.cl`.
- Contraseña: la definida en `USUARIOS_PASSWORD_INICIAL`.

## Reparto

- **Sebastián**: contexto, arquitectura, administración, cierre y limitaciones.
- **Demina**: flujo del funcionario, atenciones, caso social, metas por cargo.
- **Gabriel**: verificación, seguridad, operación y app Android.
- Si falta alguien, el bloque se reasigna y se avisa al inicio.

## Bloques

### 0:00–1:30 · Contexto y alcance (Sebastián)

- Problema: registrar y verificar la gestión municipal por delegación, cargo y período.
- Alcance: 6 roles, 6 cargos operativos, SGR, tubo, atenciones, casos, API y app del funcionario.
- Aclarar desde el inicio: la app móvil cubre **solo el tubo del funcionario**; la verificación y los tableros se muestran en web.
- Mostrar `docs/architecture/arquitectura.md` y el diagrama de clases.

### 1:30–4:00 · Funcionario (Demina)

- Entrar como `camila.rojas@demo.cl`.
- Mostrar dashboard: conteos del tubo y próximos compromisos.
- Registrar actividad, adjuntar evidencia y cerrar un compromiso.
- Abrir un caso social, mostrar las tres gestiones y el historial de llamadas.
- Mostrar “Metas por cargo”: pestaña del cargo, pestaña de Camila, ponderación, avance y semáforo.
- Cerrar con la idea: el funcionario registra; no valida su propia evidencia.

### 4:00–5:30 · Verificación (Gabriel)

- Entrar como `rodrigo.salinas@demo.cl`.
- Abrir la cola “Por verificar”.
- Revisar la evidencia y el contexto de la actividad.
- Aprobar un compromiso y rechazar otro con observación.
- Mostrar que la auto-validación está bloqueada.
- Volver al tablero y mostrar el cambio de estado.

### 5:30–7:30 · Administración y resultados (Sebastián y Demina)

- Entrar como `paula.munoz@demo.cl`: resumen de la delegación, tubo y metas por cargo.
- Entrar como `admin@demo.cl`: usuarios, roles, cargos, período, exportación Excel.
- Mostrar el informe de matriz con las columnas del cliente.
- Mostrar la semilla sintética y la ausencia de datos reales.

### 7:30–9:00 · App Android (Gabriel)

- Abrir la app y entrar como funcionario.
- Mostrar dashboard, lista del tubo, detalle y cierre con evidencia.
- Aclarar que la verificación y los tableros se hacen en web por alcance.
- Mostrar que la app compila en debug y que el release queda pendiente de TLS.

### 9:00–10:00 · Cierre y límites (Sebastián)

- Lo completo: roles, permisos, SGR, tubo, atenciones, casos, API, app del funcionario, 230 pruebas.
- Lo parcial: TLS público, capturas, PDF final y evidencia colaborativa; los requisitos quedaron en 100 verificados y 10 declarados.
- No afirmar que hay pentest ni alta disponibilidad; hay controles y un plan.
- Cerrar con la pregunta: ¿qué evidencia falta y dónde está?

## Caso representativo

- Camila Rojas registra una atención social y abre un caso.
- Adjunta evidencia a la actividad.
- El caso acumula tres gestiones y muestra llamadas.
- Rodrigo Salinas verifica la evidencia.
- Paula Muñoz ve el resumen de la delegación y el tubo actualizado.

## Contingencia

- Video grabado de 90 segundos con el flujo crítico.
- Capturas manuales del guion de `guion-capturas.md`.
- Base SQLite local con la semilla sintética.
- Si falla internet, mostrar capturas y el video; no improvisar datos reales.
- Si falla la app, mostrar el mismo flujo en web y explicar el alcance.

## Preguntas probables

1. **¿Qué problema resuelve?** Centraliza la gestión por delegación, cargo y período, con evidencia verificable.
2. **¿Cuántos roles hay?** Seis roles y seis cargos operativos; `delegado` es rol, no cargo.
3. **¿Cómo se evita que alguien valide lo propio?** La validación está en verificador/admin; el modelo y la API rechazan la auto-validación.
4. **¿Cómo se calcula el cumplimiento?** Avance/meta por ítem, ponderado, con topes y semáforo; el detalle está en `reglas-calculo.md`.
5. **¿Qué pasa si los ponderadores no suman 100 %?** El formulario bloquea superar 100 % y el período no se cierra si un área activa no suma 100 %.
6. **¿Dónde está la trazabilidad?** RTM, confirmación y cierre de requisitos; no se declara verificado sin prueba.
7. **¿Qué falta?** TLS público, capturas/PDF y colaboración; los requisitos están en 100/110 verificados y 10 declarados.
8. **¿La app móvil hace todo?** No: cubre el tubo del funcionario; verificación y tableros están en web.
9. **¿Cómo se protegen los datos?** MFA, RBAC, alcance por delegación, validadores, CSRF, archivos y semilla sintética.
10. **¿Cómo se despliega?** AWS, Gunicorn, Apache, MariaDB y systemd; el manual está en `docs/manuals/`.
11. **¿Cómo se prueba?** `make verify` / `scripts/verificar.sh`; 216 pruebas, `ruff` y smoke.
12. **¿Qué es lo más débil?** TLS, capturas y evidencia colaborativa; están declarados, no ocultos.
13. **¿Qué decisión dejaron fuera?** Multirrol: un rol principal por usuario; el cargo explica la diferencia funcional.
14. **¿Qué pasa si se cae AWS?** Hay respaldo local, video y capturas; el respaldo de base está scriptado, la copia externa queda pendiente.
15. **¿Qué harían después?** Certificado, PDF final, capturas y colaboración; no quedan parciales de requisitos.

## Materiales

- `docs/entrega/guion-capturas.md`.
- `docs/entrega/informe-final.md`.
- `docs/verification/cierre-requisitos-2026-12-13.md`.
- `docs/manuals/operacion.md` y `docs/manuals/tls.md`.
- Repositorio y este guion.
