"""Formularios de las tablas de cumplimiento de la Ley 21.719."""

from apps.common.forms import FormularioCRUD
from apps.cumplimiento.models import Consentimiento, SolicitudTitular


class SolicitudTitularForm(FormularioCRUD):
    filas = (
        ("vecino", "tipo"),
        ("fecha_solicitud", "estado"),
        ("detalle",),
    )

    class Meta:
        model = SolicitudTitular
        fields = ("vecino", "tipo", "fecha_solicitud", "estado", "detalle")


class ConsentimientoForm(FormularioCRUD):
    filas = (
        ("vecino", "actividad"),
        ("otorgado", "revocado"),
        ("version_politica",),
    )

    class Meta:
        model = Consentimiento
        fields = (
            "vecino",
            "actividad",
            "otorgado",
            "revocado",
            "version_politica",
        )
