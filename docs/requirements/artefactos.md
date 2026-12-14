# Artefactos de requisitos

Siguen la relación definida en `relacion_entre_los_artefactos.pdf`: requerimientos → casos de uso → casos detallados → cuadros → mockups. El ejemplo de "Gestionar Empleados" es ilustrativo; aquí se adapta al SGR.

**Numeración:** este documento usa una numeración interna. La guía de referencia usa `CU-04` para “Gestionar compromisos”; aquí ese caso es `CU-09`. En la defensa, citar los casos por nombre, no solo por número, para evitar contradicciones.

## 1. Diagrama de requerimientos

```mermaid
graph TD
    SGR[SGR] --> EP01[EP-01 Registro y gestión]
    SGR --> EP02[EP-02 Medición y desempeño]
    SGR --> EP03[EP-03 Evidencias y verificación]
    SGR --> EP04[EP-04 Agenda y compromisos]
    SGR --> EP05[EP-05 Monitoreo]
    SGR --> EP06[EP-06 Reportabilidad]
    SGR --> EP07[EP-07 Plataforma colaborativa]
    SGR --> EP08[EP-08 Administración y seguridad]
    SGR --> RNF[RNF-001 a RNF-018]

    EP01 --> RF009[RF-009..010 Registrar y validar]
    EP01 --> RF016[RF-016..021 Agenda]
    EP01 --> RF004[RF-004 Catálogos]
    EP02 --> RF005[RF-005..007 Período, metas, umbrales]
    EP02 --> RF022[RF-022..024 Avance y ponderado]
    EP02 --> RF028[RF-028..031 Tableros]
    EP03 --> RF011[RF-011 Código único]
    EP03 --> RF012[RF-012..014 Evidencia y validación]
    EP04 --> RF018[RF-018..019 Estados y plazos]
    EP05 --> RF026[RF-026..027 Meta al día y semáforo]
    EP05 --> RF030[RF-030 Actividad reciente]
    EP06 --> RF032[RF-032..033 Filtros e informes]
    EP07 --> RF034[RF-034 Concurrencia]
    EP07 --> RF035[RF-035 Comentarios]
    EP08 --> RF001[RF-001..004 Usuarios y estructura]
    EP08 --> RF036[RF-036..038 Trazabilidad y versionado]
```

## 2. Caso de uso general

```mermaid
flowchart LR
    Admin([Administrador]) --> UC02[Gestionar usuarios y roles]
    Admin --> UC03[Configurar estructura]
    Admin --> UC12[Auditar y cerrar período]
    Coord([Coordinador]) --> UC04[Configurar período]
    Coord --> UC05[Configurar metas]
    Coord --> UC11[Consultar tableros]
    Coord --> UC12
    Deleg([Delegado]) --> UC09[Gestionar compromisos]
    Deleg --> UC11
    Func([Funcionario]) --> UC06[Registrar actividad]
    Func --> UC07[Adjuntar evidencia]
    Func --> UC10[Consultar tablero personal]
    Verif([Verificador]) --> UC08[Validar evidencia]
    Cons([Consulta]) --> UC10
    Cons --> UC11
    Cons --> UC13[Generar informe]
```

## 3. Casos de uso detallados

### CU-01 · Autenticarse

| Campo | Descripción |
|---|---|
| Actor | Todos |
| Propósito | Iniciar sesión con identidad individual. |
| Precondición | Cuenta activa. |
| Postcondición | Sesión o token emitido. |
| Flujo principal | Ingresar correo y contraseña, validar, crear sesión. |
| Incluye | Validar credenciales. |
| Extiende | Segundo factor (MFA), recuperación de contraseña, acceso denegado. |

### CU-02 · Gestionar usuarios y roles

| Campo | Descripción |
|---|---|
| Actor | Administrador |
| Propósito | Crear, modificar y desactivar usuarios y roles. |
| Precondición | Sesión con rol admin. |
| Postcondición | Usuario y rol persistidos; permisos aplicados. |
| Flujo principal | Alta de usuario, asignación de rol, cargo y delegación; invitación por correo. |
| Incluye | Validar unicidad y ámbito. |
| Extiende | Datos incompletos, correo duplicado, acceso denegado. |

