# Árbol de casos de uso por niveles — SGR Abstergo

- Fecha: 2026-12-13.
- Roles: `admin`, `coordinador`, `delegado`, `funcionario`, `verificador`.
- Fuera de alcance: `consulta`.
- Fuente: `docs/traceability/rtm.md`, `docs/requirements/artefactos.md` y `docs/source/extracted/guia_requerimientos.txt`.
- Regla: cada caso de uso declara actor, objetivo, requisitos, pantalla, precondición, postcondición y prioridad.

## 1. Los cuatro niveles

**Nivel 1 · Actor y objetivo**
- Responde “quién” y “para qué”.
- Ejemplo: Funcionario quiere demostrar que cumplió un compromiso.

**Nivel 2 · Caso de uso**
- Responde “qué hace” en una frase verificable.
- Ejemplo: cerrar un compromiso con evidencia.

**Nivel 3 · Pantalla y flujo**
- Responde “dónde” y “en qué orden”.
- Declara ruta, datos, acciones, permisos y postcondición.

**Nivel 4 · Estado y componente**
- Responde “qué ve” en cada momento.
- Declara vacío, cargando, error, sin permiso, éxito y siguiente acción.
- Sin este nivel, la IA produce pantallas que se caen en el primer error.

**Regla de diseño**
- Un caso de nivel 2 puede tener varias pantallas, pero una sola tarea principal.
- Un caso de nivel 3 no puede existir sin criterio de aceptación.
- Un caso de nivel 4 no puede existir sin un componente de la galería `/ui/`.

## 2. Árbol general

```mermaid
graph TD
    SGR[SGR] --> F[Funcionario]
    SGR --> D[Delegado]
    SGR --> C[Coordinador]
    SGR --> V[Verificador]
    SGR --> A[Administrador]

    F --> F1[Registrar actividad]
    F --> F2[Ver mi ficha]
    F --> F3[Gestionar mis compromisos]
    F --> F4[Cerrar compromiso con evidencia]
    F --> F5[Registrar atención]
    F --> F6[Consultar metas por cargo]

    D --> D1[Tablero de la delegación]
    D --> D2[Gestionar compromisos]
    D --> D3[Gestionar agenda]
    D --> D4[Atender el territorio]
    D --> D5[Revisar actividades y evidencias]
    D --> D6[Consultar metas por cargo]

    C --> C1[Configurar período]
    C --> C2[Configurar matriz y metas]
    C --> C3[Monitorear tablero global]
    C --> C4[Supervisar verificación]
    C --> C5[Generar informes]
    C --> C6[Supervisar actividad]
    C --> C7[Consultar metas por cargo]

    V --> V1[Ver cola de verificación]
    V --> V2[Revisar evidencia y contexto]
    V --> V3[Aprobar]
    V --> V4[Rechazar o corregir]
    V --> V5[Consultar historial]

    A --> A1[Gestionar usuarios y roles]
    A --> A2[Gestionar estructura]
    A --> A3[Gestionar catálogos]
    A --> A4[Configurar período y matriz]
    A --> A5[Auditar y cerrar período]
    A --> A6[Ver calidad del sistema]
    A --> A7[Gestionar cumplimiento]
    A --> A8[Consultar metas por cargo]
```

## 3. Funcionario

```mermaid
graph TD
    F[Funcionario · Mi jornada] --> F1[UC-F-01 Registrar actividad diaria]
    F --> F2[UC-F-02 Ver mi ficha y avance]
    F --> F3[UC-F-03 Ver mis compromisos]
    F --> F4[UC-F-04 Cerrar compromiso con evidencia]
    F --> F5[UC-F-05 Registrar atención y vecino]

    F1 --> F1a[Formulario de actividad]
    F1 --> F1b[Código visible]
    F1 --> F1c[Validación de límite diario]
    F4 --> F4a[Adjuntar archivo o vínculo]
    F4 --> F4b[Enviar a verificación]
    F4 --> F4c[Estado por verificar]
```

