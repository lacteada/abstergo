"""API pública de autorización por rol y cargo.

Los imports históricos (`from apps.common.permisos import puede`) siguen
funcionando: este paquete reexporta la matriz y las funciones.
"""

from .cargos import (
    CARGO_APOYO_ADMINISTRATIVO,
    CARGO_COORDINADOR_SERVICIOS,
    CARGO_GESTION_PLANIFICACION,
    CARGO_GESTOR_COMPRAS,
    CARGO_GESTOR_SOCIAL,
    CARGO_ORGANIZACIONES_COMUNITARIAS,
    CARGOS,
    MATRIZ_CARGO,
)
from .consulta import (
    MODELO_A_MODULO,
    alcance_global,
    cargo_de,
    codigo_de,
    modulo_de,
    modulos_de,
    puede,
)
from .roles import (
    ADMIN,
    ALCANCE_GLOBAL,
    CONSULTA,
    COORDINADOR,
    DELEGADO,
    FUNCIONARIO,
    MATRIZ,
    ROLES,
    VERIFICADOR,
)

__all__ = [
    "ADMIN",
    "ALCANCE_GLOBAL",
    "CARGO_APOYO_ADMINISTRATIVO",
    "CARGO_COORDINADOR_SERVICIOS",
    "CARGO_GESTION_PLANIFICACION",
    "CARGO_GESTOR_COMPRAS",
    "CARGO_GESTOR_SOCIAL",
    "CARGO_ORGANIZACIONES_COMUNITARIAS",
    "CARGOS",
    "CONSULTA",
    "COORDINADOR",
    "DELEGADO",
    "FUNCIONARIO",
    "MATRIZ",
    "MATRIZ_CARGO",
    "MODELO_A_MODULO",
    "ROLES",
    "VERIFICADOR",
    "alcance_global",
    "cargo_de",
    "codigo_de",
    "modulo_de",
    "modulos_de",
    "puede",
]
