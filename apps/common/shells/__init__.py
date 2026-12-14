"""API pública de shells.

Los imports históricos (`from apps.common.shells import shell_de`) siguen
funcionando: este paquete reexporta el modelo, las shells y la resolución.
"""

from apps.common.lenguaje import (
    COLUMNAS_CARTAS,
    COLUMNAS_PONDERACION,
    COLUMNAS_RESUMEN,
    COLUMNAS_TUBO,
)

from .cargos import SHELL_FUNCIONARIO, SHELLS_POR_CARGO
from .modelos import Shell
from .resolucion import hoja_de_cargo, shell_de
from .roles import (
    SHELL_ADMIN,
    SHELL_CONSULTA,
    SHELL_COORDINADOR,
    SHELL_DELEGADO,
    SHELL_PUBLICO,
    SHELL_VERIFICADOR,
    SHELLS_POR_ROL,
)

__all__ = [
    "COLUMNAS_CARTAS",
    "COLUMNAS_PONDERACION",
    "COLUMNAS_RESUMEN",
    "COLUMNAS_TUBO",
    "SHELLS_POR_CARGO",
    "SHELLS_POR_ROL",
    "SHELL_ADMIN",
    "SHELL_CONSULTA",
    "SHELL_COORDINADOR",
    "SHELL_DELEGADO",
    "SHELL_FUNCIONARIO",
    "SHELL_PUBLICO",
    "SHELL_VERIFICADOR",
    "Shell",
    "hoja_de_cargo",
    "shell_de",
]
