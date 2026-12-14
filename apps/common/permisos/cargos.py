"""Cargos operativos y matriz de permisos por cargo.

Los códigos salen del descriptor de funciones de las Delegaciones y se siembran
desde `datos_nuevos/cargos.json`. No son roles de acceso: conviven con el rol
(un usuario tiene rol y cargo) y la consulta de permisos los une.
"""

CARGO_GESTOR_SOCIAL = "gestor-social"
CARGO_APOYO_ADMINISTRATIVO = "apoyo-administrativo"
CARGO_ORGANIZACIONES_COMUNITARIAS = "organizaciones-comunitarias"
CARGO_GESTOR_COMPRAS = "gestor-de-compras-y-proyectos"
CARGO_GESTION_PLANIFICACION = "gestion-y-planificacion"
CARGO_COORDINADOR_SERVICIOS = "coordinador-de-servicios-comunitarios"

CARGOS = [
    CARGO_GESTOR_SOCIAL,
    CARGO_APOYO_ADMINISTRATIVO,
    CARGO_ORGANIZACIONES_COMUNITARIAS,
    CARGO_GESTOR_COMPRAS,
    CARGO_GESTION_PLANIFICACION,
    CARGO_COORDINADOR_SERVICIOS,
]

# Matriz de permisos por cargo, con la misma forma que `MATRIZ`: por módulo,
# qué cargos leen y qué cargos escriben. Suma a lo que concede el rol. Refleja
# el "Descriptor de funciones para los cargos de las Delegaciones" (2026).
MATRIZ_CARGO = {
    "cases": {
        "read": set(CARGOS),
        "write": {
            CARGO_GESTOR_SOCIAL,
            CARGO_APOYO_ADMINISTRATIVO,
            CARGO_COORDINADOR_SERVICIOS,
        },
    },
    "neighbors": {
        "read": set(CARGOS),
        "write": {
            CARGO_GESTOR_SOCIAL,
            CARGO_ORGANIZACIONES_COMUNITARIAS,
            CARGO_APOYO_ADMINISTRATIVO,
            CARGO_COORDINADOR_SERVICIOS,
        },
    },
    "goals": {
        "read": {CARGO_GESTOR_COMPRAS, CARGO_GESTION_PLANIFICACION},
        "write": {CARGO_GESTION_PLANIFICACION},
    },
    "attention_types": {
        "read": {CARGO_GESTOR_SOCIAL},
        "write": set(),
    },
    "attention_subtypes": {
        "read": {CARGO_GESTOR_SOCIAL},
        "write": set(),
    },
    "community": {
        "read": set(CARGOS),
        "write": {CARGO_ORGANIZACIONES_COMUNITARIAS},
    },
    "sgr": {
        "read": {CARGO_GESTION_PLANIFICACION},
        "write": {CARGO_GESTION_PLANIFICACION},
    },
    "sgr_records": {
        "read": set(CARGOS),
        "write": set(CARGOS),
    },
    "tasks": {
        "read": set(CARGOS),
        "write": set(CARGOS),
    },
    "evidence": {
        "read": set(CARGOS),
        "write": set(CARGOS),
    },
    "validation": {
        "read": set(CARGOS),
        "write": set(),
    },
    "territories": {
        "read": set(CARGOS),
        "write": set(),
    },
    "social_cases": {
        "read": set(CARGOS),
        "write": {CARGO_GESTOR_SOCIAL},
    },
    "comments": {
        "read": set(CARGOS),
        "write": set(CARGOS),
    },
    "alerts": {
        "read": set(CARGOS),
        "write": set(),
    },
}
