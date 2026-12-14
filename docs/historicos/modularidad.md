# Modularidad y atomicidad

- Fecha: 2026-12-13.
- Objetivo: que el código nuevo viva en módulos pequeños, con una sola responsabilidad, y que los cambios se puedan revisar y revertir por separado.
- Referencia de trabajo: `~/.commandcode/plans/refactor-modularidad.md`.

## Paquetes nuevos

- `apps/common/lenguaje.py`: vocabulario único del cliente; columnas, hojas, ítems, estados y etiquetas de formulario. No importa Django.
- `apps/common/permisos/`: `roles.py` (matriz por rol), `cargos.py` (matriz por cargo), `consulta.py` (`puede`, `codigo_de`, `modulos_de`) y `__init__.py` que reexporta la API histórica.
- `apps/common/shells/`: `modelos.py` (`Shell`), `cargos.py` (shells por cargo), `roles.py` (shells por rol), `resolucion.py` (`shell_de`) y `__init__.py` que reexporta.
- `apps/sgr/informes/`: `cargos.py` (áreas, ausencias, días), `matriz.py` (matriz y resumen de delegación), `tubo.py` (resumen del tubo), `excel.py` (exportación), `serializacion.py` (JSON para la API) y `__init__.py` que reexporta.
- `apps/sgr/forms/`: `configuracion.py` (período, área, indicador, meta), `operacion.py` (registro, evidencia, ajuste, ausencia, validación) y `social.py` (comentario, alerta), con `__init__.py` que reexporta los formularios históricos.

## Reglas

- Un módulo de lógica, vista, serializer o seed no supera **300 líneas**. Si crece, se parte por caso de uso.
- Los modelos y las migraciones quedan fuera del límite: Django los trata como una unidad de esquema.
- Cada paquete mantiene un `__init__.py` que reexporta los nombres públicos; así no se tocan `urls.py`, templates ni tests.
- Los imports dentro de un paquete usan ruta absoluta (`from apps.sgr.models import ...`), no `from .models`.
- Los paquetes nuevos de `apps.common` no importan dominio; el resto de `apps.common` es legado y el gate solo vigila los paquetes nuevos.
- `apps.sgr.informes` no importa `apps.common.shells`; usa `apps.common.lenguaje`.
- El dominio no importa `apps.api` ni `apps.panel`.
- `apps.api` puede importar dominio y `common`; es la capa de entrada.
- No se agrega una feature nueva a `api/serializers.py`, `api/views.py`, `sgr/views.py`, `tubo/views.py` ni `cargar_datos.py`; se crea el módulo del dominio y se reexporta.

## Estado del refactor

- Hecho: vocabulario único, paquete de permisos, paquete de shells y paquete de informes.
- Hecho: la serialización de la matriz salió de `api/views.py` y vive en `sgr/informes/serializacion.py`.
- Hecho: gate `scripts/verificar_modularidad.py` y test de imports en `apps/common/test_modularidad.py`.
- Hecho: `sgr/forms.py` se partió en `sgr/forms/` al superar el tope de 308 líneas; la API de imports se mantiene.
- Hecho: `MetasPorCargo` salió a `sgr/views_metas.py`; `sgr/views.py` bajó a 758 líneas.
- Pendiente: partir `panel/management/commands/cargar_datos.py`.
- Pendiente: partir `api/serializers.py` y `api/views.py`.
- Pendiente: partir `sgr/views.py` y `tubo/views.py`.

## Tamaños actuales

- `apps/api/serializers.py`: 1.105 líneas. Pendiente.
- `apps/sgr/views.py`: 758 líneas. Pendiente el resto de la partitura.
- `apps/sgr/views_metas.py`: 100 líneas. Extraído.
- `apps/tubo/views.py`: 713 líneas. Pendiente.
- `apps/panel/management/commands/cargar_datos.py`: 651 líneas. Pendiente.
- `apps/api/views.py`: 543 líneas. Pendiente.
- Paquetes nuevos: todos por debajo de 200 líneas por módulo; `sgr/forms/operacion.py` es el mayor.

## Cómo agregar código

- Vocabulario o columna del cliente: `apps/common/lenguaje.py`.
- Permiso de rol: `apps/common/permisos/roles.py`; de cargo: `apps/common/permisos/cargos.py`.
- Shell de rol: `apps/common/shells/roles.py`; de cargo: `apps/common/shells/cargos.py`.
- Cálculo o informe SGR: módulo nuevo en `apps/sgr/informes/` y export en `__init__.py`.
- Endpoint o serializer: módulo nuevo en el paquete de dominio; no en el archivo monolítico.
- Seed: módulo nuevo en `apps/panel/seed/` cuando se haga el corte.

## Verificación

- Después de cada corte: `bash scripts/verificar.sh` → `VERIFICACIÓN OK`.
- El gate incluye `MODULARIDAD OK · 7 archivos heredados con tope fijo`.
- Mínimo: `manage.py check`, `ruff` y las pruebas del dominio afectado.
- El corte solo se considera cerrado si no cambia comportamiento y los 217 tests siguen en verde.