**UC-F-01 · Registrar actividad diaria**
- Objetivo: dejar constancia de una actividad y que aporte al avance cuando sea validada.
- Requisitos: RF-009, RF-010, RF-011, RF-014, RF-022; HU-01, HU-10.
- Pantalla: `/sgr/registros/nuevo/`.
- Precondición: período abierto, usuario con permiso de escritura.
- Postcondición: registro guardado con código visible; queda pendiente de validación si corresponde.
- Siguiente acción: ver el código o cerrar el compromiso asociado.
- Prioridad: P0.

**UC-F-02 · Ver mi ficha y avance**
- Objetivo: entender metas, avance, cumplimiento y semáforo personal.
- Requisitos: RF-008, RF-022, RF-023, RF-028; HU-06, HU-16, HU-17.
- Pantalla: `/mi-ficha/`.
- Precondición: período activo y metas asignadas.
- Postcondición: solo lectura; no modifica datos.
- Siguiente acción: volver a registrar actividad o abrir un compromiso.
- Prioridad: P0.

**UC-F-03 · Ver mis compromisos**
- Objetivo: saber qué tiene pendiente y qué está por vencer.
- Requisitos: RF-016, RF-017, RF-018, RF-019, RF-021; HU-02, HU-12, HU-13, HU-14.
- Pantalla: `/tubo/` y `/tubo/tareas/`.
- Precondición: usuario con permiso de lectura de compromisos.
- Postcondición: solo lectura; el detalle abre la ficha del compromiso.
- Siguiente acción: mover estado o cerrar con evidencia.
- Prioridad: P0.
- Nota: el label “Mis compromisos” debe filtrar por responsable o llamarse “Compromisos de la delegación”.

**UC-F-04 · Cerrar compromiso con evidencia**
- Objetivo: demostrar el cumplimiento y dejarlo listo para verificación.
- Requisitos: RF-012, RF-013, RF-014, RF-020; HU-09, HU-11.
- Pantalla: `/tubo/tareas/<pk>/cerrar/`.
- Precondición: compromiso abierto, asignado o con permiso, con evidencia disponible.
- Postcondición: estado `por_verificar`, evidencia vinculada, historial actualizado.
- Siguiente acción: esperar la decisión del verificador; ver el estado en el tablero.
- Prioridad: P0.
- Caso negativo: sin archivo ni vínculo, el servidor rechaza y explica qué falta.

**UC-F-05 · Registrar atención y vecino**
- Objetivo: dejar registro de la atención entregada y su historial.
- Requisitos: RF-004, RF-015; HU-03.
- Pantalla: `/atenciones/crear/` y `/vecinos/`.
- Precondición: catálogos activos y vecino identificable.
- Postcondición: atención con identificador y vínculo al vecino.
- Siguiente acción: enviar al tubo si genera un compromiso.
- Prioridad: P1.

## 4. Delegado

```mermaid
graph TD
    D[Delegado · Mi delegación] --> D1[UC-D-01 Ver tablero]
    D --> D2[UC-D-02 Gestionar compromisos]
    D --> D3[UC-D-03 Gestionar agenda]
    D --> D4[UC-D-04 Atender el territorio]
    D --> D5[UC-D-05 Revisar actividades y evidencias]

    D1 --> D1a[Compromisos vencidos]
    D1 --> D1b[Evidencias pendientes]
    D1 --> D1c[Equipo en rojo o ámbar]
    D2 --> D2a[Crear]
    D2 --> D2b[Mover estado]
    D2 --> D2c[Reasignar]
    D2 --> D2d[Cerrar con evidencia]
```

**UC-D-01 · Ver tablero de la delegación**
- Objetivo: detectar riesgos y decidir a quién apoyar.
- Requisitos: RF-029, RF-031; HU-08, HU-18, HU-21.
- Pantalla: `/tablero/`.
- Precondición: delegación activa y permisos de lectura.
- Postcondición: solo lectura; enlaces al detalle.
- Siguiente acción: abrir el compromiso o la ficha del funcionario.
- Prioridad: P0.

