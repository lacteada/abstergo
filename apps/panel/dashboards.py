"""Los tableros por rol: cada perfil abre su propia pantalla de trabajo.

- Delegado: el estado de su delegación (compromisos, evidencias, plazos).
- Coordinador: la consola de configuración del período (topes y metas).
- Funcionario: su ficha, sus metas y su actividad reciente.

La vista solo renderiza: todo el cálculo se arma acá, una vez.
"""

from decimal import Decimal

from django.db.models import Count
from django.utils import timezone

from apps.common.delegaciones import activa
from apps.sgr.models import (
    AjusteConducta,
    Area,
    Evidencia,
    MetaIndicador,
    RegistroGestion,
)
from apps.sgr.servicios import _avance
from apps.tubo.models import TareaTubo


def _proximos(queryset, limite=6):
    """Los compromisos más urgentes: primero los vencidos y los sin fecha."""
    tareas = list(queryset.select_related("delegacion"))
    tareas.sort(
        key=lambda tarea: (
            tarea.fecha_compromiso is None,
            tarea.fecha_compromiso or timezone.localdate(),
            tarea.pk,
        )
    )
    return tareas[:limite]


def panel_delegacion(request):
    """El resumen de la delegación activa, para el delegado."""
    delegacion = activa(request)
    base = TareaTubo.objects.all()
    evidencias = Evidencia.objects.all()
    areas = Area.objects.all()
    if delegacion is not None:
        base = base.filter(delegacion=delegacion)
        evidencias = evidencias.filter(compromiso__delegacion=delegacion)
        areas = areas.filter(delegacion=delegacion)

    por_estado = {
        fila["estado"]: fila["total"]
        for fila in base.values("estado").annotate(total=Count("pk"))
    }
    return {
        "delegacion": delegacion,
        "compromisos": base.count(),
        "abiertos": sum(
            por_estado.get(estado, 0)
            for estado in ("ingresada", "pendiente", "en_proceso")
        ),
        "por_verificar": por_estado.get("por_verificar", 0),
        "realizados": por_estado.get("realizada", 0),
        "vencidos": base.exclude(estado="realizada")
        .filter(fecha_compromiso__lt=timezone.localdate())
        .count(),
        "evidencias_pendientes": evidencias.filter(
            estado_revision="pendiente"
        ).count(),
        "areas": areas.count(),
        "pendientes": _proximos(base.exclude(estado="realizada")),
    }


def consola_periodo(periodo):
    """La configuración del período: topes, metas y ajustes, en una sola vista."""
    if periodo is None:
        return None
    metas = MetaIndicador.objects.filter(periodo=periodo)
    conductas = AjusteConducta.objects.filter(periodo=periodo)
    return {
        "periodo": periodo,
        "areas": Area.objects.filter(metas__periodo=periodo).distinct().count(),
        "metas": metas.count(),
        "metas_por_funcionario": metas.filter(funcionario__isnull=False).count(),
        "reclamos": conductas.filter(tipo="reclamo").count(),
        "felicitaciones": conductas.filter(tipo="felicitacion").count(),
        "umbral_minimo": periodo.umbral_minimo,
        "umbral_ambar": periodo.umbral_ambar,
        "tope_item": periodo.tope_item,
        "tope_total": periodo.tope_total,
        "tope_reclamos": periodo.tope_reclamos,
        "tope_felicitaciones": periodo.tope_felicitaciones,
        "tope_ajuste": periodo.tope_ajuste,
    }


def ficha_funcionario(usuario, periodo):
    """La ficha del funcionario: sus áreas, sus metas y su actividad."""
    areas = Area.objects.filter(responsable=usuario).select_related(
        "cargo", "delegacion"
    )
    metas = []
    if periodo is not None:
        for meta in MetaIndicador.objects.filter(
            periodo=periodo, funcionario=usuario
        ).select_related("indicador", "area"):
            avance = _avance(periodo, meta.area, meta.indicador, usuario)
            metas.append(
                {
                    "meta": meta,
                    "avance": avance,
                    "cumplido": (avance / meta.meta) if meta.meta else Decimal("0"),
                }
            )
    registros = RegistroGestion.objects.filter(funcionario=usuario)
    if periodo is not None:
        registros = registros.filter(
            fecha__gte=periodo.inicio, fecha__lte=periodo.termino
        )
    return {
        "usuario": usuario,
        "areas": areas,
        "metas": metas,
        "periodo": periodo,
        "registros": registros.count(),
        "compromisos_abiertos": TareaTubo.objects.filter(responsable=usuario)
        .exclude(estado="realizada")
        .count(),
        "pendientes": _proximos(
            TareaTubo.objects.filter(responsable=usuario).exclude(estado="realizada")
        ),
        "ultimos": registros.select_related("indicador", "area").order_by("-fecha")[:6],
    }
