"""Conserva el −0,30 histórico de Apoyo Administrativo como dato configurable.

Antes vivía fijo en `validaciones.VALORES_RECLAMO_POR_CARGO`. Ahora el cargo
declara su propio valor de reclamo (RN-011); esta migración traslada el dato
para que el comportamiento no cambie al desplegar.
"""

from decimal import Decimal

from django.db import migrations


def aplicar(apps, schema_editor):
    Cargo = apps.get_model("organizacion", "Cargo")
    Cargo.objects.filter(codigo="apoyo-administrativo").update(
        valor_reclamo=Decimal("-0.30")
    )


def revertir(apps, schema_editor):
    Cargo = apps.get_model("organizacion", "Cargo")
    Cargo.objects.filter(codigo="apoyo-administrativo").update(valor_reclamo=None)


class Migration(migrations.Migration):
    dependencies = [
        ("organizacion", "0008_cargo_valor_reclamo"),
    ]

    operations = [migrations.RunPython(aplicar, revertir)]