**UC-D-02 · Gestionar compromisos**
- Objetivo: crear, mover, reasignar y cerrar compromisos de la delegación.
- Requisitos: RF-016, RF-017, RF-018, RF-019, RF-021; HU-02, HU-13, HU-14, HU-15.
- Pantallas: `/tubo/`, `/tubo/tareas/`, `/tubo/tareas/nueva/`, `/tubo/tareas/<pk>/cerrar/`.
- Precondición: permiso de escritura sobre `tasks`.
- Postcondición: estado e historial actualizados.
- Siguiente acción: ver el tablero o la cola de verificación.
- Prioridad: P0.

**UC-D-03 · Gestionar agenda**
- Objetivo: ordenar los compromisos por fecha y ver los próximos.
- Requisitos: RF-016, RF-019; HU-12.
- Pantalla: `/tubo/agenda/`.
- Precondición: permiso de lectura de compromisos.
- Postcondición: solo lectura y exportación.
- Siguiente acción: abrir el compromiso del día.
- Prioridad: P1.

**UC-D-04 · Atender el territorio**
- Objetivo: registrar atenciones, vecinos, organizaciones y casos sociales.
- Requisitos: RF-004, RF-015; HU-03.
- Pantallas: `/atenciones/crear/`, `/vecinos/`, `/organizaciones/`, `/casos/`.
- Precondición: permisos de escritura por módulo.
- Postcondición: registros vinculados a la delegación.
- Siguiente acción: enviar al tubo si corresponde.
- Prioridad: P1.

**UC-D-05 · Revisar actividades y evidencias**
- Objetivo: ver el trabajo del equipo y detectar evidencia faltante.
- Requisitos: RF-012, RF-021; HU-09, HU-14.
- Pantallas: `/sgr/registros/`, `/sgr/evidencias/`.
- Precondición: permiso de lectura.
- Postcondición: solo lectura; no aprueba.
- Siguiente acción: pedir corrección por el canal definido o reasignar.
- Prioridad: P1.

## 5. Coordinador

```mermaid
graph TD
    C[Coordinador · Supervisión] --> C1[UC-C-01 Configurar período]
    C --> C2[UC-C-02 Configurar matriz y metas]
    C --> C3[UC-C-03 Monitorear tablero global]
    C --> C4[UC-C-04 Validar evidencias]
    C --> C5[UC-C-05 Generar informes]
    C --> C6[UC-C-06 Supervisar actividad]

    C1 --> C1a[Fechas y días]
    C1 --> C1b[Umbrales y topes]
    C1 --> C1c[Cerrar o reabrir]
    C2 --> C2a[Áreas]
    C2 --> C2b[Indicadores]
    C2 --> C2c[Metas y ponderadores]
    C2 --> C2d[Metas por funcionario]
```

**UC-C-01 · Configurar período**
- Objetivo: abrir un período con fechas, días, umbrales y topes.
- Requisitos: RF-005, RF-007, RF-038; HU-28, HU-25.
- Pantalla: `/periodo/` y `/sgr/periodos/`.
- Precondición: permiso de escritura sobre `sgr`.
- Postcondición: período disponible para metas y registros.
- Siguiente acción: configurar áreas, indicadores y metas.
- Prioridad: P0.

**UC-C-02 · Configurar matriz y metas**
- Objetivo: definir áreas, indicadores, metas y ponderadores por cargo o funcionario.
- Requisitos: RF-003, RF-006, RF-007, RF-024, RF-025; HU-04, HU-05, HU-07.
- Pantallas: `/sgr/areas/`, `/sgr/indicadores/`, `/sgr/metas/`.
- Precondición: período abierto y cargos definidos.
- Postcondición: metas versionadas y vigentes.
- Siguiente acción: revisar la suma de ponderadores y publicar.
- Prioridad: P0.
- Caso negativo: suma distinta de 100 %; el servidor debe bloquear, no solo advertir.

**UC-C-03 · Monitorear tablero global**
- Objetivo: comparar delegaciones, cargos y funcionarios.
- Requisitos: RF-029, RF-031; HU-08, HU-18.
- Pantalla: `/sgr/global/`.
- Precondición: permiso de lectura SGR.
- Postcondición: solo lectura.
- Siguiente acción: abrir la delegación o el funcionario.
- Prioridad: P0.

