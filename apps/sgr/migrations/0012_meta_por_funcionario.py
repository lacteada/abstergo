from django.db import migrations, models


def quitar_duplicadas(apps, schema_editor):
    """Deja una sola meta general (sin funcionario) por área e indicador.

    En MariaDB el índice único no cubre los NULL, así que antes de crearlo se
    descartan las metas generales repetidas; se conserva la de menor pk.
    """
    MetaIndicador = apps.get_model('sgr', 'MetaIndicador')
    grupos = {}
    for meta in MetaIndicador.objects.filter(funcionario__isnull=True).order_by('pk'):
        clave = (meta.periodo_id, meta.area_id, meta.indicador_id)
        if clave in grupos:
            meta.delete()
        else:
            grupos[clave] = meta.pk


class Migration(migrations.Migration):

    dependencies = [
        ('sgr', '0011_remove_metaindicador_meta_por_area_indicador_and_more'),
    ]

    operations = [
        migrations.RunPython(quitar_duplicadas, migrations.RunPython.noop),
        migrations.RemoveConstraint(
            model_name='metaindicador',
            name='meta_por_area_indicador',
        ),
        migrations.AddConstraint(
            model_name='metaindicador',
            constraint=models.UniqueConstraint(
                fields=['periodo', 'area', 'indicador', 'funcionario'],
                name='meta_por_area_indicador_funcionario',
            ),
        ),
    ]
