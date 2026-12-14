"""Matriz por área y resumen de delegación con la convención del cliente."""

from decimal import Decimal

from apps.sgr import calculos, servicios
from apps.sgr.models import Area, RegistroGestion

from .cargos import ausencias_por_tipo, dias_transcurridos_cliente


def _objetivo_cliente(periodo, area, suma_ponderadores):
    total = periodo.dias_totales or 1
    dias = dias_transcurridos_cliente(periodo, area)
    return (Decimal(suma_ponderadores) * Decimal(dias) / Decimal(total)).quantize(
        calculos.TRES_DECIMALES
    )


def matriz_area(periodo, area):
    """El bloque completo de una pestaña personal."""
    resumen = servicios.resumen_area(periodo, area)
    filas = []
    total = Decimal("0")
    for fila in resumen["filas"]:
        crudo = calculos.porcentaje_crudo(fila["avance"], fila["meta"])
        ponderado = calculos.ponderado_crudo(fila["ponderador"], fila["avance"], fila["meta"])
        total += ponderado
        filas.append(
            {
                **fila,
                "porcentaje_crudo": crudo,
                "ponderado_crudo": ponderado,
            }
        )
    total += resumen["ajuste"]
    objetivo = _objetivo_cliente(periodo, area, resumen["suma_ponderadores"])
    actividades = (
        RegistroGestion.objects.filter(
            area=area,
            fecha__gte=periodo.inicio,
            fecha__lte=periodo.termino,
        )
        .select_related("indicador", "funcionario", "vecino")
        .order_by("-fecha", "-pk")[:10]
    )
    return {
        **resumen,
        "filas_cliente": filas,
        "total_cliente": total.quantize(calculos.TRES_DECIMALES),
        "objetivo_cliente": objetivo,
        "relativo_cliente": calculos.relativo(total, objetivo),
        "semaforo_cliente": calculos.semaforo(total, objetivo, periodo.umbral_ambar),
        "ausencias": ausencias_por_tipo(periodo, area),
        "dias_cliente": dias_transcurridos_cliente(periodo, area),
        "actividades_recientes": actividades,
    }


def resumen_delegacion(periodo, delegacion=None):
    """Filas por área con las columnas del resumen de la planilla."""
    filas = []
    areas = Area.objects.select_related("cargo", "responsable", "delegacion").filter(
        estado="activo"
    )
    if delegacion is not None:
        areas = areas.filter(delegacion=delegacion)
    for area in areas.order_by("cargo__nombre", "grupo", "nombre"):
        filas.append({"area": area, "matriz": matriz_area(periodo, area)})
    return filas