**UC-C-04 · Supervisar la verificación**
- Objetivo: ver la cola y el estado de las evidencias, sin decidir.
- Requisitos: RF-021, RF-037; HU-14, HU-19.
- Pantalla: `/tubo/por-verificar/`.
- Precondición: permiso de lectura sobre `validation`.
- Postcondición: solo lectura; no cambia el estado del compromiso.
- Siguiente acción: abrir el detalle o avisar al verificador.
- Prioridad: P1.
- Nota: la decisión es del rol verificador (o admin). El coordinador no valida.

**UC-C-05 · Generar informes**
- Objetivo: exportar información filtrada y consolidada.
- Requisitos: RF-032, RF-033; HU-20.
- Pantallas: botón Exportar en listados y tableros.
- Precondición: permiso de lectura.
- Postcondición: archivo con filtros y fecha.
- Siguiente acción: compartir o archivar.
- Prioridad: P1.

**UC-C-06 · Supervisar actividad**
- Objetivo: detectar funcionarios sin registro o con avance bajo.
- Requisitos: RF-030, RF-037; HU-19, HU-21.
- Pantalla: `/sgr/global/` y `/sgr/alertas/`.
- Precondición: permiso de lectura.
- Postcondición: solo lectura.
- Siguiente acción: abrir la ficha o generar una alerta.
- Prioridad: P1.

## 6. Verificador

```mermaid
graph TD
    V[Verificador · Verificación] --> V1[UC-V-01 Ver cola]
    V --> V2[UC-V-02 Revisar evidencia y contexto]
    V --> V3[UC-V-03 Aprobar]
    V --> V4[UC-V-04 Rechazar o corregir]
    V --> V5[UC-V-05 Consultar historial]

    V1 --> V1a[Compromisos por verificar]
    V2 --> V2a[Ver archivo o vínculo]
    V2 --> V2b[Ver actividad y responsable]
    V3 --> V3a[Estado realizado]
    V4 --> V4a[Estado en proceso]
    V4 --> V4b[Observación obligatoria]
```

**UC-V-01 · Ver cola de verificación**
- Objetivo: saber qué evidencias esperan decisión.
- Requisitos: RF-013, RF-021; HU-11.
- Pantalla: `/tubo/por-verificar/`.
- Precondición: permiso de lectura sobre `validation` y delegación autorizada.
- Postcondición: solo lectura.
- Siguiente acción: abrir la verificación.
- Prioridad: P0.

**UC-V-02 · Revisar evidencia y contexto**
- Objetivo: decidir con información suficiente, no solo con el archivo.
- Requisitos: RF-012, RF-013; HU-09, HU-11.
- Pantalla: `/tubo/tareas/<pk>/verificar/` y `/sgr/evidencias/<pk>/`.
- Precondición: evidencia existente y permiso de lectura.
- Postcondición: solo lectura.
- Siguiente acción: aprobar, rechazar o pedir corrección.
- Prioridad: P0.
- Nota: hoy el verificador no lee `sgr_records`; debe ver al menos un resumen de la actividad.

**UC-V-03 · Aprobar**
- Objetivo: dar el compromiso por realizado y que sume al avance.
- Requisitos: RF-013, RF-014; HU-11.
- Pantalla: `/tubo/tareas/<pk>/verificar/`.
- Precondición: permiso de escritura sobre `validation`; no ser quien registró.
- Postcondición: estado `realizada`, validación aprobada, historial.
- Siguiente acción: volver a la cola.
- Prioridad: P0.

**UC-V-04 · Rechazar o corregir**
- Objetivo: devolver el compromiso con una razón clara.
- Requisitos: RF-013, RF-014, RF-036; HU-11, HU-30.
- Pantalla: `/tubo/tareas/<pk>/verificar/`.
- Precondición: permiso de escritura sobre `validation`.
- Postcondición: estado `en_proceso`, observación obligatoria, historial.
- Siguiente acción: el responsable corrige y reenvía.
- Prioridad: P0.

