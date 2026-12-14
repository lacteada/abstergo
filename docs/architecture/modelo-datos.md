# Modelo de datos

## Entidades de la guía §8 y su implementación

| Entidad (guía) | Modelo | Datos mínimos |
|---|---|---|
| Delegación | `organizacion.Delegacion` | código, nombre, dirección, comuna, responsable, estado |
| Funcionario | `cuentas.Usuario` | email, nombre, cargo, delegación, rol, estado |
| Cargo y función | `organizacion.Cargo` | código, nombre, funciones, ítems medibles |
| Período | `sgr.Periodo` | inicio, término, días, situación, umbrales, topes, versión |
| Meta | `sgr.MetaIndicador` | período, área, indicador, funcionario, meta, ponderador, vigencia |
| Actividad | `sgr.RegistroGestion` | fecha, área, indicador, vecino, contacto, etapa, estado |
| Compromiso | `tubo.TareaTubo` | título, estado, territorio, responsable, fechas, orden |
| Evidencia | `sgr.Evidencia` | archivo o vínculo, registro, compromiso, autor, estado de revisión |
| Validación | `sgr.Validacion` | evidencia, verificador, decisión, observación, versión |
| Indicador | calculado en `sgr.servicios` | avance, cumplimiento, ponderado, semáforo |
| Auditoría | `cumplimiento.RegistroAuditoria`, `tubo.HistorialEstado` | usuario, evento, entidad, valor anterior y nuevo |

## Entidades de apoyo

- `Vecino`, `Atencion`, `CasoSocial`, `Llamada`.
- `Organizacion` (OROC) y su directiva.
- `Ausencia`, `AjusteConducta`, `Comentario`, `Alerta`.
- `Carta` del tubo.

## ERD

```mermaid
erDiagram
    DELEGACION ||--o{ TERRITORIO : contiene
    DELEGACION ||--o{ USUARIO : asigna
    DELEGACION ||--o{ AREA : agrupa
    DELEGACION ||--o{ TAREA_TUBO : recibe
    CARGO ||--o{ USUARIO : ocupa
    CARGO ||--o{ AREA : define
    CARGO ||--o{ INDICADOR : mide
    PERIODO ||--o{ AREA : evalúa
    AREA ||--o{ META_INDICADOR : fija
    INDICADOR ||--o{ META_INDICADOR : compone
    USUARIO ||--o{ META_INDICADOR : personaliza
    AREA ||--o{ REGISTRO_GESTION : registra
    INDICADOR ||--o{ REGISTRO_GESTION : clasifica
    VECINO ||--o{ REGISTRO_GESTION : recibe
    REGISTRO_GESTION ||--o{ EVIDENCIA : respalda
    TAREA_TUBO ||--o{ EVIDENCIA : cierra
    EVIDENCIA ||--o{ VALIDACION : revisa
    PERIODO ||--o{ AUSENCIA : descuenta
    AREA ||--o{ AUSENCIA : afecta
    AREA ||--o{ AJUSTE_CONDUCTA : ajusta
    PERIODO ||--o{ AJUSTE_CONDUCTA : aplica

    DELEGACION {
        string codigo
        string nombre
        string comuna
        string estado
    }
    USUARIO {
        string email
        string rol
        string cargo
        string delegacion
        bool activo
    }
    CARGO {
        string codigo
        string nombre
        text funciones
    }
    PERIODO {
        date inicio
        date termino
        int dias
        string situacion
        decimal umbral_minimo
        decimal umbral_ambar
        decimal tope_item
        decimal tope_total
        int version
    }
    AREA {
        string nombre
        string grupo
        string cargo
        string delegacion
        bool excepcion_ponderadores
    }
    INDICADOR {
        string nombre
        string unidad
        string tipo_calculo
        bool requiere_evidencia
    }
    META_INDICADOR {
        decimal meta
        decimal ponderador
        date vigente_desde
    }
    REGISTRO_GESTION {
        date fecha
        decimal cantidad
        string etapa
        string estado
        bool puntua
        int version
    }
    EVIDENCIA {
        file archivo
        string vinculo
        string estado_revision
        string huella
    }
    VALIDACION {
        string decision
        string observacion
        date fecha
    }
    TAREA_TUBO {
        string titulo
        string estado
        date fecha_comprometida
        date fecha_cierre
    }
    AUSENCIA {
        string tipo
        date desde
        date hasta
    }
    AJUSTE_CONDUCTA {
        string tipo
        decimal valor
        date fecha
    }
```

## Reglas de persistencia

- **Borrado lógico** en catálogos y entidades operativas (`BorradoLogico`): `objects` ve activos, `todos` ve todos.
- **Código visible** (`ConReferencia`): prefijo + número, único e inmutable (VEC, DEL, CRG, PER, GES, EVE, TUB…).
- **Contexto de delegación**: el usuario opera dentro de su delegación o de las `delegaciones_autorizadas`.
- **Concurrencia optimista**: `RegistroGestion.version` y `Validacion.version` rechazan escrituras con versión antigua.
- **Unicidad de metas**: una meta general y una por funcionario para el mismo período, área e indicador.
- **Resumen sin doble conteo**: si existen meta general y meta por funcionario, el resumen del área usa la del responsable y luego la general.

## Cambios 2026-12-13

- `CasoSocial` agrega `requiere_visita`, `fecha_programada_visita`, `fecha_visita`, `fecha_entrega_informe`, `fecha_entrega_beneficio`, `fecha_cierre` y `motivo_cierre` (migración `casos/0005`).
- `Atencion` conserva `caso` y se registra desde la ficha del caso; el máximo de tres gestiones se valida en modelo y formulario.
- `GET /api/v1/sgr/summary/` expone el tablero calculado (cargos, áreas, ponderación, semáforo, resumen y tubo) para la app.
