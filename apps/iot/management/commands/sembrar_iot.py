"""Siembra un departamento demo con su administrador y sensores.

Sirve para probar la app y el NodeMCU sin entrar al Admin. Es idempotente: se
puede correr varias veces con el mismo correo.
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from apps.iot.models import Departamento, Residente, Sensor


class Command(BaseCommand):
    help = "Crea un departamento demo, lo asigna a un usuario y registra sensores."

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            required=True,
            help="Cuenta existente que quedará como administradora del departamento.",
        )
        parser.add_argument("--numero", default="101")
        parser.add_argument("--torre", default="A")
        parser.add_argument("--condominio", default="Condominio Demo")
        parser.add_argument(
            "--sensor",
            action="append",
            default=[],
            help="UID/MAC a registrar. Se puede repetir. Por defecto: DEMO-0001.",
        )

    def handle(self, *args, **opciones):
        usuario = (
            get_user_model()
            .vigentes()
            .filter(email__iexact=opciones["email"].strip().lower())
            .first()
        )
        if usuario is None:
            raise CommandError(
                f"No existe una cuenta con el correo {opciones['email']}."
            )

        departamento, _ = Departamento.objects.get_or_create(
            numero=opciones["numero"],
            torre=opciones["torre"],
            condominio=opciones["condominio"],
        )
        Residente.objects.update_or_create(
            usuario=usuario,
            defaults={
                "departamento": departamento,
                "es_administrador": True,
                "activo": True,
            },
        )

        codigos = opciones["sensor"] or ["DEMO-0001"]
        for codigo in codigos:
            Sensor.objects.get_or_create(
                codigo_sensor=codigo.strip().upper(),
                defaults={
                    "departamento": departamento,
                    "usuario": usuario,
                    "tipo": Sensor.TARJETA,
                    "estado": Sensor.ACTIVO,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"{departamento} · administrador {usuario.email} · "
                f"{len(codigos)} sensor(es) listos."
            )
        )
