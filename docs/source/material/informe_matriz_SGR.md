# Matriz SGR — Seguimiento · Gestión · Resultados
## Transcripción completa de la presentación y análisis de campos y funciones

> **Fuente:** `PRESENTACIÓN_MATRIZ_REGIMIENTO_RESULTADO.pdf` (20 láminas, 16:9).
> **Contexto:** sistema de seguimiento de gestión construido sobre Google Sheets / Google Drive para las delegaciones de la Ilustre Municipalidad de La Serena (Chile). Cada delegación tiene un libro con pestañas por cargo.
>
> **Convenciones de este documento**
> - El texto de las láminas está transcrito de forma literal (se mantienen sus giros y erratas).
> - Las capturas de Excel están transcritas como tablas. Donde algo se **deduce** (no está escrito en la presentación) se marca con 🔎 *Inferido*.
> - **Datos personales omitidos:** nombres de funcionarios, y nombres, RUT y teléfonos de vecinos, se reemplazaron por el cargo o por `[omitido]`, porque no aportan al diseño. Si los necesitas, están en el PDF original.
> - Las secciones 1 a 3 son la transcripción; las secciones 4 a 7 son el análisis para tu proyecto.

---

## Índice

1. [Transcripción lámina por lámina](#1-transcripción-lámina-por-lámina)
2. [Diccionario de campos por pestaña](#2-diccionario-de-campos-por-pestaña)
3. [Fórmulas y reglas de negocio (verificadas contra las capturas)](#3-fórmulas-y-reglas-de-negocio)
4. [Mapa de datos: entidades y relaciones](#4-mapa-de-datos-entidades-y-relaciones)
5. [Qué debe tener tu proyecto](#5-qué-debe-tener-tu-proyecto)
6. [Inconsistencias y puntos ambiguos de la matriz](#6-inconsistencias-y-puntos-ambiguos)
7. [Preguntas para aclarar con el cliente](#7-preguntas-para-aclarar-con-el-cliente)

---

# 1. Transcripción lámina por lámina

## Lámina 1 — Portada

> **PRESENTACIÓN**
> **MATRIZ SGR**
> **SEGUIMIENTO**
> **GESTIÓN**
> **RESULTADOS**

*SGR = Seguimiento, Gestión, Resultados.*

---

## Lámina 2 — Necesidad de orden y medición

> **NECESIDAD DE ORDEN Y MEDICIÓN**
> - Cada delegación funcionaba de manera independiente y sin relación interna con el resto de las delegaciones.
> - Cada quien velaba por su propio bienestar
> - No había registros de las solicitudes realizadas.
> - No había una herramienta de medición cada cual hacía la función o tarea que le acomodaba

---

## Lámina 3 — Llevar la estructura del banco a la municipalidad

> **Llevar la estructura del banco a la municipalidad**
> Mediante las herramientas de google, se crea una serie de planillas de información entrelazadas para poder lograr;
> 1.- Registro de actividades por funcionario
> 2.- Registro de compromisos con los vecinos
> 3.- Base de datos de servicios entregados
> 4.- Determinar tareas y funciones
> 5.- Manejo de plazos
> 6.- Llevar un resumen de las actividades

---

## Lámina 4 — 1.- Registro de actividades por funcionario

> Mediante la matriz, se detalla el cargo y las funciones que serán medidas o evaluadas
>
> Determinando los funcionarios que serán medidos de la organización. creando una pestaña por cada puesto

**Imagen (foto de stock):** personas trabajando en computadores en una oficina.

**Imagen (barra de pestañas de Google Sheets, dos filas).** Cada pestaña tiene un color distinto:

| Fila 1 | Fila 2 |
|---|---|
| **RURAL** (activa, azul celeste) | COOR DISERCO (magenta) |
| Calendario | PROY COM (verde) |
| TUBO | PLAN y CON (azul oscuro) |
| T OC (verde) | G. SEG (gris oscuro) |
| G. SOCIAL (naranja) | RECLAMOS |
| AP ADM. (amarillo) | SEMAFORO |
| SUP DISERCO | 🔒 RESUMEN (protegida con candado) |
| COOR DISERCO (magenta) | |

*Observación:* en la captura "COOR DISERCO" aparece al final de la fila 1 y al inicio de la fila 2 (es la misma pestaña, partida por el ancho de la imagen).

---

## Lámina 5 — Pestañas de funcionamiento

> La 1ra pestaña muestra la sucursal, en este caso delegación rural
> La 2da pestaña muestra el tubo de trabajo ( agenda Colectiva)
> luego vienen pestañas personales por cargo ( territorial Org comunitarias, gestor social, apoyo Administrativo, supervisor diserco, coordinador diserco, proyectos y compras, planificación y control, gestor seguridad
> Luego está la pestaña de semáforo con seguimiento al dia.
> y la última que muestra el resumen de la gestión

**Imagen:** la misma barra de pestañas de la lámina 4 (sin "Calendario"), en este orden:
`RURAL · TUBO · T OC · G. SOCIAL · AP ADM. · SUP DISERCO · COOR DISERCO · PROY COM · PLAN y CON · G. SEG · RECLAMOS · SEMAFORO · 🔒 RESUMEN`

**Equivalencia de pestañas ↔ cargos** (🔎 *Inferido* a partir de las siglas y del texto):

| Pestaña | Significado |
|---|---|
| RURAL | Ficha de la sucursal / delegación |
| TUBO | Tubo de trabajo (agenda colectiva) |
| T OC | Territorial Organizaciones Comunitarias |
| G. SOCIAL | Gestor social |
| AP ADM. | Apoyo administrativo |
| SUP DISERCO | Supervisor DISERCO |
| COOR DISERCO | Coordinador DISERCO |
| PROY COM | Proyectos y compras |
| PLAN y CON | Planificación y control |
| G. SEG | Gestor de seguridad |
| RECLAMOS | Registro de reclamos (no se explica en la presentación) |
| SEMAFORO | Seguimiento de avance al día |
| RESUMEN | Resumen de la gestión (protegida) |
| Calendario | Aparece solo en la lámina 4; no se explica |

---

## Lámina 6 — Pestaña personal

> **PESTAÑA PERSONAL**
> En la pestaña personal se detalla el funcionario, el cargo, las funciones a medir, las metas, los avances, cumplimientos y se realizan los ingresos personales realizados al día generando base de datos por actividades

**Imagen (captura de hoja personal, cargo "Territorial OO.CC."):**
Bloque superior (encabezado rojo) y, a la derecha, el logo "La Serena · Ilustre Municipalidad".

Fila de título: `ORG COM` · `[nombre del funcionario]` · `TERRITORIAL OO.CC.` · `( Cumplimiento Mínimo 80%)`

| ITEM | PONDERADOR | META TRIMESTRE | AVANCE ACTUAL | % DE CUMPLIMIENTO | CUMPLIMIENTO PONDERADO |
|---|---:|---:|---:|---:|---:|
| ATENCION DE USUARIO TELEFONO Y PRESENCIAL | 10% | 45 | 11 | 24% | 2,4% |
| VISITAS, REUNIONES CON ORGANIZACIONES | 15% | 24 | 3 | 13% | 1,9% |
| CONFORMACION DE DIRECTIVAS DEFINITIVA | 25% | 2 | 0 | 0% | 0,0% |
| GESTION DE TALLERES Y ACTIVIDADES | 15% | 24 | 6 | 25% | 3,8% |
| EMERGENCIA | 5% | 8 | 8 | 100% | 5,0% |
| SOLUCIONES AL INGRESO AL TUBO | 30% | 80% | 100,00% | 125% | 37,5% |
| **CUMPLIMIENTO TOTAL PONDERADO** | **100%** | **95** | **28** | | **50,6%** |
| FELICITACIONES — `MAX 3` | 10% | 3 | 0 | 0% | 0% |
| RECLAMOS | -20% | 0 | 0 | 0% | 0% |
| **CUMPLIMIENTO TOTAL PONDERADO** (final) | | | | | **50,6%** |

Bloque inferior: **base de datos de actividades** (registro diario). Columnas:

| Nº | FECHA | ACTIVIDAD/SOLICITUD / PROBLEMA | ACCIÓN | CONTACTO | FONO | INGRESO A TUBO | ITEM | CODIGO NUEVO | IMAGEN VERIF | verificador valido | resultado |
|---|---|---|---|---|---|---|---|---|---|---:|---:|
| 1 | 1/7/26 | Participación en Jornadas recreativas en el Pueblo de Lambert | *(vacío)* | `[omitido]` | `[omitido]` | NO | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | ORC711 | SI | 1 | 1 |
| 2 | 2/7/26 | Participación en Jornadas recreativas en Fundo Coquimbito | *(vacío)* | `[omitido]` | `[omitido]` | NO | GESTION DE TALLERES Y ACTIVIDADES | ORC722 | SI | 1 | 1 |

Detalles visuales relevantes:
- "INGRESO A TUBO" e "IMAGEN VERIF" son **listas desplegables** SI/NO.
- "ITEM" es una **lista desplegable con etiquetas de color** (cada ítem medible tiene su color).
- "CODIGO NUEVO" se ve con fondo verde claro (autogenerado); "resultado" con fondo verde.
- Las columnas visibles son A–I y P–S (hay columnas ocultas entre I y P).

---

## Lámina 7 — Pestaña personal (registro de actividades)

> **PESTAÑA PERSONAL**
> Las actividades se registran con fecha actividad contacto ítem a medir imagen verificadora y punto validado

**Imagen (hoja de actividades, filas 18–25; la fila 17 es el encabezado):**

| FECHA | ACTIVIDAD/ SOLICITUD/ PROBLEMA | ACCIÓN | NOMBRE DE CONTACTO | FONO | INGRESO A TUBO | ITEM | CODIGO FOTO | IMAGEN VERIF | verificador valido | resultado |
|---|---|---|---|---|---|---|---|---|---:|---:|
| 6/7/26 | Solicitud de Reunión por vehículos mal estacionados | Gestionar Reunión | `[omitido]` | `[omitido]` | SI | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | COM1761 | NO | 1 | 1 |
| 6/7/26 | Solicitud de Poda en Sector de Uruguay con Pasaje Totoral | Gestionar Poda | `[omitido]` | `[omitido]` | NO | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | COM1762 | NO | 1 | 1 |
| 7/7/26 | Consulta sobre proyectos de GORE | Gestión con Gestora del ORE | `[omitido]` | `[omitido]` | NO | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | COM1773 | NO | 1 | 1 |
| 7/7/26 | Salida a Terreno por solicitud de junta de vecinos Terrazas del Brillador por corte de calle Alvarez Zorrilla y señaléticva vial del sector con tránsito | Levantamiento de información y envío de solicitudes | `[omitido]` | `[omitido]` | NO | VISITAS, REUNIONES CON ORGANIZACIONES | COM1774 | NO | 1 | 1 |
| 7/7/26 | Consulta sobre estado de entrega de los fondos del Gore | Gestionar reunión con Analista ejecutor y gestor GORE | `[omitido]` | `[omitido]` | NO | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | COM1775 | NO | 1 | 1 |
| 7/7/26 | Solicitud de orientación trámite actualización de directiva en Banco Estado | Orientación telefónica | `[omitido]` | `[omitido]` | NO | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | COM1776 | NO | 1 | 1 |
| 8/7/26 | Salida de acompañamiento a firma de convenio con Presidente Asociación de Jubilados Pensionados y Montepiadas de La Serena. | Acompañamiento al Gobierno Regional con Gestor Gore | `[omitido]` | `[omitido]` | NO | VISITAS, REUNIONES CON ORGANIZACIONES | COM1787 | NO | 1 | 1 |
| 8/7/26 | Consulta sobre estado de subvenciones municipales | Atención y orientación sobre proceso | `[omitido]` | `[omitido]` | NO | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | COM1788 | NO | 1 | 1 |

*Nota:* en esta captura la columna se llama **CODIGO FOTO** (en la lámina 6 se llama CODIGO NUEVO): es la misma columna.

---

## Lámina 8 — Pestaña personal, área social

> **PESTAÑA PERSONAL AREA SOCIAL**
> EL ÁREA SOCIAL PUEDE PRESENTAR TRES ATENCIONES DEL MISMO USUARIO, POR LO QUE TIENEN SERVICIOS DEFINIDOS

**Imagen (hoja del gestor social, con 4 desplegables abiertos).** Pestañas visibles al pie: `+ ≡ · TUBO · ANTENA · ARF… · 3 GES SOC 1 (activa) · GES SOC2 · GES SOC3 · COOR DISERCO · PLAN y…`. Sobre el encabezado hay contadores (`SI 0 0`).

**Columnas de la hoja (en orden):**

| # | Columna | Tipo observado |
|---|---|---|
| 1 | Nº | correlativo |
| 2 | FECHA INGRESO | fecha |
| 3 | TIPO ATENCIÓN | desplegable |
| 4 | SUB ATENCIÓN | desplegable |
| 5 | USUARIO | texto (nombre del vecino) |
| 6 | RUT | texto |
| 7 | TELEFONO | texto |
| 8 | REQUIERE VISITA | SI/NO |
| 9 | INGRESO AL TUBO | SI/NO |
| 10 | PRIMERA GESTION | desplegable |
| 11 | FECHA PROGRAMADA A VISITA | fecha (o "No Aplica") |
| 12 | Observación | texto libre |
| 13 | SEGUNDA GESTION | desplegable |
| 14 | FECHA DE VISITA | fecha (o "No Aplica") |
| 15 | FECHA ENTREGA INFORME | fecha |
| 16 | TERCERA GESTION | desplegable |
| 17 | FECHA ENTREGA BENEFICIO | fecha |
| 18 | CODIGO | autogenerado (`SOC763`, `SOC764`, `SOC775`, `SOC776`, `SOC777`, `SOC788`, `SOC799`, `SOC71310`) |
| 19 | IMAGEN VERIF | SI/NO |
| 20 | verificador valido | 1 |
| 21 | resultado | 1 |

**Valores de los desplegables (tal como se ven):**

| TIPO ATENCIÓN | SUB ATENCIÓN | PRIMERA GESTIÓN | SEGUNDA GESTIÓN | TERCERA GESTIÓN |
|---|---|---|---|---|
| Tipo *(encabezado)* | INFORME APORTE ECONOMICO | 1RA GESTION *(encabezado)* | 2DA GESTION *(encabezado)* | 3RA GESTION *(encabezado)* |
| INFORMES SOCIALES | INFORME APORTE MATERIAL | ATENCIÓN SOCIAL A USUARIO PRESENCIAL | ENTREGA BENEFICIO | ENTREGA BENEFICIO |
| GESTION DE SUBSIDIOS | INFORME INSTITUCION | ENTREGA INFORME | ENTREGA INFORME | ENTREGA INFORME |
| DERIVACION | EXENCIÓN PAGO ASEO DOMICILIARIO | VISITA TERRENO | VISITA TERRENO | EMERGENCIA |
| OTRAS GESTIONES SOCIALES | ORIENTACION SOCIAL | EMERGENCIA | EMERGENCIA | OTROS |
| ENTREGA EMERGENCIA | IPS | OTRAS GESTIONES | OTROS | |
| OTROS | PGU | | | |
| | SAP | | | |
| | SUF | | | |
| | OTROS | | | |
| | ACTA DE ENTREGA | | | |

Filas de ejemplo visibles: fechas 06/07/2026 a 13/07/2026; en filas con tercera gestión pendiente se muestra el valor por defecto "3RA GESTION"; en filas sin visita se muestra "No Aplica".
Las opciones tienen **colores distintos** y cada lista tiene un ícono de lápiz (editar opciones).

---

## Lámina 9 — Verificadores

> **VERIFICADORES**
> Al momento de ingresar la fecha se crea un código que permite al usuario darle nombre a una fotografía relacionada con una actividad la que permite verificar la realización de la misma, quedando como registro y facilidad de comprobar generando el punto de logro

**Imagen:** recorte de las columnas `INGRESO A TUBO · ITEM · CODIGO FOTO · IMAGEN VERIF · verificador valido · resultado` con los mismos códigos de la lámina 7 (COM1761 … COM1788).

---

## Lámina 10 — Verificadores (Google Drive)

**Imagen izquierda — Google Drive, búsqueda "VERI":** carpetas compartidas, todas del mismo propietario:
- VERIFICADOR COMPAÑÍAS
- VERIFICADOR AV MAR
- VERIFICADOR RURAL
- VERIFICADOR CENTRO
- VERIFICADORES PAMPA

**Imagen derecha — carpeta "VERIFICADOR AV MAR":** archivos de imagen compartidos, nombrados con el código de la actividad + `REV`:
`COS724REV.jpeg`, `COS725REV.jpeg`, `COS738REV.jpeg`, `COS7711REV.jpeg`, `COS7814REV.jpeg` (propietario: una funcionaria; fechas de modificación "14 jul" y "3 ago").

---

## Lámina 11 — Pestaña personal (cálculo de cumplimiento)

> **PESTAÑA PERSONAL**
> Las actividades registradas generan una serie de números que van sumando a la gestión de cada funcionario generando porcentajes de las diferentes actividades medidas y dando referencias del cumplimiento

**Imagen (otro funcionario del mismo cargo, Territorial OO.CC.):**

| ITEM | PONDERADOR | META TRIMESTRE | AVANCE ACTUAL META | % DE CUMPLIMIENTO | CUMPLIMIENTO PONDERADO |
|---|---:|---:|---:|---:|---:|
| ATENCION DE USUARIO TELEFONO Y PRESENCIAL | 15% | 36 | 7 | 19% | 2,9% |
| VISITAS, REUNIONES CON ORGANIZACIONES | 20% | 24 | 6 | 25% | 5,0% |
| CONFORMACION DE DIRECTIVAS DEFINITIVA | 25% | 3 | 0 | 0% | 0,0% |
| GESTION DE TALLERES Y ACTIVIDADES | 20% | 20 | 3 | 15% | 3,0% |
| EMERGENCIA | 5% | 9 | 9 | 100% | 5,0% |
| SOLUCIONES AL INGRESO AL TUBO | 15% | 80% | 87,50% | 109% | 16,4% |
| **CUMPLIMIENTO TOTAL PONDERADO** | **100%** | **83** | **25** | | **32,3%** |
| *(fila sin nombre; en la lámina 6 es "FELICITACIONES")* | 10% | 3 | 0 | 0 | 0% |
| RECLAMOS | **-30%** | 0 | 0 | 0% | 0% |

**Hallazgo:** los **ponderadores y metas cambian entre funcionarios del mismo cargo** (ej.: Atención de usuario 10 % / meta 45 en la lámina 6 vs. 15 % / meta 36 aquí; Reclamos −20 % vs. −30 %). Es decir, la configuración es **por persona**, no solo por cargo.

---

## Lámina 12 — Pestaña personal: conceptos

> **PESTAÑA PERSONAL CONCEPTOS**
> **ITEM**; Actividades por las que el funcionario será medido
> **Ponderador**; el % de valor que se le da a esa tarea.
> **Meta trimestre**; el número de atenciones esperadas
> **Avance actual**; el número de atenciones logradas
> **% de cumplimiento**; la diferencia entre la meta y el avance actual
> **Cumplimiento ponderado**; el ponderador por el avance de cumplimiento

*(La lámina solo contiene texto.)* Nota: dice "la diferencia entre la meta y el avance", pero en los números se calcula como **avance ÷ meta** (ver sección 3).

---

## Lámina 13 — Tubo de trabajo: agenda colectiva

> **TUBO DE TRABAJO; AGENDA COLECTIVA**
> El tubo de trabajo es una agenda colectiva para registrar los compromisos a futuro permitiendo hacer un seguimiento por parte del delegado y cualquier funcionario, cambiando el estado de: INGRESADO PENDIENTE EN PROCESO REALIZADO, lo que permite tener un control y manejo cuando no podemos cumplir en fecha informando al usuario . que no explote la bomba

**Imagen (hoja "TUBO DE TRABAJO"):**
- Fila 1 (encabezado rojo): `TUBO DE TRABAJO` · `FECHA HOY` · `26 ago 2026` · `TRABAJO HECHO ~~TACHADO~~` · `45` (total de registros, sobre la columna UNIDAD).
- Fila 2 (títulos de columna, con filtros): 

| Col. | Título |
|---|---|
| A | N° |
| B | FECHA SOLICITUD |
| C | ACTIVIDAD / SOLICITUD / PROBLEMA |
| D | INT / EXT (interno o externo) |
| E | SOLICITANTE |
| F | TERRITORIO (desplegable con etiquetas de color) |
| G | RESPONSABLE (desplegable con etiquetas de color, nombres de funcionarios) |
| H | FECHA DE COMPROMISO |
| I | MES |
| J | ÁREA / PERSONA APOYO |
| K | AVANCE, OBSERVACIONES |
| L | ESTATUS (desplegable de color) |
| M | UNIDAD (valor 1 por fila; sirve para contar) |

**Filas visibles (filas 7–15 de la hoja; nombres de responsables omitidos):**

| N° | F. solicitud | Actividad / solicitud / problema | INT/EXT | Territorio | F. compromiso | Mes | Área / apoyo | Avance / observaciones | Estatus |
|---:|---|---|---|---|---|---:|---|---|---|
| 4 | 06/07/2026 | salida a terreno casa gabielas mistras con centro de madres las violetas | EXT | Latorre | 17/7/26 | 7 | adulto mayor | salida a terreno con centro de madres las violeta a cada de gabriela mistral | PENDIENTE |
| 5 | 06/07/2026 | Solicitud de Reunión por problemática de autos mal estacionados | INT | Toqui | 13/7/26 | 7 | Tránsito | *(vacío)* | PENDIENTE |
| 6 | 06/07/2026 | Taller alfabetizacion digital para mujeres | INT | Latorre | 13/7/ al 23 | — | Area Mujeres | Se realizara taller de alfabetizacion digital para mujeres, donde aprenderan a utilizar diferentes medios digitales, para su autonomia economica | REALIZADO |
| 7 | 02/07/2026 | SOLICITUD DE ILUMINACION EN FINAL DE CALLE PANAMA / AGRUPACION RAICES DEL BARRIO ASCUI | INT | Zorrilla | 2/8/26 | 8 | SECCION ALUMBRADO PUBLICO | SE SOLICITA UNA REUNION EN TERREONO CON ALUMBRADO PUBLICO, PARA VER LA FACTIBILIDAD DE INSTALACION ILIMINACION EN EL SECTOR DE BARRIO ASCUI | PENDIENTE |
| 8 | 01/06/2026 | ~~SE SOLICITA MAQUINARIA PESADA PARA EL SECTOR DE LA VARILLA~~ | ~~INT~~ | *(seleccion)* | ~~10/7/26~~ | 7 | DISERCO / MAQUINARIA CDN | ~~SE REQUIERE EL PERFILADO DEL CAMINO LA VARILLA …~~ (texto tachado) | REALIZADO |
| 9 | 07/07/2026 | SE SOLICITA EVALUACION Y RETIRO DE ESCOMBROS EN CALLE BALMACEDA 109 | INT | *(seleccion)* | 10/8/26 | 8 | DISERCO / SECCION ASEO | SE SOLICITA LA EJECUCION DEL RETIRO A SECCION ASEO / CON INFORME GENERADO POR EL AREA SOCIAL / SE DA UN MES A ESPERA DE RESPUESTAS | EN PROCESO |
| 10 | 06/07/2026 | solicitud de repintados JJVV doña gabriela: Brillador con zancarron, Brillador con alejabdro flores, Zancarron con primo nobel, Zancarron con jj latorre | EXT | Latorre | 31/8/26 | 8 | transito | Se realiza derivacion de repintados de JJVV doña gabriela | EN PROCESO |
| 11 | 06/07/2026 | solicitud de repintados JJVV Libertador bernardo o´higgins: alejandro flores con la conquista, gaspar marin con la conquista. | EXT | Latorre | 31/8/26 | 8 | transito | Se realiza derivacion de repintados de JJVV Libertador bernardo o´higgins | EN PROCESO |
| 12 | 06/07/2026 | poda jjvv doña gabriela en calle premio nobel pasado rio cogoti | EXT | Latorre | 31/8/26 | 8 | DISERCO | Se solicita poda para jjvv doña gabriela | EN PROCESO |

Comportamientos visuales observados:
- La **fecha de compromiso se pinta de rojo** cuando está vencida respecto de "FECHA HOY" (26 ago 2026 en la captura) — 🔎 *Inferido*; en la captura, las fechas de julio y 2/8 salen rojas y las del 31/8 no.
- El **estado REALIZADO tacha** el texto de la fila (de ahí el encabezado "TRABAJO HECHO TACHADO").
- Las filas **PENDIENTE** tienen el campo de avance en rojo.
- Colores de estatus: PENDIENTE = rojo, EN PROCESO = azul, REALIZADO = verde.

---

## Lámina 14 — Tubo de trabajo: resumen colectivo

> **TUBO DE TRABAJO; RESUMEN COLECTIVO**
> Cada funcionario alimenta esta agenda lo que nos permite visualizar el % realizado por funcionario y de la totalidad de la delegación.
> valor de cumplimiento afecta en su puntaje ya que se exige un cumplimiento del 80%.
> además se puede ver el porcentaje de actividades pendientes de realizar.
> info linkeada a puntaje de cada funcionario

**Imagen (tabla resumen, columnas Q–V):**

| Colaborador | INGRESADO | PENDIENTE | EN PROCESO | REALIZADO | % REALIZADO |
|---|---:|---:|---:|---:|---:|
| Coordinador servicios comunitarios | 6 | 2 | 2 | 2 | 33,33% |
| Gestor social | 4 | 0 | 0 | 4 | 100,00% |
| *(funcionario sin registros)* | 0 | 0 | 0 | 0 | 0 |
| Servicio a la Comunidad y Gestor Ambiental | 0 | 0 | 0 | 0 | 0 |
| Territorial OO.CC. (CAM) | 12 | 1 | 10 | 1 | 8,33% |
| *(funcionario sin registros)* | 0 | 0 | 0 | 0 | 0 |
| **TOTALES** | **45** | **5** | **20** | **20** | **OK** (celda verde) |
| *(porcentajes sobre el total)* | 100% | 11,11% | 44,44% | 44,44% | 44,44% |

Encabezados con colores: INGRESADO = amarillo, PENDIENTE = rojo, EN PROCESO = azul, REALIZADO = verde.

---

## Lámina 15 — Semáforo: seguimiento de avance al día

> **SEMÁFORO; SEGUIMIENTO DE AVANCE AL DIA**

**Imagen (tabla principal + dos cuadros a la derecha):**

| AREA | RESPONSABLE | OBJETIVO AL DIA DE HOY | 60% | AVANCE | 🚦 |
|---|---|---:|---:|---:|---|
| GESTOR SOCIAL 1 | `[funcionario]` | 50,55% | 30,3% | 116,9% | 🟩 verde |
| GESTOR SOCIAL 4 | `[funcionario]` | 50,55% | 30,3% | 93,6% | 🟩 verde |
| GESTOR SOCIAL 3 | *(sin asignar)* | 50,55% | 30,3% | 57,2% | 🟩 verde |
| GESTOR SOCIAL 2 | `[funcionario]` | 50,55% | 30,3% | 56,1% | 🟩 verde |
| PLANIFICACIÓN Y GESTIÓN | `[funcionario]` | 50,55% | 30,3% | 49,4% | 🟧 naranja |
| COOR SERV. COMU | `[funcionario]` | 50,55% | 30,3% | 17,5% | 🟥 rojo |
| APOYO ADMINISTRATIVO | `[funcionario]` | 50,55% | 30,3% | 46,1% | 🟧 naranja |
| GESTOR SOCIAL 5 | `[funcionario]` | 50,55% | 30,3% | 37,1% | 🟧 naranja |
| TERRITORIAL OO.CC. 3 | `[funcionario]` | 50,55% | 30,3% | 21,9% | 🟥 rojo |
| TERRITORIAL OO.CC. 2 | `[funcionario]` | **39,56%** | **23,7%** | 15,5% | 🟥 rojo |
| TERRITORIAL OO.CC. 1 | `[funcionario]` | 50,55% | 30,3% | 18,0% | 🟥 rojo |
| TERRITORIAL OO.CC. 4 | `[funcionario]` | 50,55% | 30,3% | 7,1% | 🟥 rojo |
| **PROMEDIO** | | 50,55% | 30,33% | 44,70% | 🟧 naranja |

Cuadros a la derecha:

| META SEGUN AVANCE DEL DIA | |
|---|---|
| 56 | 61,54% |
| 26 ago 2026 | 100% *(celda roja)* |

| META SEGUN AVANCE DEL DIA | |
|---|---|
| FECHA INICIO | 1/07/2026 |
| FECHA TERMINO | 30/09/2026 |
| DIAS | 91 |
| PORCENTAJE DIARIO | 1,10% |

---

## Lámina 16 — Semáforo (explicación)

> **SEMÁFORO; SEGUIMIENTO DE AVANCE AL DIA**
> El semáforo nos muestra el cumplimiento al dia de cada funcionario si esta cumpliendo con sus metas esperadas, ya que como se mide el trimestre son metas de 100% en 90 días.
> lo que nos permite controlar lo que se espera avanzar diariamente

**Imagen:** la misma tabla de la lámina 15.

---

## Lámina 17 — Semáforo (cuadro resumen)

> **SEMÁFORO; SEGUIMIENTO DE AVANCE AL DIA**
> El cuadro resumen muestra
> fecha de hoy
> fecha inicio de la medición
> fecha término de la medición
> días totales de la medición
> días de avance
> % diario esperado
> % de avance logrado

**Imagen:** los dos cuadros "META SEGUN AVANCE DEL DIA" de la lámina 15 (56 días → 61,54 %; 26 ago 2026 → 100 %; inicio 1/07/2026; término 30/09/2026; 91 días; 1,10 % diario).

---

## Lámina 18 — Resumen delegación: semáforo + datos

> **RESUMEN DELEGACIÓN; SEMÁFORO + DATOS**
> El cuadro resumen muestra LA FECHA del último ingreso, días pasados desde ultimo ingreso, cantidad de ingresos, promedio de ingresos diarios

**Imagen (otra delegación; por los datos, distinta a la de la lámina 15):**
Encabezado superior: `26 ago 2026` (hoy) · `1 jul 2026` (inicio) · `56` (días transcurridos).

| AREA | RESPONSABLE | AVANCE | 🚦 | ÚLTIMO INGRESO | DÍAS PASADOS A LA FECHA DE HOY | N° INGRESOS | INGRESOS DIARIOS |
|---|---|---:|---|---|---:|---:|---:|
| GESTOR SOCIAL 1 | `[funcionario]` | 126,7% | 🟩 | 26/08/2026 | 0 *(celda roja)* | 426 | 7,61 |
| GESTOR SOCIAL 3 | `[funcionario]` | 109,3% | 🟩 | 26/08/2026 | 0 *(roja)* | 317 | 5,66 |
| PROF PLANIF Y CONTROL | `[funcionario]` | 95,7% | 🟩 | 26/08/2026 | 0 *(roja)* | 160 | 2,86 |
| TERRITORIAL OO.CC. 1 | `[funcionario]` | 64,8% | 🟩 | 26/08/2026 | 0 *(roja)* | 88 | 1,57 |
| GESTOR SOCIAL 2 | `[funcionario]` | 64,5% | 🟩 | 26/08/2026 | 0 *(roja)* | 404 | 7,21 |
| COORDINADOR DISERCO | `[funcionario]` | 61,0% | 🟩 | 26/08/2026 | 0 *(roja)* | 147 | 2,63 |
| APOYO ADMINISTRATIVO | `[funcionario]` | 27,4% | 🟧 | 26/08/2026 | 0 *(roja)* | 100 | 1,79 |
| **DELEGACION** | | | | | | **1642** | **29,32** |

Pie: `meta 50,60 %` · `logrado 78,50 %` (celda verde).

---

## Lámina 19 — Pestaña Delegación: cargos, funcionarios, cumplimiento ponderado

> **PESTAÑA DELEGACIÓN; CARGOS FUNCIONARIOS CUMPLIMIENTO PONDERADO**
> Se tiene una visión global del personal y las fechas de importancia, junto con las cifras alcanzadas por el equipo

**Imagen izquierda — "PONDERACION Y COMISIONES"** (columnas: PONDERADOR · META TRIMESTRE · AVANCE ACTUAL META · % DE CUMPLIMIENTO **MAX 150%** · TOTAL PONDERADO). Agrupada por cargo (etiqueta vertical a la izquierda):

| Cargo | Ítem | Pond. | Meta trim. | Avance | % cumpl. | Total pond. |
|---|---|---:|---:|---:|---:|---:|
| **APOY ADM** | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | 6% | 240 | 213 | 89% | 5,3% |
| | LLAMADAS PREVENTIVAS A USUARIOS | 5% | 90 | 0 | 0% | 0,0% |
| | INFORME DE INVENTARIOS | 3% | 1 | 1 | 100% | 3,0% |
| | INFORME A COMUNICACIONES | 5% | 12 | 2 | 17% | 0,8% |
| **T OO CC** | ATENCION DE USUARIO TELEFONO Y PRESENCIAL | 5% | 240 | 47 | 20% | 1,0% |
| | VISITAS, REUNIONES CON ORGANIZACIONES | 4% | 96 | 25 | 26% | 1,0% |
| | CONFORMACION DE DIRECTIVAS DEFINITIVA | 5% | 13 | 7 | 54% | 2,7% |
| | GESTION DE TALLERES Y ACTIVIDADES | 5% | 24 | 2,58 | 11% | 0,5% |
| **COSERCO** *(sic; probablemente DISERCO)* | INFORMES | 3% | 15 | 1 | 7% | 0,2% |
| | OPERATIVOS | 4% | 36 | 8 | 22% | 0,9% |
| | TALLERES | 5% | 12 | 0 | 0% | 0,0% |
| | TERRENO | 4% | 24 | 0 | 0% | 0,0% |
| | ATENCION REQUERIMIENTO USUARIO | 5% | 24 | 3 | 13% | 0,6% |
| **SOCIAL** | ATENCIÓN SOCIAL A USUARIO PRESENCIAL | 5% | 360 | 411 | 114% | 5,7% |
| | VISITA SOCIAL EN TERRENO | 5% | 48 | 74 | 154% | 7,7% |
| | ENTREGA INFORME | 4% | 120 | 56 | 47% | 1,9% |
| | ENTREGA BENEFICIO | 4% | 32 | 66 | 206% | 8,3% |
| **P Y C** | REUNION SEMANAL CON EL EQUIPO | 4% | 12 | 2 | 17% | 0,7% |
| | SOLUCION DE PROBLEMAS A USUARIOS PARTICULAR(ES) | 4% | 8 | 6 | 75% | 3,0% |
| | SOLUCIONES DE INGRESOS AL TUBO | 5% | 80% | 49% | 61% | 3,1% |
| | PENDIENTES EN TUBO MENOR A 10% | 5% | 10% | 11% | 50% | 2,5% |
| *(general)* | EMERGENCIA | 5% | 276 | 276 | 100% | 5,0% |
| | **CUMPLIMIENTO TOTAL PONDERADO** | **100%** | | | | **53,88%** |

Hay una columna a la izquierda con encabezado parcialmente visible "de trab…" (probablemente "tipo de trabajo").

**Imagen derecha — fechas y dotación:**

| CUMPLIMIENTO DE COMPAÑIAS | | | | |
|---|---|---|---|---|
| FECHA INICIO | DIA | DIAS TOTALES | DIAS AL CIERRE | FECHA CIERRE |
| 1 jul 2026 | | | | 30 sept 2026 |
| **JULIO AGOS SEP** | 56 | 91 | 35 | 26 ago 2026 *(hoy)* |

| DELEGACION (cargo) | COMPAÑIAS (funcionario) |
|---|---|
| DELEGADO | *(vacío)* |
| APOYO ADMINISTRATIVO | `[funcionario]` |
| TERRITORIAL OO.CC. 1 | `[funcionario]` |
| TERRITORIAL OO.CC. 2 | `[funcionario]` |
| TERRITORIAL OO.CC. 3 | `[funcionario]` (CAM) |
| TERRITORIAL OO.CC. 4 | `[funcionario]` |
| GESTOR SOCIAL 1 | `[funcionario]` |
| GESTOR SOCIAL 2 | `[funcionario]` |
| GESTOR SOCIAL 3 | *(vacío)* |
| GESTOR SOCIAL 4 | `[funcionario]` |
| GESTOR SOCIAL 5 | `[funcionario]` |
| PROF PLANIF Y CONTROL | `[funcionario]` |
| COORDINADOR DISERCO | `[funcionario]` |

*(Nota: "COMPAÑIAS" parece ser el nombre de una delegación/sucursal; coincide con una de las carpetas de verificadores de la lámina 10.)*

---

## Lámina 20 — Características y beneficios del modelo

> **CARACTERÍSTICAS Y BENEFICIOS DEL MODELO**
> 1.- Funciona con google drive, lo que permite un monitoreo en línea y un trabajo simultáneo actualizándose de manera inmediata, lo que nos facilita tener una foto real de que hace cada delegación y su grado de avance.
> 2.- Permite una comunicación directa entre las delegaciones y coordinadores del sistema a través de la misma plataforma, resolviendo de manera clara todas las dudas e inquietudes.
> 3.-Al ser nosotros creadores del sistema, podemos generar mejoras constantes y actualizaciones acorde a las necesidades que surgen ( agregar celdas, cambiar puntos de interés, cambiar ponderadores, etc.)
> 4.- Permite al delegado saber en qué tareas está cada funcionario y que cosas estan con fecha de compromiso, por lo que si el funcionario no está presente, se puede ver sin problemas su agenda en el tubo de trabajo. ( transversalidad)
> 5- Sirve como fuente de información para la generación de informes actualizados. Es por eso que esta herramienta sirve visualizar al dia, quien va bajo la línea del cumplimiento diario esperado, con la finalidad de apoyar, motivar y levantar a los colaboradores que van rezagados. (siempre desde el acompañamiento)
> 6) Por otra parte, visualiza si un funcionario no tiene el perfil de productividad para el cargo.
> 7) Permite verificar mediante fotos o llamados las actividades completadas

---

# 2. Diccionario de campos por pestaña

## 2.1 Estructura general del libro (una delegación = un libro)

| Pestaña | Tipo | Propósito |
|---|---|---|
| Ficha de la delegación (ej. RURAL) | Configuración / vista | Datos de la sucursal; lista de cargos y funcionarios; fechas del período; ponderaciones por cargo |
| Calendario | Apoyo (sin explicar) | — |
| TUBO | Colectiva | Agenda de compromisos a futuro de toda la delegación |
| Una pestaña **por cargo/funcionario** (T OC, G. SOCIAL / GES SOC 1-3, AP ADM., SUP DISERCO, COOR DISERCO, PROY COM, PLAN y CON, G. SEG) | Personal | Metas + registro diario de actividades |
| RECLAMOS | Registro | Reclamos (restan puntaje) — no se muestra |
| SEMAFORO | Reporte | Avance al día vs. esperado, por funcionario |
| RESUMEN | Reporte (protegida) | Resumen de gestión de la delegación |

## 2.2 Pestaña personal — bloque de metas (parte superior)

| Campo | Descripción | Tipo / origen |
|---|---|---|
| Nombre del funcionario | Dueño de la hoja | Texto / catálogo |
| Cargo | Ej. TERRITORIAL OO.CC. | Catálogo |
| Cumplimiento mínimo | 80 % (umbral exigido) | Parámetro |
| ITEM | Actividad medida | Catálogo por cargo |
| PONDERADOR | % de peso del ítem (los de un cargo suman 100 %) | Parámetro por persona |
| META TRIMESTRE | N.º de atenciones esperadas (o un % para el ítem "Soluciones al ingreso al tubo") | Parámetro por persona |
| AVANCE ACTUAL | N.º logrado | **Calculado** (conteo de registros por ítem) |
| % DE CUMPLIMIENTO | Avance ÷ Meta | Calculado |
| CUMPLIMIENTO PONDERADO | Ponderador × % cumplimiento | Calculado |
| CUMPLIMIENTO TOTAL PONDERADO | Suma de ponderados (± bonificación/penalización) | Calculado |
| FELICITACIONES | Bono: ponderador +10 %, máximo 3 | Parámetro + conteo |
| RECLAMOS | Penalización: ponderador negativo (−20 % o −30 %) | Parámetro + conteo |

## 2.3 Pestaña personal — registro de actividades (una fila = una actividad)

| Campo | Descripción | Tipo |
|---|---|---|
| Nº | Correlativo | Autonumérico |
| FECHA | Fecha de la actividad | Fecha |
| ACTIVIDAD / SOLICITUD / PROBLEMA | Qué ocurrió o qué pidió el vecino | Texto libre |
| ACCIÓN | Qué se hizo o se hará | Texto libre |
| CONTACTO (NOMBRE DE CONTACTO) | Persona atendida | Texto |
| FONO | Teléfono | Texto |
| INGRESO A TUBO | ¿Genera un compromiso a futuro? | SI / NO |
| ITEM | Ítem de medición al que suma | Lista desplegable (catálogo por cargo) |
| CODIGO FOTO / CODIGO NUEVO | Código único generado al ingresar la fecha; nombre para la foto | Autogenerado |
| IMAGEN VERIF | ¿Se subió foto verificadora? | SI / NO |
| verificador válido | Punto validado | 1 / 0 |
| resultado | Punto que suma a la gestión | 1 / 0 (verde) |

**Formato del código** 🔎 *Inferido* de las láminas 6, 7, 8 y 10:
`PREFIJO + MES + DÍA + N.º CORRELATIVO`
- `ORC711` → ORC · mes 7 · día 1 · n.º 1; `ORC722` → ORC · 7 · 2 · 2
- `COS724` → COS · 7 · 2 · 4; `COS7711` → COS · 7 · 7 · 11; `SOC71310` → SOC · 7 · 13 · 10
- Los códigos COM (`COM1761`…) llevan un dígito extra tras el prefijo (probablemente un identificador de funcionario o de hoja).
- El prefijo es de 3 letras y distingue cargo/hoja. El correlativo sigue subiendo entre días (no se reinicia diariamente).

**Foto verificadora:** el funcionario sube la foto a una carpeta de Drive (`VERIFICADOR <delegación>`) con el nombre `<CÓDIGO>REV.jpeg`.

## 2.4 Pestaña personal del área social (gestor social)

Mismos conceptos, pero cada fila es una **atención a un usuario con hasta 3 gestiones secuenciales**. Hay una hoja por gestor (GES SOC 1, 2, 3…). Campos (ver tabla de la lámina 8): fecha ingreso, tipo de atención, sub-atención, usuario, RUT, teléfono, requiere visita, ingreso al tubo, primera/segunda/tercera gestión con sus fechas (visita programada, visita, entrega informe, entrega beneficio), observación, código, imagen verificadora, verificador válido y resultado.

## 2.5 Tubo de trabajo

Ver tabla de la lámina 13 (13 columnas). Resumen colectivo en lámina 14.

## 2.6 Semáforo

| Campo | Descripción |
|---|---|
| AREA | Cargo (ej. Gestor Social 1) |
| RESPONSABLE | Funcionario |
| OBJETIVO AL DÍA DE HOY | % que debería llevar acumulado a la fecha |
| 60 % | Umbral inferior = 60 % del objetivo (30,3 = 0,6 × 50,55) |
| AVANCE | % de cumplimiento ponderado real |
| 🚦 | Color: verde / naranja / rojo |
| Cuadro de fechas | Hoy, fecha inicio, fecha término, días totales, días de avance, % diario esperado, % logrado |

## 2.7 Resumen de la delegación

| Campo | Descripción |
|---|---|
| Último ingreso | Fecha del último registro del funcionario |
| Días pasados a la fecha de hoy | Hoy − último ingreso |
| N.º de ingresos | Total de filas registradas |
| Ingresos diarios | N.º ingresos ÷ días transcurridos |
| Meta / logrado | Meta de la delegación vs. avance consolidado |

---

# 3. Fórmulas y reglas de negocio

Verificadas haciendo las cuentas con los números de las capturas.

| Regla | Fórmula | Verificación |
|---|---|---|
| % de cumplimiento del ítem | `avance ÷ meta` | 11 ÷ 45 = 24 % ✔ |
| Cumplimiento ponderado | `ponderador × % cumplimiento` | 10 % × 24 % = 2,4 % ✔ |
| Total ponderado | `Σ ponderados` | 2,4+1,9+0+3,8+5,0+37,5 = **50,6 %** ✔ (lámina 6) |
| Ponderadores del cargo | Suman 100 % | 10+15+25+15+5+30 = 100 ✔; en lámina 19 también 100 ✔ |
| Ítem tipo porcentaje | "Soluciones al ingreso al tubo": meta 80 %, avance = % de resueltos | 100 ÷ 80 = 125 % ✔; 87,5 ÷ 80 = 109 % ✔ |
| Sobrecumplimiento | **No se topa** en el ponderado | Entrega beneficio 206 % → 4 % × 206 % = 8,3 % ✔ |
| Total ponderado de la delegación (lámina 19) | Suma de los 22 ítems | 53,88 % ✔ |
| Tubo: % realizado | `REALIZADO ÷ INGRESADO` | 2 ÷ 6 = 33,33 % ✔; 1 ÷ 12 = 8,33 % ✔ |
| Tubo: totales | `INGRESADO = PENDIENTE + EN PROCESO + REALIZADO` | 5+20+20 = 45 ✔ |
| % diario esperado | `1 ÷ días totales` | 1 ÷ 91 = 1,10 % ✔ |
| Meta según avance del día | `días transcurridos ÷ días totales` | 56 ÷ 91 = 61,54 % ✔ |
| Ingresos diarios | `N.º ingresos ÷ días transcurridos` | 426 ÷ 56 = 7,61 % ✔; 1642 ÷ 56 = 29,32 ✔ |
| Días al cierre | `fecha cierre − hoy` | 91 − 56 = 35 ✔ |
| Umbral del semáforo (60 %) | `0,6 × objetivo del día` | 0,6 × 50,55 = 30,33 ✔ |

**Reglas explícitas en la presentación**
- Cumplimiento mínimo exigido: **80 %** (en la hoja personal y en el tubo).
- El % de tubo realizado **afecta el puntaje** de cada funcionario ("info linkeada a puntaje").
- La medición es **trimestral**: 100 % de la meta en ~90 días (1 jul – 30 sep 2026 = 91 días).
- Máximo 3 felicitaciones. Los reclamos restan.
- Estados del tubo: INGRESADO → PENDIENTE → EN PROCESO → REALIZADO.
- Un usuario del área social puede tener hasta 3 gestiones.

**Reglas inferidas (🔎 confirmar)**
- **Semáforo:** verde si avance ≥ objetivo del día; naranja si está entre el 60 % del objetivo y el objetivo; rojo si es < 60 % del objetivo. Es la única regla que calza con todas las filas de la lámina 15 (ej.: 56,1 % verde, 49,4 % naranja, 21,9 % rojo, promedio 44,70 % naranja).
- **Objetivo individual distinto:** el funcionario con 39,56 % (= 36/91) frente a 50,55 % (= 46/91) sugiere que el objetivo se **ajusta por días hábiles** o ausencias de cada persona.
- **Fecha de compromiso vencida** → se pinta en rojo.
- **Estado REALIZADO** → fila tachada.

---

# 4. Mapa de datos: entidades y relaciones

```
Delegación ──< Cargo (puesto) ──< Funcionario
     │              │
     │              └──< Meta del funcionario (ítem, ponderador, meta trimestre)
     │
     ├──< Período de medición (inicio, término, días)
     │
     ├──< Actividad (registro diario) ──> Ítem ──> Meta del funcionario
     │         │
     │         ├──> Foto verificadora (archivo, código)
     │         └──> (opcional) Compromiso del Tubo
     │
     ├──< Atención social ──< Gestión (1ª, 2ª, 3ª)
     │
     ├──< Compromiso del Tubo (agenda colectiva)
     │
     └──< Reclamo / Felicitación (afectan puntaje)
```

Entidades mínimas:

| Entidad | Campos clave |
|---|---|
| Delegación | id, nombre (Rural, Av. Mar, Centro, Pampa, Compañías…) |
| Período | id, fecha inicio, fecha término, días totales |
| Cargo | id, nombre, prefijo de código (3 letras) |
| Funcionario | id, nombre, cargo, delegación, activo, días hábiles del período |
| Ítem (catálogo) | id, nombre, cargo, tipo (conteo / porcentaje), color |
| Meta | funcionario, período, ítem, ponderador, meta trimestre |
| Actividad | id, funcionario, fecha, actividad, acción, contacto, teléfono, ítem, ingreso a tubo, código, imagen verificada, verificador válido, resultado |
| Foto verificadora | actividad, código, archivo, fecha subida |
| Atención social | id, funcionario, fecha ingreso, tipo, sub-atención, usuario (nombre, RUT, teléfono), requiere visita, ingreso a tubo, observación, código |
| Gestión social | atención, n.º (1-3), tipo de gestión, fechas (programada, visita, informe, beneficio) |
| Compromiso (tubo) | id, fecha solicitud, descripción, interno/externo, solicitante, territorio, responsable, fecha compromiso, mes, área/persona apoyo, avance/observaciones, estatus, historial de cambios |
| Reclamo | id, funcionario, fecha, descripción (resta puntaje) |
| Felicitación | id, funcionario, fecha (suma, máx. 3) |

---

# 5. Qué debe tener tu proyecto

## 5.1 Módulos funcionales

1. **Administración**
   - Delegaciones, períodos (trimestre), cargos y funcionarios.
   - Catálogo de ítems por cargo, con color y tipo (conteo o porcentaje).
   - Metas por funcionario: ponderador y meta trimestral **editables por persona** (la presentación lo exige: "cambiar ponderadores, etc.").
   - Catálogos editables de las listas: tipo/sub-atención social, tipos de gestión, territorios, áreas de apoyo.

2. **Registro de actividades (hoja personal)**
   - Alta rápida de actividad: fecha, descripción, acción, contacto, teléfono, ítem, ingreso a tubo.
   - **Generación automática del código** al guardar.
   - Subida de la foto verificadora y vínculo con el código (o carga directa en la actividad).
   - Cálculo automático de verificador válido y resultado.
   - Filtros y búsqueda por fecha, ítem y contacto.

3. **Módulo social**
   - Formulario de atención con hasta 3 gestiones secuenciales y sus fechas.
   - Reglas de "No Aplica" cuando no hay visita.
   - Conteo de gestiones hacia los ítems del gestor (atención presencial, visita en terreno, entrega de informe, entrega de beneficio).

4. **Tubo de trabajo (agenda colectiva)**
   - Compromisos con responsable, fecha de compromiso y estatus (4 estados).
   - Vista para el delegado de lo que tiene cada funcionario (**transversalidad**: ver la agenda de quien no está).
   - Alertas visuales de vencidos; marcar realizados.
   - Actividad personal con "ingreso a tubo = SI" → debe **crear** el compromiso automáticamente.
   - Resumen por colaborador (INGRESADO / PENDIENTE / EN PROCESO / REALIZADO / % realizado).

5. **Motor de cálculo de cumplimiento**
   - Avance por ítem, % de cumplimiento, ponderado, total, bonos (felicitaciones) y penalizaciones (reclamos).
   - Ítem "Soluciones al ingreso al tubo" y "Pendientes en tubo menor a 10 %" alimentados desde el tubo.
   - Umbral mínimo de 80 %.

6. **Semáforo diario**
   - Objetivo del día = días transcurridos ÷ días totales (con opción de ajustar por persona).
   - Umbral del 60 % y colores verde / naranja / rojo.
   - Promedio de la delegación y cuadro de fechas.

7. **Resumen y reportes**
   - Último ingreso, días sin registrar, n.º de ingresos, ingresos diarios, por funcionario y por delegación.
   - Vista consolidada multi-delegación (hoy se logra con enlaces entre libros).
   - Exportación a PDF/Excel para informes.

8. **Reclamos y felicitaciones** (pestaña RECLAMOS y bono): registro que afecta el puntaje.

9. **Calendario**: la presentación solo lo muestra en una captura; no hay detalle de su uso.

## 5.2 Roles y permisos

| Rol | Necesita |
|---|---|
| Funcionario | Escribir solo en su hoja y en el tubo; ver su semáforo |
| Delegado | Ver todo su equipo, agendas, semáforo y resumen |
| Coordinador del sistema | Comunicarse con delegaciones, ver todas las delegaciones, editar parámetros |
| Administrador | Catálogos, ponderadores, períodos |

La pestaña RESUMEN está **protegida** (🔒): hay datos que solo ven algunos roles.

## 5.3 Requisitos no funcionales (de las láminas 2 y 20)

- Trabajo **simultáneo** y actualización inmediata (en línea).
- **Auditoría / historial**: la medición se usa para evaluar personas, así que conviene registrar quién cambió qué y cuándo (en particular metas, ponderadores y estados).
- **Verificación** por foto o llamado.
- **Evolución rápida**: agregar campos, cambiar ponderadores sin programar (lámina 20, punto 3). Apunta a que la configuración sea **datos y no código**.
- Informes actualizados a demanda.
- **Protección de datos personales**: se guardan nombre, RUT y teléfono de vecinos. Hay que decidir acceso, retención y almacenamiento de las fotos.
- Uso de funcionarios no técnicos, con listas desplegables y validaciones (lo que hoy resuelve Sheets).

---

# 6. Inconsistencias y puntos ambiguos

| # | Observación | Dónde |
|---|---|---|
| 1 | **"% de cumplimiento" se define como "la diferencia entre la meta y el avance"**, pero en las cifras es **avance ÷ meta**. | Lám. 12 vs. 6/11 |
| 2 | La **META total** (95 y 83) **no incluye** la meta de Emergencia (103−8 = 95; 92−9 = 83), pero el **avance total** (28 y 25) sí incluye su avance. | Lám. 6 y 11 |
| 3 | El encabezado dice "% de cumplimiento **MAX 150 %**", pero se ven 154 % y 206 % sin tope en el ponderado (7,7 % y 8,3 %). | Lám. 19 |
| 4 | "Pendientes en tubo menor a 10 %": avance 11 % > meta 10 %, y aun así el cumplimiento es 50 %. Es una **meta invertida** (menos es mejor) con fórmula especial. | Lám. 19 |
| 5 | "Objetivo al día de hoy" es 50,55 % (46/91) pero el cuadro de resumen dice 61,54 % (56/91). Podría ser días hábiles vs. calendario. | Lám. 15 y 17 |
| 6 | Registros con IMAGEN VERIF = **NO** aparecen igual con verificador válido = 1 y resultado = 1. Entonces, ¿la foto es obligatoria o solo un control aleatorio? | Lám. 7 |
| 7 | El semáforo de la lámina 18 muestra celdas **rojas** con "0 días desde el último ingreso", cuando 0 sería lo mejor. Probablemente es un formato condicional invertido o de otro uso. | Lám. 18 |
| 8 | En el resumen del tubo, la celda "OK" sale verde con 44,44 % realizado, pese a que se exige 80 %. Debe significar otra cosa (por ejemplo, que los totales cuadran). | Lám. 14 |
| 9 | El **Reclamos** vale −20 % en una hoja y −30 % en otra; **Felicitaciones** es 10 % con tope 3. Es configurable por persona. | Lám. 6 y 11 |
| 10 | "Gestión de talleres y actividades" tiene avance **2,58** (decimal) en un ítem de conteo. Sugiere que el avance a veces se calcula con fórmula o prorrateo. | Lám. 19 |
| 11 | El valor "COSERCO" en la lámina 19 es probablemente "DISERCO". | Lám. 19 |
| 12 | Las láminas 15 y 18 muestran áreas y personas distintas: son delegaciones o cortes distintos. | Lám. 15 vs. 18 |
| 13 | El código de actividad tiene un dígito extra en los `COM…` frente a los `ORC…`/`SOC…`/`COS…`. | Lám. 6-10 |
| 14 | Mezcla de formatos de fecha: `d/m/aa`, `dd/mm/aaaa` y texto libre ("13/7/ al 23"). Un sistema real debe normalizar. | Lám. 7 y 13 |

---

# 7. Preguntas para aclarar con el cliente

1. ¿Cómo se calcula exactamente el "objetivo al día de hoy" (días corridos, hábiles, ajustados por permisos/licencias)?
2. ¿Cuáles son los umbrales exactos del semáforo (verde / naranja / rojo)?
3. ¿Qué pasa con el tope de 150 %? ¿Se aplica o no?
4. ¿La foto verificadora es obligatoria para que el punto sume? ¿Qué significa "verificador válido = 0"? ¿Quién lo valida?
5. ¿Cómo se calculan los ítems especiales: "Soluciones al ingreso al tubo", "Pendientes en tubo menor a 10 %", "Emergencia"?
6. ¿Cuál es la fórmula del puntaje final y qué consecuencias tiene bajar de 80 %?
7. ¿Qué es "Emergencia" (qué actividad lo suma) y de dónde sale su meta de 276 / 8 / 9?
8. ¿Qué hace la pestaña **Calendario**, **RECLAMOS** y **RESUMEN**?
9. ¿Los catálogos (tipos de atención, sub-atención, territorios, áreas de apoyo) son iguales en todas las delegaciones?
10. ¿Cómo se relaciona "ANTENA" (pestaña vista en la lámina 8) con el resto? No se explica.
11. ¿Se cierra el trimestre y se reinicia? ¿Se necesita histórico entre trimestres y comparación entre delegaciones?
12. ¿Cómo se asignan los prefijos de código y qué significa el dígito adicional de los `COM…`?
13. ¿Qué datos personales de vecinos se pueden almacenar (RUT, teléfono) y por cuánto tiempo?
14. ¿Habrá integración con otros sistemas municipales o solo reemplazo de las planillas?
