from django.urls import path

from apps.cumplimiento import views

app_name = "cumplimiento"

urlpatterns = [
    path(
        "cumplimiento/solicitudes/",
        views.SolicitudesListado.as_view(),
        name="solicitudes",
    ),
    path(
        "cumplimiento/solicitudes/nueva/",
        views.SolicitudesAlta.as_view(),
        name="solicitudes_nueva",
    ),
    path(
        "cumplimiento/solicitudes/<int:pk>/",
        views.SolicitudesConsulta.as_view(),
        name="solicitudes_consultar",
    ),
    path(
        "cumplimiento/solicitudes/<int:pk>/editar/",
        views.SolicitudesEdicion.as_view(),
        name="solicitudes_editar",
    ),
    path(
        "cumplimiento/consentimientos/",
        views.ConsentimientosListado.as_view(),
        name="consentimientos",
    ),
    path(
        "cumplimiento/consentimientos/nueva/",
        views.ConsentimientosAlta.as_view(),
        name="consentimientos_nueva",
    ),
    path(
        "cumplimiento/consentimientos/<int:pk>/",
        views.ConsentimientosConsulta.as_view(),
        name="consentimientos_consultar",
    ),
    path(
        "cumplimiento/consentimientos/<int:pk>/editar/",
        views.ConsentimientosEdicion.as_view(),
        name="consentimientos_editar",
    ),
]
