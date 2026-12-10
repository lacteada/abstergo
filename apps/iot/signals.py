"""Regla IoT: un usuario que deja el sistema deja sus tarjetas bloqueadas.

Se cubren las dos bajas del proyecto: la lógica (marca `eliminado`) y el
borrado físico desde el Admin, que anula el dueño del sensor pero conserva la
fila para el historial.
"""

from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver

from apps.cuentas.models import Usuario
from apps.iot.services import bloquear_sensores_de


@receiver(post_save, sender=Usuario)
def bloquear_al_dar_de_baja(sender, instance, **kwargs):
    if instance.eliminado is not None:
        bloquear_sensores_de(instance)


@receiver(pre_delete, sender=Usuario)
def bloquear_al_borrar(sender, instance, **kwargs):
    bloquear_sensores_de(instance)
