from django.apps import AppConfig


class IotConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.iot"
    verbose_name = "Control de acceso IoT"

    def ready(self):
        # Importar acá conecta las señales que bloquean los sensores al dar de
        # baja a su usuario.
        from apps.iot import signals  # noqa: F401
