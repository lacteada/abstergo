"""Gestión web de los derechos del titular fuera del Admin (RNF-009)."""

from apps.common.vistas_base import (
    AltaBase,
    ConsultaBase,
    EdicionBase,
    ListadoBase,
)
from apps.cumplimiento.forms import ConsentimientoForm, SolicitudTitularForm
from apps.cumplimiento.models import Consentimiento, SolicitudTitular


class _Solicitudes:
    model = SolicitudTitular
    form_class = SolicitudTitularForm
    titulo = "Solicitudes del titular"
    seccion = "cumplimiento_solicitudes"
    url_listado = "cumplimiento:solicitudes"


class SolicitudesListado(_Solicitudes, ListadoBase):
    template_name = "cumplimiento/solicitudes_lista.html"
    etiqueta_nueva = "Nueva solicitud"
    # RNF-009: la lectura de datos del titular deja rastro.
    auditar_lectura = True
    busqueda = ("vecino__nombre", "vecino__rut", "detalle")
    relacionadas = ("vecino", "respondido_por")
    exportar_nombre = "solicitudes_titular"
    exportar_columnas = (
        ("Vecino", "vecino.nombre"),
        ("Tipo", "get_tipo_display"),
        ("Estado", "get_estado_display"),
        ("Solicitud", "fecha_solicitud"),
        ("Límite", "fecha_limite"),
        ("Respuesta", "fecha_respuesta"),
    )
    url_nueva = "cumplimiento:solicitudes_nueva"


class SolicitudesAlta(_Solicitudes, AltaBase):
    titulo = "Nueva solicitud"


class SolicitudesEdicion(_Solicitudes, EdicionBase):
    titulo = "Editar solicitud"


class SolicitudesConsulta(_Solicitudes, ConsultaBase):
    consulta_campos = (
        ("Vecino", "vecino.nombre"),
        ("Tipo", "get_tipo_display"),
        ("Estado", "get_estado_display"),
        ("Fecha de solicitud", "fecha_solicitud"),
        ("Fecha límite", "fecha_limite"),
        ("Fecha de respuesta", "fecha_respuesta"),
        ("Detalle", "detalle"),
        ("Respondido por", "respondido_por.get_full_name"),
    )


class _Consentimientos:
    model = Consentimiento
    form_class = ConsentimientoForm
    titulo = "Consentimientos"
    seccion = "cumplimiento_consentimientos"
    url_listado = "cumplimiento:consentimientos"


class ConsentimientosListado(_Consentimientos, ListadoBase):
    template_name = "cumplimiento/consentimientos_lista.html"
    etiqueta_nueva = "Nuevo consentimiento"
    auditar_lectura = True
    busqueda = ("vecino__nombre", "vecino__rut", "actividad__nombre")
    relacionadas = ("vecino", "actividad")
    exportar_nombre = "consentimientos"
    exportar_columnas = (
        ("Vecino", "vecino.nombre"),
        ("Actividad", "actividad.nombre"),
        ("Otorgado", "otorgado"),
        ("Revocado", "revocado"),
        ("Fecha", "fecha"),
        ("Versión de la política", "version_politica"),
    )
    url_nueva = "cumplimiento:consentimientos_nueva"


class ConsentimientosAlta(_Consentimientos, AltaBase):
    titulo = "Nuevo consentimiento"


class ConsentimientosEdicion(_Consentimientos, EdicionBase):
    titulo = "Editar consentimiento"


class ConsentimientosConsulta(_Consentimientos, ConsultaBase):
    consulta_campos = (
        ("Vecino", "vecino.nombre"),
        ("Actividad", "actividad.nombre"),
        ("Otorgado", "otorgado"),
        ("Revocado", "revocado"),
        ("Fecha", "fecha"),
        ("Versión de la política", "version_politica"),
    )
