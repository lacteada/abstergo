# Compatibilidad web

- Fecha: 2026-12-13.
- Requisito: RNF-013, Chrome y Edge institucionales, escritorio y móvil.
- Estado: **declarado con matriz de prueba; capturas manuales pendientes**.

## Matriz objetivo

| Navegador | Versión | Escritorio | Móvil | Estado |
|---|---|---|---|---|
| Chrome | última estable institucional | 1440×900 | 390×844 | Manual pendiente |
| Edge | última estable institucional | 1440×900 | 412×915 | Manual pendiente |
| Chrome Android | última estable | — | 390×844 | Manual pendiente |
| Edge Android | última estable | — | 412×915 | Manual pendiente |

## Criterios

- Sin desbordes horizontales en 390 px.
- Formularios utilizables con teclado y zoom 200 %.
- Tablas con desplazamiento horizontal controlado.
- Navegación por teclado con foco visible.
- Sin dependencia de plugins ni de características no soportadas.

## Evidencia

- `meta name="viewport"` presente en la base.
- Pruebas de interfaz en `verificar_ui.py`.
- Capturas de escritorio y móvil en `docs/entrega/guion-capturas.md`.
- Cualquier excepción se registra como incidencia y se documenta.

## Limitación

- No hay laboratorio de dispositivos ni matriz automatizada de navegadores.
- La compatibilidad se declara sobre las versiones institucionales y se valida manualmente al cierre.
