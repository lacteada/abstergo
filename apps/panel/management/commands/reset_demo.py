"""Deja la base lista para la demo: los usuarios debug y sin movimientos.

Borra atenciones, compromisos, actividades, evidencias, validaciones y
comentarios. Conserva los datos base: vecinos, delegaciones, territorios,
áreas, indicadores, metas, períodos y cartas.

Los usuarios que no empiezan con `debug.` se borran de verdad. Antes se
sueltan las referencias `PROTECT` que los apuntan, porque si no el borrado
falla a mitad de camino.

Sin `--confirmar` solo informa lo que haría.
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from apps.atenciones.models import Atencion
from apps.casos.models import CasoSocial, Llamada
from apps.cuentas.models import Usuario
from apps.cumplimiento.models import ActividadTratamiento, SolicitudTitular
from apps.organizacion.models import Delegacion
from apps.sgr.models import (
    Area,
    Ausencia,
    Comentario,
    Evidencia,
    MetaIndicador,
    Periodo,
    RegistroGestion,
    Validacion,
)
from apps.tubo.models import Carta, HistorialEstado, TareaTubo

# Orden obligatorio: cada modelo se borra antes que aquel al que protege.
BORRADO = [
    ("validaciones", Validacion),
    ("comentarios", Comentario),
    ("evidencias", Evidencia),
    ("historial del tubo", HistorialEstado),
    ("actividades SGR", RegistroGestion),
    ("compromisos", TareaTubo),
    ("llamadas", Llamada),
    ("atenciones", Atencion),
]

# Referencias `PROTECT` a usuarios que sobreviven al reinicio: se sueltan.
SUELTA = [
    (CasoSocial, "responsable"),
    (Delegacion, "responsable"),
    (Area, "responsable"),
    (MetaIndicador, "funcionario"),
    (Ausencia, "registrada_por"),
    (Periodo, "reabierto_por"),
    (Carta, "encargado"),
    (ActividadTratamiento, "responsable"),
    (SolicitudTitular, "respondido_por"),
]


class Command(BaseCommand):
    help = "Reinicia atenciones y compromisos y deja solo los usuarios debug."

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirmar",
            action="store_true",
            help="Ejecuta el borrado. Sin esto solo muestra el plan.",
        )
        parser.add_argument(
            "--conservar",
            default="debug.",
            help="Prefijos de correo a conservar, separados por coma (por omisión: debug.).",
        )
        parser.add_argument(
            "--forzar",
            action="store_true",
            help="Permite seguir aunque ningún usuario conservado sea superusuario.",
        )

    def handle(self, *args, **opciones):
        prefijos = [p.strip() for p in opciones["conservar"].split(",") if p.strip()]
        if not prefijos:
            raise CommandError("--conservar necesita al menos un prefijo.")
        filtro = Q()
        for prefijo in prefijos:
            filtro |= Q(email__startswith=prefijo)
        conservar = sorted(Usuario.objects.filter(filtro).values_list("email", flat=True))
        a_borrar = Usuario.objects.exclude(filtro)
        if not conservar:
            raise CommandError(f"No hay usuarios con los prefijos {prefijos!r}. No borro nada.")
        if not Usuario.objects.filter(filtro, is_superuser=True).exists() and not opciones[
            "forzar"
        ]:
            raise CommandError(
                "Ningún usuario conservado es superusuario: quedarías sin /admin/. "
                "Usa --forzar si es lo que quieres."
            )

        self.stdout.write(f"Se conservan {len(conservar)}:")
        for correo in conservar:
            self.stdout.write(f"  {correo}")
        self.stdout.write(f"Se borran {a_borrar.count()} usuarios fuera de {prefijos!r}:")
        for correo in sorted(a_borrar.values_list("email", flat=True)):
            self.stdout.write(f"  - {correo}")

        self.stdout.write("\nMovimientos que se borran:")
        for etiqueta, modelo in BORRADO:
            self.stdout.write(f"  {etiqueta:22} {modelo.todos.count():5}")

        if not opciones["confirmar"]:
            self.stdout.write(
                self.style.WARNING("\nSimulación: no se borró nada. Agrega --confirmar.")
            )
            return

        with transaction.atomic():
            self._borrar_archivos()
            for etiqueta, modelo in BORRADO:
                cantidad = modelo.todos.all().delete()[0]
                self.stdout.write(f"  {etiqueta:22} {cantidad:5} borrados")

            for modelo, campo in SUELTA:
                cantidad = modelo.todos.filter(**{f"{campo}__in": a_borrar}).update(
                    **{campo: None}
                )
                if cantidad:
                    self.stdout.write(
                        f"  {modelo._meta.verbose_name}: {campo} liberado en {cantidad}"
                    )

            _, detalle = a_borrar.delete()
            usuarios = detalle.get("cuentas.Usuario", 0)
            self.stdout.write(self.style.SUCCESS(f"usuarios borrados: {usuarios}"))

        self.stdout.write(self.style.SUCCESS("RESET OK"))

    def _borrar_archivos(self):
        """Los archivos de evidencia no se van con la fila: se borran aparte."""
        for evidencia in Evidencia.todos.exclude(archivo__isnull=True).exclude(archivo=""):
            try:
                evidencia.archivo.delete(save=False)
            except OSError:
                pass
