# Guion de capturas manuales

- Momento: al final, con la versión congelada y la base de demo cargada.
- No se generan capturas automáticas: este documento es la lista de trabajo.
- Usuarios: `admin@demo.cl`, `paula.munoz@demo.cl`, `camila.rojas@demo.cl`, `rodrigo.salinas@demo.cl`.
- Contraseña: la definida en `USUARIOS_PASSWORD_INICIAL`.
- Datos: solo sintéticos `@demo.cl`; no mostrar correos, RUT ni nombres reales.
- Formato: PNG; escritorio 1440×900; móvil 1080×2400.
- Carpeta destino: `docs/entrega/capturas/`.
- Nombre: `NN-pantalla-rol.png`, por ejemplo `03-metas-por-cargo-delegado.png`.

## Lista mínima

| # | Pantalla | Rol | Ruta / acción | Archivo |
|---|---|---|---|---|
| 01 | Login | pública | `/login/` | `01-login.png` |
| 02 | Inicio del admin | admin | `/` | `02-inicio-admin.png` |
| 03 | Metas por cargo | admin o coordinador | `/sgr/metas-por-cargo/` | `03-metas-por-cargo.png` |
| 04 | Pestaña de un funcionario | delegado | `/sgr/metas-por-cargo/?cargo=G.%20SOCIAL&area=<pk>` | `04-metas-funcionario.png` |
| 05 | Exportación Excel | delegado | botón “Exportar Excel” | `05-exportacion-excel.png` |
| 06 | Tubo de trabajo | funcionario | `/tubo/tablero/` | `06-tubo-funcionario.png` |
| 07 | Mis compromisos | funcionario | `/tubo/tareas/` o botón “Ver todos” | `07-mis-compromisos.png` |
| 08 | Detalle de compromiso | funcionario | `/tubo/tareas/<pk>/` | `08-detalle-compromiso.png` |
| 09 | Cierre con evidencia | funcionario | `/tubo/tareas/<pk>/cerrar/` | `09-cierre-evidencia.png` |
| 10 | Caso social con tres gestiones | gestor social | `/casos/<pk>/` | `10-caso-social.png` |
| 11 | Verificación de evidencia | verificador | `/tubo/por-verificar/` | `11-por-verificar.png` |
| 12 | Decisión de verificación | verificador | `/tubo/tareas/<pk>/verificar/` | `12-verificacion.png` |
| 13 | Resumen y semáforo | delegado | `/sgr/tablero/` o `/panel/delegacion/` | `13-resumen-semaforo.png` |
| 14 | Cartas | delegado | `/tubo/cartas/` | `14-cartas.png` |
| 15 | Estado vacío | cualquiera | filtro sin resultados | `15-estado-vacio.png` |
| 16 | Error controlado | cualquiera | formulario inválido o sin permiso | `16-error.png` |
| 17 | Dashboard móvil | funcionario | app `SgrInicio` | `17-movil-dashboard.png` |
| 18 | Tubo móvil | funcionario | app `Mis compromisos` | `18-movil-tubo.png` |
| 19 | Detalle móvil | funcionario | app `CompromisoDetalle` | `19-movil-detalle.png` |
| 20 | Cierre móvil | funcionario | app `CerrarCompromiso` | `20-movil-cierre.png` |

## Recomendaciones

- Usar una ventana limpia, sin barras de herramientas ni datos personales.
- Capturar el estado con datos cargados; no mostrar la consola ni el correo del desarrollador.
- Si una pantalla requiere MFA, capturarla después del segundo factor.
- Para el informe, usar 12 a 20 capturas; las restantes quedan como anexo.
- Nombrar las imágenes con el número del guion para que el informe las referencie sin ambigüedad.
- Después de capturar, actualizar `docs/entrega/informe-final.md` y marcar B06 en la checklist.

## Criterio de cierre de B06

- Carpeta `docs/entrega/capturas/` con al menos 12 PNG.
- Una captura de escritorio y una móvil por flujo crítico.
- Referencia explícita desde el informe final.
- Ninguna imagen con datos reales o credenciales visibles.
