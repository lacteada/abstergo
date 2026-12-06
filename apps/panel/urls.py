from django.urls import path

from apps.panel import views

app_name = "panel"

urlpatterns = [
    path("", views.Inicio.as_view(), name="inicio"),
    path("tablero/", views.DelegacionDashboard.as_view(), name="delegacion"),
    path("periodo/", views.ConsolaPeriodo.as_view(), name="periodo"),
    path("mi-ficha/", views.FichaFuncionario.as_view(), name="funcionario"),
    path("contexto/delegacion/", views.CambiarDelegacion.as_view(), name="cambiar_delegacion"),
    path("contexto/periodo/", views.CambiarPeriodo.as_view(), name="cambiar_periodo"),
]