**UC-V-05 · Consultar historial**
- Objetivo: auditar decisiones y estados.
- Requisitos: RF-036; HU-30.
- Pantalla: `/tubo/tareas/<pk>/historial/`.
- Precondición: permiso de lectura.
- Postcondición: solo lectura.
- Siguiente acción: volver a la cola.
- Prioridad: P1.

## 7. Administrador

```mermaid
graph TD
    A[Administrador · Administración] --> A1[UC-A-01 Usuarios y roles]
    A --> A2[UC-A-02 Estructura]
    A --> A3[UC-A-03 Catálogos]
    A --> A4[UC-A-04 Período y matriz]
    A --> A5[UC-A-05 Auditoría y cierre]
    A --> A6[UC-A-06 Calidad]
    A --> A7[UC-A-07 Cumplimiento]

    A1 --> A1a[Crear usuario]
    A1 --> A1b[Asignar rol, cargo y delegación]
    A1 --> A1c[Invitar y activar]
    A2 --> A2a[Delegaciones]
    A2 --> A2b[Cargos]
    A2 --> A2c[Territorios]
    A3 --> A3a[Tipos y subatenciones]
    A3 --> A3b[Metas por delegación]
```

**UC-A-01 · Gestionar usuarios y roles**
- Objetivo: dar acceso correcto y mínimo a cada persona.
- Requisitos: RF-001, RF-002, RNF-004, RNF-005; HU-26.
- Pantallas: `/usuarios/`, `/roles/`, `/usuarios/nuevo/`, `/usuarios/<pk>/invitar/`.
- Precondición: sesión admin.
- Postcondición: usuario con rol, cargo y delegación; invitación enviada.
- Siguiente acción: verificar acceso con el usuario.
- Prioridad: P0.

**UC-A-02 · Gestionar estructura**
- Objetivo: mantener delegaciones, cargos y territorios.
- Requisitos: RF-001, RF-003; HU-26.
- Pantallas: `/delegaciones/`, `/cargos/`, `/territorios/`.
- Precondición: sesión admin.
- Postcondición: estructura activa; desactivar en vez de borrar.
- Siguiente acción: asignar usuarios y metas.
- Prioridad: P0.

**UC-A-03 · Gestionar catálogos**
- Objetivo: mantener tipos, subatenciones y metas por delegación.
- Requisitos: RF-004; HU-27.
- Pantallas: `/tipos-atencion/`, `/sub-atenciones/`, `/metas/`.
- Precondición: sesión admin.
- Postcondición: catálogos activos sin alterar históricos.
- Siguiente acción: usar en atenciones y registros.
- Prioridad: P1.

**UC-A-04 · Configurar período y matriz**
- Objetivo: dejar el período listo para operar.
- Requisitos: RF-005, RF-006, RF-007; HU-28, HU-25.
- Pantallas: `/periodo/`, `/sgr/periodos/`, `/sgr/areas/`, `/sgr/indicadores/`, `/sgr/metas/`.
- Precondición: sesión admin.
- Postcondición: período y matriz versionados.
- Siguiente acción: comunicar el inicio del período.
- Prioridad: P0.

**UC-A-05 · Auditar y cerrar período**
- Objetivo: congelar resultados y dejar rastro.
- Requisitos: RF-036, RF-038, RNF-008; HU-30, HU-25.
- Pantallas: `/periodo/`, `/admin/`, bitácora.
- Precondición: período activo.
- Postcondición: período cerrado; reapertura con motivo y autor.
- Siguiente acción: generar informe de cierre.
- Prioridad: P1.

**UC-A-06 · Ver calidad del sistema**
- Objetivo: comprobar que la verificación está en verde.
- Requisitos: DEV-009, RNF-016; no es requisito formal.
- Pantalla: `/calidad/`.
- Precondición: admin o coordinador.
- Postcondición: solo lectura.
- Siguiente acción: revisar hallazgos.
- Prioridad: P2.

