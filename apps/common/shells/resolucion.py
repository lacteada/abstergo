"""Resolución de la shell por rol y, dentro de funcionario, por cargo."""

from apps.common.lenguaje import hoja_de_cargo as _hoja_de_cargo
from apps.common.permisos import FUNCIONARIO, codigo_de

from .cargos import SHELL_FUNCIONARIO, SHELLS_POR_CARGO
from .roles import SHELL_PUBLICO, SHELLS_POR_ROL


def shell_de(usuario):
    """La shell del rol y, dentro de funcionario, la del cargo."""
    if usuario is None or not getattr(usuario, "is_authenticated", False):
        return SHELL_PUBLICO
    codigo = codigo_de(usuario)
    if codigo == FUNCIONARIO:
        cargo = getattr(usuario, "cargo", None)
        return SHELLS_POR_CARGO.get(
            getattr(cargo, "codigo", ""),
            SHELL_FUNCIONARIO,
        )
    return SHELLS_POR_ROL.get(codigo, SHELL_FUNCIONARIO)


def hoja_de_cargo(codigo, defecto=""):
    """Compatibilidad: la fuente vive en `apps.common.lenguaje`."""
    return _hoja_de_cargo(codigo, defecto)