### CU-03 · Configurar estructura

| Campo | Descripción |
|---|---|
| Actor | Administrador |
| Propósito | Administrar delegaciones, cargos, funciones y catálogos. |
| Precondición | Sesión admin. |
| Postcondición | Catálogos actualizados sin alterar históricos. |
| Flujo principal | Crear o editar delegación, cargo, tipo y subatención; desactivar en vez de borrar. |
| Incluye | Validar nombre único y relaciones. |
| Extiende | Registro en uso, acceso denegado. |

### CU-04 · Configurar período

| Campo | Descripción |
|---|---|
| Actor | Coordinador o Administrador |
| Propósito | Crear un período con fechas, días y parámetros. |
| Precondición | Sesión con permiso de período. |
| Postcondición | Período abierto y disponible para metas. |
| Flujo principal | Ingresar inicio y término; el sistema calcula días; guardar. |
| Incluye | Calcular días computables. |
| Extiende | Término anterior al inicio, período cerrado. |

### CU-05 · Configurar metas y ponderadores

| Campo | Descripción |
|---|---|
| Actor | Coordinador o Administrador |
| Propósito | Asignar metas, pesos y umbrales por cargo o funcionario. |
| Precondición | Período abierto; cargos e ítems definidos. |
| Postcondición | Meta versionada y vigente desde el período. |
| Flujo principal | Elegir período, área, indicador; ingresar meta y ponderador; guardar. |
| Incluye | Validar meta > 0 y suma de ponderadores. |
| Extiende | Suma distinta de 100 %, meta ≤ 0, excepción configurada. |

### CU-06 · Registrar actividad

| Campo | Descripción |
|---|---|
| Actor | Funcionario |
| Propósito | Registrar una actividad con su clasificación y contacto. |
| Precondición | Sesión funcionario; período abierto. |
| Postcondición | Registro guardado con código único. |
| Flujo principal | Completar fecha, actividad, acción, contacto e ítem; guardar. |
| Incluye | Validar campos, generar código. |
| Extiende | Datos incompletos, período cerrado, límite diario. |

### CU-07 · Adjuntar evidencia

| Campo | Descripción |
|---|---|
| Actor | Funcionario |
| Propósito | Respaldar una actividad o el cierre de un compromiso. |
| Precondición | Registro o compromiso existente. |
| Postcondición | Evidencia vinculada y en revisión. |
| Flujo principal | Seleccionar archivo o vínculo; validar formato y tamaño; guardar. |
| Incluye | Validar extensión y tamaño. |
| Extiende | Archivo inválido, excede tamaño. |

### CU-08 · Validar evidencia

| Campo | Descripción |
|---|---|
| Actor | Verificador |
| Propósito | Aprobar, rechazar o pedir corrección. |
| Precondición | Evidencia pendiente; distinto de quien registró. |
| Postcondición | Decisión registrada; avance recalculado. |
| Flujo principal | Revisar evidencia, elegir decisión, escribir observación, guardar. |
| Incluye | Registrar decisión y auditoría. |
| Extiende | Rechazo, corrección, conflicto de versión, acceso denegado. |

### CU-09 · Gestionar compromisos

| Campo | Descripción |
|---|---|
| Actor | Funcionario o Delegado |
| Propósito | Crear, asignar y mover compromisos en la agenda. |
| Precondición | Sesión con permiso sobre la delegación. |
| Postcondición | Compromiso con estado e historial. |
| Flujo principal | Crear compromiso, asignar responsable y fecha, mover estado, cerrar. |
| Incluye | Validar responsable y fecha; registrar historial. |
| Extiende | Transición inválida, compromiso vencido, evidencia faltante. |

### CU-10 · Consultar tableros

| Campo | Descripción |
|---|---|
| Actor | Funcionario, Delegado o Consulta |
| Propósito | Ver avance, semáforo y detalle por ámbito. |
| Precondición | Sesión con ámbito autorizado. |
| Postcondición | Tablero presentado. |
| Flujo principal | Elegir período y ámbito; ver tarjetas y barras; abrir detalle. |
| Incluye | Calcular avance, esperado y semáforo. |
| Extiende | Sin resultados, sin delegación autorizada. |

