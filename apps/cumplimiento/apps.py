from django.apps import AppConfig


class CumplimientoConfig(AppConfig):
    name = 'apps.cumplimiento'
    verbose_name = 'Cumplimiento'

    def ready(self):
        from apps.cumplimiento import senales

        senales.conectar()
