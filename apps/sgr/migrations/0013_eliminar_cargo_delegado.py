from django.db import migrations


def eliminar_cargo_delegado(apps, schema_editor):
    """El delegado es un rol, no un cargo: limpia la referencia heredada."""
    Cargo = apps.get_model("organizacion", "Cargo")
    Usuario = apps.get_model("cuentas", "Usuario")
    Area = apps.get_model("sgr", "Area")
    Indicador = apps.get_model("sgr", "Indicador")

    cargo = Cargo.objects.filter(codigo="delegado").first()
    if cargo is None:
        return

    Usuario.objects.filter(cargo=cargo).update(cargo=None)
    Indicador.objects.filter(cargo=cargo).update(cargo=None)
    Area.objects.filter(cargo=cargo).update(cargo=None, estado="inactivo")
    cargo.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("sgr", "0012_meta_por_funcionario"),
        ("organizacion", "0007_territorio"),
        ("cuentas", "0007_usuario_cargo"),
    ]

    operations = [
        migrations.RunPython(eliminar_cargo_delegado, migrations.RunPython.noop),
    ]