**UC-A-07 · Gestionar cumplimiento**
- Objetivo: atender ARCOP, consentimiento, retención e incidentes.
- Requisitos: RNF-009; no tiene HU formal.
- Pantalla: `/admin/` (tablas de cumplimiento).
- Precondición: admin.
- Postcondición: registro auditado.
- Siguiente acción: responder al titular.
- Prioridad: P2.

## 8. Flujo transversal de la demo

```mermaid
sequenceDiagram
    participant F as Camila Rojas · Funcionaria
    participant S as SGR
    participant V as Rodrigo Salas · Verificador/Coordinador
    participant T as Tablero

    F->>S: Registra actividad o abre compromiso
    F->>S: Adjunta evidencia (foto/PDF)
    F->>S: Cierra compromiso
    S->>S: Estado por_verificar
    V->>S: Abre cola de verificación
    V->>S: Revisa evidencia y contexto
    V->>S: Aprueba
    S->>S: Estado realizada + validación
    S->>T: Recalcula avance y semáforo
    T-->>V: Muestra cumplimiento actualizado
    T-->>F: Muestra mi ficha actualizada
```

**Caso de demo recomendado**
- Funcionaria: Camila Rojas.
- Compromiso: “Realizar 80 atenciones telefónicas durante el trimestre”.
- Evidencia: PDF de registro de llamadas o foto de la planilla.
- Verificador/coordinador: Rodrigo Salas.
- Decisión: aprobar una evidencia y rechazar otra por falta de fecha.
- Resultado: el compromiso aprobado pasa a `realizada`; el tablero sube el avance.

## 8.bis · Metas por cargo (transversal)

- Actores: funcionario (su área), delegado (su delegación), coordinador y admin (global o delegación seleccionada).
- Objetivo: ver la ponderación, el avance y el semáforo por cargo y por funcionario, sin recalcular en el cliente.
- Pantalla: `P-17` en `02-contrato-pantallas.md`; ruta `/sgr/metas-por-cargo/`.
- Requisitos: RF-021, RF-029, RF-031, RF-033; HU-05, HU-07, HU-17, HU-20.
- Precondición: período activo y `sgr_records` de lectura.
- Postcondición: solo lectura; exporta Excel.
- Estados: sin período, sin áreas, suma de ponderadores distinta de 100 %, sin metas, error de exportación.
- Criterio: el delegado ve su delegación; el funcionario solo su área; el admin y el coordinador ven todo.

## 9. Trazabilidad con los casos de uso existentes

- CU-01 Autenticarse → UC-X-01.
- CU-02 Gestionar usuarios y roles → UC-A-01.
- CU-03 Configurar estructura → UC-A-02.
- CU-04 Configurar período → UC-C-01.
- CU-05 Configurar metas y ponderadores → UC-C-02.
- CU-06 Registrar actividad → UC-F-01.
- CU-07 Adjuntar evidencia → UC-F-04.
- CU-08 Validar evidencia → UC-V-03 y UC-V-04.
- CU-09 Gestionar compromisos → UC-D-02 y UC-F-03.
- CU-10 Consultar tableros → UC-F-02, UC-D-01 y UC-C-03.
- CU-11 Generar informe → UC-C-05.
- CU-12 Auditar y cerrar período → UC-A-05.

## 10. Cobertura de requisitos

- RF cubiertos por los casos: 001–038.
- RNF cubiertos por los casos: 003–009, 011–017.
- RNF fuera de alcance de UX: 001 disponibilidad, 010 respaldo, 013 compatibilidad, 018 monitoreo.
- HU cubiertas: 01–31.
- Requisitos sin caso de uso principal: RNF-001, RNF-010, RNF-013, RNF-018; se tratan como operación, no como pantalla.
- Extras: IoT, cartas, calidad y cumplimiento quedan como módulos laterales; no son el flujo de la demo.

## 11. Regla de oro del árbol

- Si un caso de uso no tiene pantalla, no está implementado.
- Si una pantalla no tiene caso de uso, es un mantenedor o un extra.
- Si un rol no tiene caso de uso, no tiene por qué tener menú.
- Si un requisito no tiene caso de uso ni decisión de alcance, no se puede defender.
