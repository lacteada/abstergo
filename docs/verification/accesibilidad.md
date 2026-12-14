# Auditoría de accesibilidad · 2026-12-14

- Alcance: plantillas HTML y hojas de estilo del sistema.
- Método: `python scripts/verificar_accesibilidad.py`, ejecutado también dentro de `scripts/verificar.sh`.
- Resultado: **ACCESIBILIDAD OK**.

## Reglas comprobadas

- El documento declara `lang`.
- Toda imagen tiene `alt`.
- Todo enlace o botón que solo muestra un icono declara `aria-label` o `title`.
- Toda hoja que anula `outline` declara `:focus-visible`.

## Lo que la regla no cubre

- Contraste de color medido con navegador.
- Recorrido completo con lector de pantalla.
- Sesión de usabilidad con funcionarios.

Esas tres piezas son operativas y quedan como declaración de alcance (RNF-011).