### CU-11 · Generar informe

| Campo | Descripción |
|---|---|
| Actor | Coordinador o Delegado |
| Propósito | Exportar información filtrada. |
| Precondición | Sesión con permiso de lectura. |
| Postcondición | Archivo con filtros y fecha de generación. |
| Flujo principal | Aplicar filtros; exportar; descargar. |
| Incluye | Respetar ámbito y filtros. |
| Extiende | Sin resultados. |

### CU-12 · Auditar y cerrar período

| Campo | Descripción |
|---|---|
| Actor | Administrador o Coordinador |
| Propósito | Consultar historial y cerrar o reabrir un período. |
| Precondición | Sesión con permiso de auditoría o período. |
| Postcondición | Bitácora consultada; período cerrado o reabierto con motivo. |
| Flujo principal | Filtrar eventos; cerrar período; si se reabre, exigir motivo y registrar autor. |
| Incluye | Registrar auditoría. |
| Extiende | Período ya cerrado, acceso denegado. |

### CU-13 · Consultar metas por cargo

| Campo | Descripción |
|---|---|
| Actor | Funcionario (su área), Delegado (su delegación), Coordinador y Administrador. |
| Propósito | Leer la matriz por cargo y por funcionario, con ponderación, avance y semáforo. |
| Precondición | Período activo y permiso de lectura sobre registros SGR. |
| Postcondición | Solo lectura; se puede exportar a Excel. |
| Flujo principal | Elegir período; elegir cargo; elegir funcionario; revisar ponderación, semáforo, resumen y tubo; exportar. |
| Incluye | Calcular avance; aplicar semáforo; exportar. |
| Extiende | Sin período, sin áreas, suma de ponderadores distinta de 100 %, error de exportación. |

### CU-14 · Registrar gestión de un caso social

| Campo | Descripción |
|---|---|
| Actor | Gestor social, Delegado o Administrador. |
| Propósito | Agregar una atención al caso, con un máximo de tres gestiones. |
| Precondición | Caso abierto o en seguimiento; vecino autorizado; tipo de atención activo. |
| Postcondición | Atención vinculada al caso; el caso muestra la gestión y las restantes. |
| Flujo principal | Abrir el caso; pulsar “Registrar gestión”; completar tipo, subatención, motivo y detalle; guardar. |
| Incluye | Registrar atención; actualizar el contador de gestiones. |
| Extiende | El caso ya tiene tres gestiones; el vecino no coincide; falta permiso. |

## 4. Mapa de trazabilidad caso de uso → pantalla

| Caso de uso | Pantalla, componente o mensaje |
|---|---|
| CU-01 | `/login/`, `/segundo-factor/`, modal de recuperación |
| CU-02 | `/usuarios/`, `/usuarios/invitar/`, `/roles/` |
| CU-03 | `/delegaciones/`, `/cargos/`, `/tipos-atencion/`, `/sub-atenciones/` |
| CU-04 | `/sgr/periodos/`, formulario de período |
| CU-05 | `/sgr/metas/`, tarjeta "suma de ponderadores" |
| CU-06 | `/sgr/registros/nuevo/`, confirmación con código |
| CU-07 | `/sgr/evidencias/`, visor de archivo |
| CU-08 | `/sgr/validaciones/nueva/`, `/tubo/por-verificar/` |
| CU-09 | `/tubo/`, `/tubo/tareas/`, kanban |
| CU-10 | `/mi-ficha/`, `/sgr/personal/<pk>/`, `/tablero/` |
| CU-11 | Botón "Exportar" en listados e informes |
| CU-12 | `/periodo/`, `/admin/`, bitácora de auditoría |
| CU-13 | `/sgr/metas-por-cargo/`, botón “Exportar Excel” |
| CU-14 | `/casos/<pk>/`, `/atenciones/crear/?caso=<pk>` |

Escenarios alternos cubiertos: error de validación, datos incompletos, evidencia rechazada, compromiso vencido, sin resultados, período cerrado, acceso denegado y conflicto de edición concurrente.
