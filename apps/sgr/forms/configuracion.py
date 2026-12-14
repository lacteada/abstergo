"""Formularios de configuración de la matriz SGR."""

from decimal import Decimal

from django.core.exceptions import ValidationError

from apps.common.forms import FormularioCRUD
from apps.sgr.models import Area, Indicador, MetaIndicador, Periodo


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
                            f"100 % (quedaría {total:.3f})."
                        )
                    }
                )
        return datos
