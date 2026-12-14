"""Informe de matriz SGR fiel a la planilla del cliente.

La API pública se mantiene: `from apps.sgr import informes` y las funciones
`cargos_con_areas`, `matriz_area`, `resumen_delegacion`, `resumen_tubo`,
`exportar_excel` y `matriz_serializada` siguen disponibles.
"""

from .cargos import ausencias_por_tipo, cargos_con_areas, dias_transcurridos_cliente
from .excel import exportar_excel
from .matriz import matriz_area, resumen_delegacion
from .serializacion import matriz_serializada
from .tubo import resumen_tubo

__all__ = [
    "ausencias_por_tipo",
    "cargos_con_areas",
    "dias_transcurridos_cliente",
    "exportar_excel",
    "matriz_area",
    "matriz_serializada",
    "resumen_delegacion",
    "resumen_tubo",
]
