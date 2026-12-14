"""Reglas vigentes por fecha y foto de las reglas al cerrar un período.

Una sola fuente para dos requisitos que hasta ahora vivían a medias:

- RF-007/RF-038: metas con `vigente_desde` se resuelven por la fecha de corte
  del período, y al cerrarlo se congela una foto de sus reglas y metas.
- HU-22/HU-25: la foto permite comparar períodos y conservar la historia
  aunque después cambien los parámetros.

El cálculo no toca la base: recibe período y metas, devuelve valores.
"""

from datetime import date
from decimal import Decimal

from django.utils import timezone

# Campos del período que se congelan al cerrar. El orden es el de la ficha.
CAMPOS_REGLA = (
    "umbral_minimo",
    "umbral_ambar",
    "tope_item",
    "tope_total",
    "tope_felicitaciones",
    "tope_reclamos",
    "valor_felicitacion",
    "valor_reclamo",
    "tope_ajuste",
)


def corte(periodo, hoy=None):
    """La fecha con la que se resuelven metas y reglas.

    Un período cerrado se lee con su término: lo que se congeló al cerrar no
    se mueve después. Uno abierto, con hoy, sin salir del rango del período.
    """
    hoy = hoy or timezone.localdate()
    if periodo.esta_cerrado():
        return periodo.termino
    return max(periodo.inicio, min(hoy, periodo.termino))


def meta_vigente(metas, fecha):
    """La meta aplicable a `fecha`: la última que empezó a regir.

    `vigente_desde` vacío significa "desde siempre". Si dos metas comparten la
    fecha, gana la de mayor `pk`, que es la última creada.
    """
    candidatas = [
        meta
        for meta in metas
        if meta.vigente_desde is None or fecha is None or meta.vigente_desde <= fecha
    ]
    if not candidatas:
        return None
    return max(candidatas, key=lambda meta: (meta.vigente_desde or date.min, meta.pk))


def reglas(periodo):
    """Los valores de regla aplicables: la foto si está cerrado, si no el período."""
    foto = periodo.snapshot_reglas or {}
    if periodo.esta_cerrado() and foto.get("reglas"):
        return {
            campo: Decimal(str(foto["reglas"][campo]))
            for campo in CAMPOS_REGLA
            if campo in foto["reglas"]
        }
    return {campo: getattr(periodo, campo) for campo in CAMPOS_REGLA}


def congelar(periodo):
    """La foto que se guarda en `Periodo.snapshot_reglas` al cerrar.

    Incluye versión, fecha de corte, reglas y cada meta con su ponderador. Así
    el tablero de un período cerrado se reproduce sin depender de cambios
    posteriores.
    """
    from apps.sgr.models import MetaIndicador

    metas = (
        MetaIndicador.todos.filter(periodo=periodo)
        .select_related("area", "indicador")
        .order_by("area__nombre", "indicador__nombre", "pk")
    )
    return {
        "version": periodo.version,
        "fecha_corte": corte(periodo).isoformat(),
        "reglas": {
            campo: str(getattr(periodo, campo))
            for campo in CAMPOS_REGLA
        },
        "metas": [
            {
                "pk": meta.pk,
                "area_pk": meta.area_id,
                "area": meta.area.nombre,
                "indicador_pk": meta.indicador_id,
                "indicador": meta.indicador.nombre,
                "ponderador": str(meta.ponderador),
                "meta": str(meta.meta),
                "funcionario": meta.funcionario_id,
                "vigente_desde": (
                    meta.vigente_desde.isoformat() if meta.vigente_desde else None
                ),
            }
            for meta in metas
        ],
    }


def comparar(foto_a, foto_b):
    """La brecha entre dos períodos: avance, reglas y metas cambiadas.

    Recibe dos fotos de `congelar` (o el snapshot de un período cerrado) y
    devuelve las diferencias legibles para la vista histórica (HU-22).
    """
    if not foto_a or not foto_b:
        return {"reglas": [], "metas": []}
    reglas_a = foto_a.get("reglas", {})
    reglas_b = foto_b.get("reglas", {})
    cambios_regla = [
        {
            "campo": campo,
            "antes": reglas_a.get(campo),
            "ahora": reglas_b.get(campo),
        }
        for campo in CAMPOS_REGLA
        if reglas_a.get(campo) != reglas_b.get(campo)
    ]
    metas_a = {meta["pk"]: meta for meta in foto_a.get("metas", [])}
    metas_b = {meta["pk"]: meta for meta in foto_b.get("metas", [])}
    cambios_meta = []
    for pk in sorted(set(metas_a) | set(metas_b)):
        antes = metas_a.get(pk)
        ahora = metas_b.get(pk)
        if antes and ahora and (
            antes.get("ponderador") != ahora.get("ponderador")
            or antes.get("meta") != ahora.get("meta")
        ):
            cambios_meta.append(
                {
                    "area": ahora.get("area") or antes.get("area"),
                    "indicador": ahora.get("indicador") or antes.get("indicador"),
                    "antes": antes,
                    "ahora": ahora,
                }
            )
    return {"reglas": cambios_regla, "metas": cambios_meta}
