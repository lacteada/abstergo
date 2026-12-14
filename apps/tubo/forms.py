from django import forms
from django.core.exceptions import ValidationError

from apps.common.forms import FormularioCRUD, describir_campos, marcar_errores
from apps.common.lenguaje import ETIQUETAS_CARTA_CAMPOS, ETIQUETAS_TUBO_CAMPOS
from apps.common.permisos import FUNCIONARIO, codigo_de
from apps.sgr.models import Evidencia
from apps.sgr.validaciones import falta_evidencia_cierre
from apps.tubo.models import Carta, TareaTubo


class TareaTuboForm(FormularioCRUD):
    campo_delegacion = "delegacion"
    filas = (
        ("titulo", "tipo"),
        ("descripcion",),
        ("delegacion", "territorio"),
        ("responsable", "apoyo"),
        ("solicitante", "vecino"),
        ("atencion",),
        ("meta_indicador",),
        ("fecha_compromiso", "avance"),
        ("estado",),
    )

    # Concurrencia optimista (RF-034/RNF-003).
    version = forms.IntegerField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = TareaTubo
        fields = (
            "titulo",
            "descripcion",
            "estado",
            "delegacion",
            "territorio",
            "tipo",
            "solicitante",
            "responsable",
            "apoyo",
            "vecino",
            "atencion",
            "meta_indicador",
            "avance",
            "fecha_compromiso",
            "orden",
            "version",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # El orden lo administra el tablero (kanban), no la persona.
        self.fields["orden"].widget = forms.HiddenInput()
        if self.instance.pk:
            self.fields["version"].initial = self.instance.version
        for campo, etiqueta in ETIQUETAS_TUBO_CAMPOS.items():
            if campo in self.fields:
                self.fields[campo].label = etiqueta
        # Reasignar es atribución de la delegación: al editar, el funcionario
        # mantiene su propio compromiso y no puede moverlo a otra persona.
        if (
            self.request
            and self.instance.pk
            and codigo_de(self.request.user) == FUNCIONARIO
        ):
            self.fields["responsable"].disabled = True

    def clean(self):
        datos = super().clean()
        if self.instance.pk and datos.get("version") is not None:
            if datos["version"] != self.instance.version:
                raise ValidationError(
                    "Otro usuario modificó este compromiso; vuelve a abrirlo."
                )
        return datos


class CierreForm(forms.Form):
    """Cerrar un compromiso: adjuntar su evidencia y pasarlo a «por verificar».

    Es el único punto donde la evidencia es obligatoria. El archivo, si viene,
    pasa por las reglas de `Evidencia.clean()` (formato y tamaño).
    """

    archivo = forms.FileField(
        label="Evidencia (archivo)",
        required=False,
        help_text=(
            "Imagen, PDF, Word, Excel, PowerPoint, texto, video o audio, "
            "hasta 25 MB. Desde el móvil puedes tomar la foto."
        ),
    )
    vinculo = forms.URLField(
        label="Evidencia (vínculo)",
        required=False,
        help_text="Alternativa al archivo: enlace a la evidencia.",
    )
    tipo = forms.CharField(label="Tipo de evidencia", required=False, max_length=40)
    observacion = forms.CharField(
        label="Nota del cierre (opcional)",
        required=False,
        max_length=200,
        widget=forms.Textarea(attrs={"rows": 2}),
    )

    def __init__(self, *args, compromiso=None, **kwargs):
        self.compromiso = compromiso
        super().__init__(*args, **kwargs)
        describir_campos(self)

    def add_error(self, field, error):
        """Marca los campos con error y los asocia a su mensaje (RNF-010)."""
        super().add_error(field, error)
        marcar_errores(self, field, error)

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


class VerificacionForm(forms.Form):
    """Decisión del verificador sobre la evidencia del cierre."""

    decision = forms.ChoiceField(
        label="Decisión",
        choices=(
            ("aprobada", "Aprobar y dar por realizado"),
            ("correccion", "Pedir corrección"),
            ("rechazada", "Rechazar"),
        ),
    )
    observacion = forms.CharField(
        label="Observación",
        required=False,
        widget=forms.Textarea(attrs={"rows": 2}),
    )


class CartaForm(FormularioCRUD):
    campo_delegacion = "delegacion"
    filas = (
        ("asunto", "tipo"),
        ("correlativo", "destinatario"),
        ("remitente", "contacto"),
        ("fecha", "encargado"),
        ("delegacion", "estado"),
        ("observacion",),
    )

    class Meta:
        model = Carta
        fields = (
            "asunto",
            "tipo",
            "correlativo",
            "destinatario",
            "remitente",
            "contacto",
            "fecha",
            "encargado",
            "delegacion",
            "estado",
            "observacion",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo, etiqueta in ETIQUETAS_CARTA_CAMPOS.items():
            if campo in self.fields:
                self.fields[campo].label = etiqueta
