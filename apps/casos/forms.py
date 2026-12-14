from apps.casos.models import CasoSocial, Llamada
from apps.common.forms import FormularioCRUD


class CasoSocialForm(FormularioCRUD):
    filas = (
        ("vecino", "responsable"),
        ("fecha_apertura", "estado"),
        ("motivo",),
        ("reingreso", "caso_anterior"),
        ("requiere_visita", "fecha_programada_visita"),
        ("fecha_visita", "fecha_entrega_informe"),
        ("fecha_entrega_beneficio", "fecha_cierre"),
        ("motivo_cierre",),
        ("observaciones",),
    )

    class Meta:
        model = CasoSocial
        fields = (
            "vecino",
            "responsable",
            "fecha_apertura",
            "motivo",
            "estado",
            "reingreso",
            "caso_anterior",
            "requiere_visita",
            "fecha_programada_visita",
            "fecha_visita",
            "fecha_entrega_informe",
            "fecha_entrega_beneficio",
            "fecha_cierre",
            "motivo_cierre",
            "observaciones",
        )


class LlamadaForm(FormularioCRUD):
    filas = (("vecino", "atencion"), ("motivo",), ("fecha_programada", "estado"))

    class Meta:
        model = Llamada
        fields = ("vecino", "atencion", "motivo", "fecha_programada", "estado")
