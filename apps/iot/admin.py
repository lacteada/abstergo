from django.contrib import admin

from apps.common.admin_base import AdminBase
from apps.iot.models import Barrera, Departamento, EventoAcceso, Residente, Sensor


@admin.register(Departamento)
class DepartamentoAdmin(AdminBase):
    list_display = ("referencia", "torre", "numero", "piso", "condominio")
    search_fields = ("numero", "torre", "condominio")


@admin.register(Residente)
class ResidenteAdmin(AdminBase):
    list_display = ("usuario", "departamento", "es_administrador", "activo")
    list_filter = ("es_administrador", "activo", "departamento")
    search_fields = ("usuario__email", "usuario__first_name", "usuario__last_name")


@admin.register(Sensor)
class SensorAdmin(AdminBase):
    list_display = ("referencia", "codigo_sensor", "tipo", "estado", "departamento", "usuario")
    list_filter = ("tipo", "estado", "departamento")
    search_fields = ("codigo_sensor", "usuario__email")


@admin.register(EventoAcceso)
class EventoAccesoAdmin(AdminBase):
    list_display = ("fecha_hora", "tipo_evento", "resultado", "sensor", "departamento", "origen")
    list_filter = ("tipo_evento", "resultado", "origen")
    search_fields = ("sensor__codigo_sensor", "usuario__email")
    readonly_fields = ("fecha_hora",)


@admin.register(Barrera)
class BarreraAdmin(AdminBase):
    list_display = ("departamento", "abierta", "comando", "actualizada")
    list_filter = ("abierta",)
