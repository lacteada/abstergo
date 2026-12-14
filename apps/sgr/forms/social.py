"""Formularios de comentarios y alertas SGR."""

from apps.common.forms import FormularioCRUD
from apps.sgr.models import Alerta, Comentario


class ComentarioForm(FormularioCRUD):
    filas = (("registro",), ("texto",))

    class Meta:
        model = Comentario
        fields = ("registro", "texto")


class AlertaForm(FormularioCRUD):
    filas = (("tipo", "severidad"), ("area", "resuelta"), ("mensaje",))

    class Meta:
        model = Alerta
        fields = ("tipo", "severidad", "mensaje", "area", "resuelta")
