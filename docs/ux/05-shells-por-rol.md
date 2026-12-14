# Shells por rol y cargo — lenguaje de la planilla del cliente

- Fecha: 2026-12-13.
- Fuente: `docs/source/material/Copia INACAP 3ER COMPAÑIAS MATRIZ SGR TRIMESTRE 2026 REV.xlsx`.
- Regla: la interfaz usa los nombres de las hojas y columnas del Excel; no se inventa un vocabulario paralelo.
- **Retirado el 2026-12-14.** El paquete `apps/common/shells/` se eliminó: repetía el mismo diccionario cinco veces y solo renombraba ocho textos. El vocabulario del Excel se conserva en `apps/common/lenguaje.py`, `apps/common/menu.py` y las vistas, en caja normal. Este documento queda como referencia histórica.

## 1. Hoja por rol y cargo

- `admin` → **METAS POR CARGO** / **RESUMEN** / **SEMAFORO** / **TUBO** / **CARTAS** / **RECLAMOS**.
- `coordinador` → **RESUMEN** / **SEMAFORO** / **METAS POR CARGO** / **TUBO** / **CARTAS**.
- `delegado` (rol, no cargo) → **RESUMEN** / **TUBO DE TRABAJO** / **CARTAS** / **RECLAMOS** / **METAS POR CARGO**.
- `verificador` → **TUBO DE TRABAJO** / **POR VERIFICAR** / **EVIDENCIAS** / **CARTAS**.
- `consulta` → **RESUMEN** / **SEMAFORO**.
- `funcionario` con cargo:
  - `apoyo-administrativo` → **AP ADM.** / **APOYO ADMINISTRATIVO**.
  - `gestor-social` → **G. SOCIAL** / **GESTOR SOCIAL**.
  - `organizaciones-comunitarias` → **T. OO.CC.** / **TERRITORIAL OO.CC.**.
  - `coordinador-de-servicios-comunitarios` → **COOR. DISERCO** / **COORDINADOR DISERCO**.
  - `gestion-y-planificacion` → **PLAN y CON** / **PROF PLANIF Y CONTROL**.
  - `gestor-de-compras-y-proyectos` → **G. COMPRAS** / **GESTOR DE COMPRAS Y PROYECTOS**.
  - `gestor-de-seguridad` → **GES SEG** / **GESTOR SEGURIDAD** (si el cargo existe en la instalación).
- El cargo `delegado` fue eliminado el 2026-12-13. `delegado` es solo rol; conserva sus permisos y su shell. La migración `sgr/0013` limpia usuarios, áreas e indicadores que lo referenciaban.

## 2. Columnas del cliente

**PONDERACION Y COMISIONES**
- `ITEM`
- `PONDERADOR`
- `META TRIMESTRE`
- `AVANCE ACTUAL META`
- `% DE CUMPLIMIENTO MAX 150%`
- `CUMPLIMIENTO PONDERADO`

**SEMAFORO / RESUMEN**
- `AREA`
- `RESPONSABLE`
- `OBJETIVO AL DIA DE HOY`
- `0.6`
- `AVANCE`
- `🚥`
- `ultimo ingreso`
- `dias pasados ala fecha de hoy`
- `N° INGRESOS`
- `INGRESOS DIARIOS`

**TUBO**
- `Colaborador`
- `INGRESADO`
- `PENDIENTE`
- `EN PROCESO`
- `REALIZADO`
- `% REALIZADO`

El sistema conserva el estado interno `por_verificar`; en el resumen del cliente se suma a `EN PROCESO` para respetar las cuatro etapas del Excel.

**CARTAS**
- `Fecha`, `Nº`, `PARA`, `REMITE`, `FONO CONTACTO`, `ACTIVIDAD O TEMA`, `FECHA DE LA ACTIVIDAD`, `ENCARGADO DE SEGUIMIENTO`, `ESTADO`, `PRONUNICAMIENTO`, `DERIVADA A`, `OBSERVACION`, `UNIDAD`, `ESTATUS`, `ESTADO`.

## 3. Ítems por cargo

- **AP ADM.**: ATENCION DE USUARIO TELEFONO Y PRESENCIAL; LLAMADAS PREVENTIVAS A USUARIOS; INFORME DE INVENTARIOS; INFORME A COMUNICACIONES.
- **G. SOCIAL**: ATENCIÓN SOCIAL A USUARIO PRESENCIAL; VISITA TERRENO; ENTREGA INFORME; ENTREGA BENEFICIO; EMERGENCIA.
- **T. OO.CC.**: ATENCION DE USUARIO TELEFONO Y PRESENCIAL; VISITAS, REUNIONES CON ORGANIZACIONES; CONFORMACION DE ORGANIZACIONES; GESTION DE TALLERES Y ACTIVIDADES.
- **COOR. DISERCO**: INFORMES PERSONAL; INFORME TRABAJO; OPERATIVO DELEGACION; OPERATIVO DISERCO.
- **PLAN y CON**: REUNION SEMANAL CON EL EQUIPO; SOLUCION DE PROBLEMAS A USUARIOS PARTICULARES; EMERGENCIA; SOLUCIONES DE INGRESOS AL TUBO.
- **GES SEG**: FORMACION DE COMITES DE SEGURIDAD; LEVANTAMIENTO DE INCIVILIDADES; GESTION DE MEDIACION; RECUPERACION DE ESPACIOS PUBLICOS.

## 4. Implementación

- `apps/common/shells.py` define la shell, la hoja, los ítems y las etiquetas de menú/acciones.
- `apps/common/contexto.py` expone `shell` a todas las plantillas.
- `apps/common/menu.py` usa `shell.etiqueta()` y `shell.grupo()` para renombrar el menú por rol y cargo.
- `apps/panel/servicios.py` usa la hoja como título del panel y traduce las acciones principales.
- `templates/inicio.html` muestra la hoja, el subtítulo y los ítems del cargo.
- `templates/sgr/metas_por_cargo.html` usa las columnas y las hojas del Excel.
- `apps/tubo/views.py` y `apps/tubo/forms.py` usan el lenguaje del **TUBO**: actividad/solicitud/problema, INT EXT, solicitante, territorio, responsable, área/persona apoyo, fecha de compromiso, estatus y unidad.
- `apps/sgr/informes.py` agrega `hoja` a cada cargo y suma `por_verificar` a `en_proceso` en el resumen del cliente.
- `GET /api/v1/sgr/summary/` devuelve `hoja` por cargo para que la app móvil use el mismo nombre.

## 5. Pendiente

- La app Android aún no replica las shells por cargo; el contrato API ya entrega `hoja`.
- La semilla usa pesos iguales por cargo para que el total sume 100 %; los pesos exactos del Excel se conservan en el material fuente y en la prueba del ejemplo `2.944`.
- La hoja **G. COMPRAS** no existe en el Excel; se deja como shell de cargo sin matriz completa.
