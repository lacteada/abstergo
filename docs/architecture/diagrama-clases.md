# Diagrama de clases del dominio

- Fecha: 2026-12-13.
- Fuente: `apps/*/models.py` y `docs/architecture/modelo-datos.md`.
- Notación: Mermaid `classDiagram`; las multiplicidades siguen las claves foráneas reales.
- Alcance: dominio SGR, tubo, atenciones, casos y seguridad. No incluye vistas, serializers ni tablas de Django.

```mermaid
classDiagram
    class Rol {
        +codigo
        +nombre
        +descripcion
    }
    class Cargo {
        +codigo
        +nombre
        +descripcion
        +funciones
    }
    class Usuario {
        +email
        +first_name
        +last_name
        +rol
        +cargo
        +delegacion
        +delegaciones_autorizadas
        +is_active
    }
    class Delegacion {
        +codigo
        +nombre
        +estado
    }
    class Territorio {
        +codigo
        +nombre
        +delegacion
    }
    class Vecino {
        +referencia
        +nombre
        +rut
        +direccion
        +telefono
        +territorio
    }
    class TipoAtencion {
        +codigo
        +nombre
        +grupo
    }
    class SubAtencion {
        +codigo
        +nombre
        +tipo
        +forma
    }
    class Atencion {
        +referencia
        +fecha
        +motivo
        +detalle
        +estado
        +canal
        +vecino
        +caso
        +tipo_atencion
        +sub_atencion
        +delegacion
        +funcionario
    }
    class CasoSocial {
        +referencia
        +motivo
        +descripcion
        +estado
        +fecha_apertura
        +requiere_visita
        +fecha_visita
        +fecha_entrega_informe
        +fecha_entrega_beneficio
        +fecha_cierre
        +vecino
        +responsable
    }
    class Llamada {
        +fecha
        +resultado
        +atencion
    }
    class Meta {
        +codigo
        +nombre
        +delegacion
    }
    class Organizacion {
        +referencia
        +nombre
        +tipo
        +situacion
    }
    class Periodo {
        +nombre
        +inicio
        +termino
        +umbral_ambar
    }
    class Area {
        +codigo
        +nombre
        +grupo
        +cargo
        +responsable
        +delegacion
    }
    class Indicador {
        +codigo
        +nombre
        +grupo
        +unidad
        +cargo
    }
    class MetaIndicador {
        +periodo
        +area
        +indicador
        +funcionario
        +ponderador
        +meta
    }
    class RegistroGestion {
        +referencia
        +fecha
        +cantidad
        +detalle
        +estado
        +puntua
        +periodo
        +area
        +indicador
        +funcionario
        +vecino
    }
    class Ausencia {
        +tipo
        +dias
        +periodo
        +area
    }
    class AjusteConducta {
        +tipo
        +fecha
        +respaldo
        +periodo
        +area
    }
    class TareaTubo {
        +referencia
        +titulo
        +descripcion
        +estado
        +tipo
        +solicitante
        +fecha_ingreso
        +fecha_compromiso
        +delegacion
        +territorio
        +responsable
        +apoyo
        +vecino
        +atencion
        +carta
    }
    class HistorialEstado {
        +estado_anterior
        +accion_destino
        +motivo
        +fecha
        +usuario
        +tarea
    }
    class Carta {
        +referencia
        +correlativo
        +asunto
        +destinatario
        +remitente
        +fecha
        +estado
        +delegacion
    }
    class Evidencia {
        +referencia
        +tipo
        +archivo
        +vinculo
        +huella
        +estado_revision
        +autor
        +registro
        +compromiso
    }
    class Validacion {
        +decision
        +observacion
        +fecha
        +verificador
        +evidencia
    }
    class Comentario {
        +texto
        +fecha
        +usuario
        +registro
    }
    class Alerta {
        +tipo
        +mensaje
        +fecha
        +periodo
    }

    Rol "1" --> "*" Usuario : asigna
    Cargo "0..1" --> "*" Usuario : ocupa
    Delegacion "1" --> "*" Usuario : adscribe
    Delegacion "1" --> "*" Territorio : contiene
    Delegacion "1" --> "*" Area : contiene
    Delegacion "1" --> "*" TareaTubo : contiene
    Delegacion "1" --> "*" Carta : emite
    Territorio "1" --> "*" Vecino : ubica
    Vecino "1" --> "*" Atencion : recibe
    Vecino "1" --> "*" CasoSocial : acompaña
    Vecino "1" --> "*" TareaTubo : solicita
    TipoAtencion "1" --> "*" SubAtencion : agrupa
    TipoAtencion "1" --> "*" Atencion : clasifica
    SubAtencion "1" --> "*" Atencion : detalla
    CasoSocial "0..1" --> "*" Atencion : gestiona
    Atencion "1" --> "*" Llamada : deriva
    Atencion "0..1" --> "*" TareaTubo : origina
    Periodo "1" --> "*" Area : contiene
    Periodo "1" --> "*" MetaIndicador : fija
    Periodo "1" --> "*" RegistroGestion : acumula
    Periodo "1" --> "*" Ausencia : descuenta
    Periodo "1" --> "*" AjusteConducta : ajusta
    Cargo "0..1" --> "*" Area : agrupa
    Cargo "0..1" --> "*" Indicador : especializa
    Usuario "0..1" --> "*" Area : responde
    Area "1" --> "*" MetaIndicador : pondera
    Indicador "1" --> "*" MetaIndicador : mide
    Usuario "0..1" --> "*" MetaIndicador : personaliza
    Area "1" --> "*" RegistroGestion : registra
    Indicador "1" --> "*" RegistroGestion : cuenta
    Usuario "1" --> "*" RegistroGestion : ejecuta
    RegistroGestion "1" --> "*" Evidencia : respalda
    TareaTubo "1" --> "*" HistorialEstado : audita
    TareaTubo "1" --> "*" Evidencia : respalda
    Carta "0..1" --> "*" TareaTubo : origina
    Evidencia "1" --> "*" Validacion : revisa
    Usuario "1" --> "*" Validacion : verifica
    RegistroGestion "1" --> "*" Comentario : comenta
    Usuario "1" --> "*" Comentario : escribe
    Periodo "0..1" --> "*" Alerta : contexto
```

## Reglas que el diagrama hace explícitas

- Un usuario tiene **un rol** y, si es funcionario, **un cargo**. El cargo no reemplaza al rol: la autorización es la unión de ambos.
- Un **caso social** admite hasta tres **atenciones/gestiones**; la cuarta se rechaza en modelo y formulario.
- Una **evidencia** pertenece a un registro SGR o a un compromiso; el **verificador** no puede validar la propia.
- El **tubo** conserva cinco estados internos; el informe del cliente agrupa `por_verificar` dentro de “En proceso” para mostrar cuatro etapas.
- **MetaIndicador** puede ser general o personal; el resumen elige la meta del responsable y evita duplicar ponderadores.
- **Periodo** es el eje temporal de la matriz, los registros, las ausencias y los ajustes.
