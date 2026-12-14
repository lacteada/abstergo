"""Formularios de operación SGR: registros, evidencias y ajustes."""

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.common.forms import FormularioCRUD
from apps.common.widgets import CampoTelefono
from apps.sgr.models import (
    AjusteConducta,
    Ausencia,
    Evidencia,
    RegistroGestion,
    Validacion,
)
from apps.sgr.validaciones import falta_evidencia_cierre


class RegistroGestionForm(FormularioCRUD):
    filas = (
        ("fecha", "area", "indicador"),
        ("vecino", "funcionario", "cantidad"),
        ("detalle",),
        ("etapa", "tipo_solicitante"),
        ("contacto_nombre", "contacto_telefono"),
        ("accion", "actividad", "organizacion"),
        ("compromiso", "estado"),
    )

    class Meta:
        model = RegistroGestion
        fields = (
            "fecha",
            "area",
            "indicador",
            "vecino",
            "funcionario",
            "cantidad",
            "detalle",
            "etapa",
            "tipo_solicitante",
            "contacto_nombre",
            "contacto_telefono",
            "accion",
            "actividad",
            "organizacion",
            "compromiso",
            "estado",
        )

    # Concurrencia optimista (RF-034/RNF-002).
    version = forms.IntegerField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, request=request, **kwargs)
        self.fields["contacto_telefono"].widget = CampoTelefono()
        if not self.instance.pk:
            self.fields["fecha"].initial = timezone.localdate()
            if request is not None and request.user.is_authenticated:
                self.fields["funcionario"].initial = request.user.pk
        else:
            self.fields["version"].initial = self.instance.version

    def clean(self):
        datos = super().clean()
        if self.instance.pk and datos.get("version") is not None:
            if datos["version"] != self.instance.version:
                raise ValidationError("Otro usuario modificó este registro; vuelve a abrirlo.")
        return datos


class EvidenciaCierreForm(FormularioCRUD):
    """La evidencia que se adjunta al cerrar un compromiso.

    Es el único borde donde se pide: archivo (o vínculo) más un tipo libre. El
    archivo pasa por las mismas reglas de `Evidencia.clean()` (formato y tamaño).
    """

    archivo = forms.FileField(
        label="Evidencia (archivo)",
        required=False,
        help_text="Imagen, PDF, Word, Excel, PowerPoint, texto, video o audio, hasta 25 MB.",
    )
    vinculo = forms.URLField(
        label="Evidencia (vínculo)",
        required=False,
        help_text="Alternativa al archivo: enlace a la evidencia.",
    )
    tipo = forms.CharField(label="Tipo de evidencia", required=False, max_length=40)

    class Meta:
        model = Evidencia
        fields = ("archivo", "vinculo", "tipo")

    def __init__(self, *args, compromiso=None, request=None, **kwargs):
        self.compromiso = compromiso
        super().__init__(*args, request=request, **kwargs)

    def clean(self):
        datos = super().clean()
        archivo = datos.get("archivo")
        vinculo = datos.get("vinculo")
        mensaje = falta_evidencia_cierre(archivo, vinculo)
        if mensaje:
            raise ValidationError({"archivo": mensaje})
        prueba = Evidencia(archivo=archivo, vinculo=vinculo or "", compromiso=self.compromiso)
        try:
            prueba.clean()
        except ValidationError as error:
            raise ValidationError({"archivo": error.messages})
        return datos


class AjusteConductaForm(FormularioCRUD):
    filas = (
        ("area", "tipo"),
        ("fecha", "periodo"),
        ("valor", "medio"),
        ("respaldo",),
    )

    class Meta:
        model = AjusteConducta
        fields = ("area", "tipo", "fecha", "respaldo", "medio", "valor", "periodo")

    def clean(self):
        datos = super().clean()
        periodo = datos.get("periodo") or self.instance.periodo
        area = datos.get("area") or self.instance.area
        tipo = datos.get("tipo") or self.instance.tipo
        if not (periodo and area and tipo):
            return datos
        existentes = AjusteConducta.objects.filter(area=area, periodo=periodo, tipo=tipo).exclude(
            pk=self.instance.pk
        )
        tope = periodo.tope_reclamos if tipo == "reclamo" else periodo.tope_felicitaciones
        if existentes.count() >= tope:
            etiqueta = "reclamos" if tipo == "reclamo" else "felicitaciones"
            raise ValidationError(
                f"El período ya alcanzó el máximo de {tope} {etiqueta} para esta área."
            )
        return datos


class AusenciaForm(FormularioCRUD):
    filas = (
        ("area", "periodo"),
        ("tipo",),
        ("desde", "hasta"),
        ("registrada_por",),
    )

    class Meta:
        model = Ausencia
        fields = ("area", "periodo", "tipo", "desde", "hasta", "registrada_por")


class EvidenciaForm(FormularioCRUD):
    filas = (("compromiso", "registro"), ("tipo",), ("archivo", "vinculo"))

    class Meta:
        model = Evidencia
        fields = ("compromiso", "registro", "archivo", "vinculo", "tipo")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["archivo"].required = False


class ValidacionForm(FormularioCRUD):
    filas = (("evidencia", "decision"), ("observacion",))

    class Meta:
        model = Validacion
        fields = ("evidencia", "decision", "observacion")
