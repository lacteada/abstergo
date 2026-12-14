"""Modelo de una shell: hoja, títulos, ítems y etiquetas del cliente."""

from dataclasses import dataclass, field

from apps.common.lenguaje import (
    COLUMNAS_CARTAS,
    COLUMNAS_PONDERACION,
    COLUMNAS_RESUMEN,
    COLUMNAS_TUBO,
)


@dataclass(frozen=True)
class Shell:
    codigo: str
    hoja: str
    titulo: str
    subtitulo: str
    items: tuple[str, ...] = ()
    etiquetas: dict[str, str] = field(default_factory=dict)
    grupos: dict[str, str] = field(default_factory=dict)
    acciones: dict[str, str] = field(default_factory=dict)
    columnas_ponderacion: tuple[str, ...] = COLUMNAS_PONDERACION
    columnas_resumen: tuple[str, ...] = COLUMNAS_RESUMEN
    columnas_tubo: tuple[str, ...] = COLUMNAS_TUBO
    columnas_cartas: tuple[str, ...] = COLUMNAS_CARTAS

    def etiqueta(self, seccion, defecto):
        return self.etiquetas.get(seccion, defecto)

    def grupo(self, clave, defecto):
        return self.grupos.get(clave, defecto)

    def accion(self, titulo):
        return self.acciones.get(titulo, titulo.upper())
