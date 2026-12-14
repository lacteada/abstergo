"""Roles de acceso y matriz de permisos por rol."""

ADMIN = "admin"
COORDINADOR = "coordinador"
DELEGADO = "delegado"
FUNCIONARIO = "funcionario"
VERIFICADOR = "verificador"
CONSULTA = "consulta"

# Códigos de `Rol.codigo` que existen en el sistema.
ROLES = [ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO, VERIFICADOR, CONSULTA]

# Los que ven por encima de las delegaciones: no se acotan a un territorio.
ALCANCE_GLOBAL = {ADMIN, COORDINADOR}

# Matriz de permisos por módulo:
# - admin: acceso total (lee y escribe en todos los módulos).
# - coordinador: lee todo, escribe metas, SGR, comentarios y alertas; ve todas
#   las delegaciones. No valida evidencias: esa decisión es del verificador.
# - delegado: gestiona atenciones, vecinos, casos y tubo de su delegación.
# - funcionario: registra actividades y evidencias; atiende y crea casos solo
#   si su cargo (gestor social, apoyo administrativo o servicios comunitarios)
#   lo habilita.
# - verificador: valida evidencias y lee el contexto de la actividad.
# - consulta: solo lectura de tableros e informes.
MATRIZ = {
    "quality": {"read": {ADMIN, COORDINADOR}, "write": {ADMIN}},
    "cases": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN, DELEGADO},
    },
    "neighbors": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN, DELEGADO},
    },
    "delegations": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN},
    },
    "goals": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN, COORDINADOR},
    },
    "attention_types": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN},
    },
    "attention_subtypes": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN},
    },
    "users": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN},
    },
    "roles": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN},
    },
    "positions": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN},
    },
    # Organizaciones comunitarias: juntas de vecinos y agrupaciones (OROC).
    "community": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO, CONSULTA},
        "write": {ADMIN, DELEGADO},
    },
    # Matriz SGR: configuración (periodos, áreas, indicadores, metas).
    "sgr": {
        "read": {ADMIN, COORDINADOR, CONSULTA},
        "write": {ADMIN, COORDINADOR},
    },
    # Matriz SGR: registro diario de gestiones.
    "sgr_records": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO, VERIFICADOR, CONSULTA},
        "write": {ADMIN, DELEGADO, FUNCIONARIO},
    },
    # Matriz SGR: reclamos, felicitaciones y ajuste de días del semáforo.
    "sgr_adjustments": {
        "read": {ADMIN, COORDINADOR, DELEGADO},
        "write": {ADMIN, DELEGADO},
    },
    # Tubo de trabajo: tareas de la delegación (kanban).
    "tasks": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN, DELEGADO, FUNCIONARIO},
    },
    # Territorios (sectores) por delegación.
    "territories": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN},
    },
    # Casos sociales (acompañamiento al vecino).
    "social_cases": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN, DELEGADO},
    },
    # Comentarios sobre registros.
    "comments": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
        "write": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO},
    },
    # Alertas del sistema.
    "alerts": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO, CONSULTA},
        "write": {ADMIN, COORDINADOR},
    },
    # Evidencias: las sube quien registra.
    "evidence": {
        "read": {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO, VERIFICADOR},
        "write": {ADMIN, DELEGADO, FUNCIONARIO},
    },
    # Validación de evidencias: la ejerce el verificador (quien registra no
    # valida). El coordinador solo lee la cola, no decide.
    "validation": {
        "read": {ADMIN, COORDINADOR, DELEGADO, VERIFICADOR},
        "write": {ADMIN, VERIFICADOR},
    },
    # Control de acceso IoT. El alcance real es por departamento y lo resuelve
    # `apps.iot.services`; acá solo se declara el módulo para el contrato.
    "iot": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN},
    },
    # Ley 21.719: solicitudes del titular (ARCOP), consentimientos e incidentes.
    # El coordinador las lee; el admin las gestiona y responde.
    "compliance": {
        "read": {ADMIN, COORDINADOR},
        "write": {ADMIN},
    },
}
