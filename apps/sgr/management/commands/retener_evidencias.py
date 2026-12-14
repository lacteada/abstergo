"""Purga las evidencias vencidas (RNF-017).

Uso:
    python manage.py retener_evidencias            # aplica la retención
    python manage.py retener_evidencias --dias 90  # cambia el plazo
    python manage.py retener_evidencias --simular  # solo informa

El borrado es físico: elimina el archivo del almacenamiento y la fila, y deja
un registro en la bitácora. Las evidencias se conservan por
`RETENCION_EVIDENCIA_DIAS` días desde su fecha.
"""

from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.cumplimiento.models import RegistroAuditoria
from apps.sgr.models import Evidencia


class Command(BaseCommand):
    help = "Elimina las evidencias que superan el plazo de retención."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dias",
            type=int,
            default=None,
            help="Días de retención; por omisión, RETENCION_EVIDENCIA_DIAS.",
        )
        parser.add_argument(
            "--simular",
            action="store_true",
            help="Muestra qué se borraría sin tocar archivos ni filas.",
        )

    def handle(self, *args, **options):
        dias = options["dias"] or settings.RETENCION_EVIDENCIA_DIAS
        limite = timezone.now() - timedelta(days=dias)
        evidencias = Evidencia.todos.filter(fecha__lt=limite)
        total = evidencias.count()
        if options["simular"]:
            self.stdout.write(
                f"Se purgarían {total} evidencias anteriores a {limite:%d-%m-%Y}."
            )
            return
        borradas = 0
        for evidencia in evidencias.iterator():
            if evidencia.archivo:
                evidencia.archivo.delete(save=False)
            RegistroAuditoria.objects.create(
                accion=RegistroAuditoria.ELIMINAR,
                tabla=evidencia._meta.label,
                objeto_id=str(evidencia.pk),
                detalle=f"Retención: {dias} días.",
            )
            evidencia.delete()
            borradas += 1
        self.stdout.write(
            f"Purgadas {borradas} evidencias anteriores a {limite:%d-%m-%Y}."
        )
