"""Formularios de configuración de la matriz SGR."""

from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError

from apps.common.forms import FormularioCRUD
from apps.sgr.models import Area, Indicador, MetaIndicador, Periodo


class PonderadorPorcentaje(forms.DecimalField):
    """Se escribe 25 para 25 % y en la base queda 0,25."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_digits", 6)
        kwargs.setdefault("decimal_places", 3)
        super().__init__(*args, **kwargs)

    def to_python(self, value):
        valor = super().to_python(value)
        if valor is None:
            return valor
        if valor < 0 or valor > 100:
            raise ValidationError("El ponderador debe estar entre 0 y 100 %.")
        return (valor / 100).quantize(Decimal("0.001"))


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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dias"].disabled = True
        self.fields["dias"].required = False
        self.fields["dias"].help_text = "Se calcula con la fecha de inicio y de término."

    def clean(self):
        datos = super().clean()
        inicio = datos.get("inicio")
        termino = datos.get("termino")
        if inicio and termino:
            datos["dias"] = (termino - inicio).days + 1
        return datos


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
    ponderador = PonderadorPorcentaje(
        label="Ponderador (%)",
        help_text="Escribe 25 para 25 %. La suma del área debe dar 100 %.",
    )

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["ponderador"] = (self.instance.ponderador * 100).normalize()

    def clean(self):
        datos = super().clean()
        area = datos.get("area")
        funcionario = datos.get("funcionario")
        if area and area.delegacion_id and funcionario:
            autorizadas = set(funcionario.delegaciones_autorizadas.values_list("pk", flat=True))
            if funcionario.delegacion_id:
                autorizadas.add(funcionario.delegacion_id)
            if area.delegacion_id not in autorizadas:
                raise ValidationError(
                    {"funcionario": "El funcionario no pertenece a la delegación del área."}
                )
        periodo = datos.get("periodo") or getattr(self.instance, "periodo", None)
        ponderador = datos.get("ponderador")
        if periodo and area and ponderador is not None:
            otras = MetaIndicador.objects.filter(periodo=periodo, area=area)
            if self.instance.pk:
                otras = otras.exclude(pk=self.instance.pk)
            total = sum(otras.values_list("ponderador", flat=True), Decimal("0")) + ponderador
            if total > Decimal("1.0005"):
                raise ValidationError(
                    {
                        "ponderador": (
                            "La suma de ponderadores del área no puede superar "
                            f"100 % (quedaría {total * 100:.1f} %)."
                        )
                    }
                )
        return datos
