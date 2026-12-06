from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.common.forms import FormularioCRUD
from apps.common.widgets import CampoTelefono
from apps.sgr.models import (
    AjusteConducta,
    Alerta,
    Area,
    Ausencia,
    Comentario,
    Evidencia,
    Indicador,
    MetaIndicador,
    Periodo,
    RegistroGestion,
    Validacion,
)
from apps.sgr.validaciones import falta_evidencia_cierre


class PeriodoForm(FormularioCRUD):
    filas = (
        ("nombre",),
        ("inicio", "termino", "dias"),
        ("situacion", "estado"),
        ("umbral_minimo", "umbral_ambar"),
        ("tope_item", "tope_total"),
        ("tope_felicitaciones", "tope_reclamos"),
        ("valor_felicitacion", "valor_reclamo", "tope_ajuste"),
    )

    class Meta:
        model = Periodo
        fields = (
            "nombre",
            "inicio",
            "termino",
            "dias",
            "situacion",
            "umbral_minimo",
            "umbral_ambar",
            "tope_item",
            "tope_total",
            "tope_felicitaciones",
            "tope_reclamos",
            "valor_felicitacion",
            "valor_reclamo",
            "tope_ajuste",
            "estado",
        )


class AreaForm(FormularioCRUD):
    campo_delegacion = "delegacion"
    filas = (("nombre", "grupo"), ("cargo", "responsable"), ("delegacion", "estado"))

    class Meta:
        model = Area
        fields = ("nombre", "grupo", "cargo", "responsable", "delegacion", "estado")


class IndicadorForm(FormularioCRUD):
    filas = (
        ("nombre", "cargo"),
        ("grupo", "unidad"),
        ("tipo_calculo", "estado"),
        ("requiere_evidencia",),
    )

    class Meta:
        model = Indicador
        fields = (
            "nombre",
            "grupo",
            "unidad",
            "cargo",
            "tipo_calculo",
            "requiere_evidencia",
            "estado",
        )


class MetaIndicadorForm(FormularioCRUD):
    filas = (
        ("periodo", "area"),
        ("indicador", "funcionario"),
        ("ponderador", "meta"),
        ("vigente_desde",),
    )

    class Meta:
        model = MetaIndicador
        fields = (
            "periodo",
            "area",
            "indicador",
            "ponderador",
            "meta",
            "funcionario",
            "vigente_desde",
        )

    def clean(self):
        datos = super().clean()
        # Un funcionario asignado debe pertenecer a la delegación del área: la
        # meta se reparte entre la gente del mismo territorio.
        area = datos.get("area")
        funcionario = datos.get("funcionario")
        if area and area.delegacion_id and funcionario:
            autorizadas = set(
                funcionario.delegaciones_autorizadas.values_list("pk", flat=True)
            )
            if funcionario.delegacion_id:
                autorizadas.add(funcionario.delegacion_id)
            if area.delegacion_id not in autorizadas:
                raise ValidationError(
                    {"funcionario": "El funcionario no pertenece a la delegación del área."}
                )
        return datos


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
                raise ValidationError(
                    "Otro usuario modificó este registro; vuelve a abrirlo."
                )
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
    tipo = forms.CharField(
        label="Tipo de evidencia", required=False, max_length=40
    )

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
        prueba = Evidencia(
            archivo=archivo, vinculo=vinculo or "", compromiso=self.compromiso
        )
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
        # El período fija cuántos reclamos y felicitaciones cuentan: el alta se
        # bloquea al llegar al tope, no solo se descuenta en el tablero.
        existentes = AjusteConducta.objects.filter(
            area=area, periodo=periodo, tipo=tipo
        ).exclude(pk=self.instance.pk)
        tope = (
            periodo.tope_reclamos if tipo == "reclamo" else periodo.tope_felicitaciones
        )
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
        # La evidencia admite archivo *o* vínculo (RN-010); se exige al menos uno
        # en la validación del modelo, no el archivo a la fuerza.
        self.fields["archivo"].required = False


class ValidacionForm(FormularioCRUD):
    filas = (("evidencia", "decision"), ("observacion",))

    class Meta:
        model = Validacion
        fields = ("evidencia", "decision", "observacion")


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
