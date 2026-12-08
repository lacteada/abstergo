from django.db import migrations, models


def quitar_duplicadas(apps, schema_editor):
    """Deja una sola meta general (sin funcionario) por área e indicador.

    En MariaDB y SQLite el índice único no cubre los NULL, así que antes de
    crearlo se descartan las metas generales repetidas; se conserva la de menor
    pk.
    """
    MetaIndicador = apps.get_model('sgr', 'MetaIndicador')
    grupos = {}
    for meta in MetaIndicador.objects.filter(funcionario__isnull=True).order_by('pk'):
        clave = (meta.periodo_id, meta.area_id, meta.indicador_id)
        if clave in grupos:
            meta.delete()
        else:
            grupos[clave] = meta.pk


def _indice_existe(cursor, motor, nombre):
    if motor == "mysql":
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.statistics "
            "WHERE table_schema = DATABASE() AND table_name = 'sgr_metaindicador' "
            "AND index_name = %s",
            [nombre],
        )
        return cursor.fetchone()[0] > 0
    cursor.execute(
        "SELECT COUNT(*) FROM sqlite_master "
        "WHERE type = 'index' AND tbl_name = 'sgr_metaindicador' AND name = %s",
        [nombre],
    )
    return cursor.fetchone()[0] > 0


def cambiar_indice(apps, schema_editor):
    """Deja una sola unicidad portable sobre (período, área, indicador, funcionario).

    Se hace con SQL explícito y guardado por existencia porque MariaDB no
    soporta los constraints condicionales, y porque la migración anterior ya se
    aplicó en producción: allí el índice viejo no existe y acá los índices
    parciales pueden o no estar. Las guardas dejan la base en el mismo estado
    venga como venga.
    """
    conexion = schema_editor.connection
    motor = conexion.vendor
    columnas = "periodo_id, area_id, indicador_id, funcionario_id"
    nuevo = "meta_por_area_indicador_funcionario"
    with conexion.cursor() as cursor:
        for viejo in (
            "meta_por_area_indicador",
            "meta_general_por_area_indicador",
            "meta_por_funcionario",
        ):
            if not _indice_existe(cursor, motor, viejo):
                continue
            if motor == "mysql":
                cursor.execute(f"ALTER TABLE sgr_metaindicador DROP INDEX {viejo}")
            else:
                cursor.execute(f"DROP INDEX {viejo}")
        if _indice_existe(cursor, motor, nuevo):
            return
        if motor == "mysql":
            cursor.execute(
                "ALTER TABLE sgr_metaindicador ADD CONSTRAINT "
                f"{nuevo} UNIQUE ({columnas})"
            )
        else:
            cursor.execute(
                f"CREATE UNIQUE INDEX {nuevo} ON sgr_metaindicador ({columnas})"
            )


class Migration(migrations.Migration):

    dependencies = [
        ('sgr', '0011_remove_metaindicador_meta_por_area_indicador_and_more'),
    ]

    # En SQLite el cambio de índice no puede ir dentro de una transacción.
    atomic = False

    operations = [
        migrations.RunPython(quitar_duplicadas, migrations.RunPython.noop),
        migrations.SeparateDatabaseAndState(
            # El cambio real de índice lo hace `cambiar_indice`; acá solo se
            # mueve el estado del modelo para que coincida con la base.
            database_operations=[
                migrations.RunPython(cambiar_indice, migrations.RunPython.noop),
            ],
            state_operations=[
                migrations.RemoveConstraint(
                    model_name='metaindicador',
                    name='meta_general_por_area_indicador',
                ),
                migrations.RemoveConstraint(
                    model_name='metaindicador',
                    name='meta_por_funcionario',
                ),
                migrations.AddConstraint(
                    model_name='metaindicador',
                    constraint=models.UniqueConstraint(
                        fields=['periodo', 'area', 'indicador', 'funcionario'],
                        name='meta_por_area_indicador_funcionario',
                    ),
                ),
            ],
        ),
    ]
