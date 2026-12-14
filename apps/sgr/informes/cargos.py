"""Cargos, ausencias y días del informe de matriz."""

from collections import OrderedDict

from django.db.models import Q
from django.utils import timezone

from apps.common.lenguaje import hoja_de_cargo
from apps.sgr.models import AUSENCIAS, Area, Ausencia


def cargos_con_areas(periodo, delegacion=None):
    """Agrupa las áreas por cargo para las pestañas del informe."""
    areas = Area.objects.select_related("cargo", "responsable", "delegacion").filter(
        estado="activo"
    )
    if delegacion is not None:
        areas = areas.filter(delegacion=delegacion)
    grupos = OrderedDict()
    for area in areas.order_by("cargo__nombre", "grupo", "nombre"):
        clave = area.cargo.nombre if area.cargo_id else area.get_grupo_display()
        codigo = area.cargo.codigo if area.cargo_id else area.grupo
        hoja = hoja_de_cargo(codigo, clave)
        grupos.setdefault(
            clave,
            {"cargo": clave, "hoja": hoja, "areas": []},
        )["areas"].append(area)
    return list(grupos.values())


def ausencias_por_tipo(periodo, area):
    """Días de ausencia por tipo, con los códigos de la planilla."""
    totales = {codigo: 0 for codigo, _ in AUSENCIAS}
    ausencias = Ausencia.objects.filter(area=area).filter(
        Q(periodo=periodo) | Q(periodo__isnull=True)
    )
    for ausencia in ausencias:
        totales[ausencia.tipo] = totales.get(ausencia.tipo, 0) + ausencia.dias
    return totales


def dias_transcurridos_cliente(periodo, area):
    """Días transcurridos como la planilla: diferencia, sin tope en el total."""
    if not periodo:
        return 0
    hoy = timezone.localdate()
    if hoy < periodo.inicio:
        return 0
    if hoy >= periodo.termino:
        transcurridos = periodo.dias_totales
    else:
        transcurridos = (hoy - periodo.inicio).days
    ausencias = sum(ausencias_por_tipo(periodo, area).values())
    return max(0, transcurridos - ausencias)
