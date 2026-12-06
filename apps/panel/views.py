from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import TemplateView

from apps.common import periodo
from apps.common.delegaciones import CLAVE_SESION, autorizadas
from apps.common.permisos import ADMIN, COORDINADOR, FUNCIONARIO, codigo_de, puede
from apps.panel import dashboards
from apps.panel.servicios import (
    acciones_del_rol,
    mantenedores_del_rol,
    resumen_visual,
    tarjetas,
    titulo_panel,
)


class Inicio(LoginRequiredMixin, TemplateView):
    template_name = "inicio.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        usuario = self.request.user
        acciones = acciones_del_rol(usuario)
        contexto["seccion"] = "inicio"
        contexto["codigo_rol"] = codigo_de(usuario)
        contexto["titulo_panel"] = titulo_panel(usuario)
        contexto["principal"] = next(
            (accion for accion in acciones if accion["destacada"]), None
        )
        contexto["secundarias"] = [
            accion for accion in acciones if not accion["destacada"]
        ]
        contexto["tarjetas"] = tarjetas(self.request)
        contexto["mantenedores"] = mantenedores_del_rol(usuario)
        contexto.update(resumen_visual(self.request))
        # La guía se abre sola la primera vez; también se puede volver a pedir
        # con ?guia=1 (por ejemplo, desde el perfil).
        contexto["mostrar_guia"] = (not usuario.guia_vista) or (
            self.request.GET.get("guia") == "1"
        )
        return contexto


class CambiarDelegacion(LoginRequiredMixin, View):
    """Fija la delegación activa de la sesión, validada en el servidor.

    Solo acepta una delegación autorizada; cualquier otra deja el contexto como
    estaba. Sin valor, vuelve al alcance global. Después regresa a la página
    desde la que se pidió, para que listados y filtros se actualicen.
    """

    def post(self, request):
        valor = request.POST.get("delegacion", "")
        if not valor:
            request.session.pop(CLAVE_SESION, None)
        elif autorizadas(request.user).filter(pk=valor).exists():
            request.session[CLAVE_SESION] = int(valor)
        return redirect(self._destino(request))

    @staticmethod
    def _destino(request):
        siguiente = request.POST.get("siguiente") or ""
        if url_has_allowed_host_and_scheme(
            siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        ):
            return siguiente
        return "panel:inicio"


class CambiarPeriodo(LoginRequiredMixin, View):
    """Fija el período activo de la sesión y regresa a la página de origen.

    Igual que la delegación activa: es una elección de contexto, no un dato del
    registro, así que no se acota a ningún territorio.
    """

    def post(self, request):
        periodo.cambiar(request, request.POST.get("periodo", ""))
        return redirect(self._destino(request))

    @staticmethod
    def _destino(request):
        siguiente = request.POST.get("siguiente") or ""
        if url_has_allowed_host_and_scheme(
            siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()
        ):
            return siguiente
        return "panel:inicio"


class DelegacionDashboard(LoginRequiredMixin, TemplateView):
    """El tablero de la delegación, para el delegado y el coordinador."""

    template_name = "panel/delegacion.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        usuario = self.request.user
        codigo = codigo_de(usuario)
        if codigo not in (ADMIN, COORDINADOR, "delegado") and not puede(
            usuario, "tasks"
        ):
            raise Http404("Tu perfil no tiene tablero de delegación.")
        contexto.update(
            titulo="Tablero de la delegación",
            seccion="delegacion_dashboard",
            panel=dashboards.panel_delegacion(self.request),
            periodo=periodo.activa(self.request),
            puede_escribir=puede(usuario, "tasks", escritura=True),
        )
        return contexto


class ConsolaPeriodo(LoginRequiredMixin, TemplateView):
    """La consola de configuración del período: topes, metas y ajustes."""

    template_name = "panel/periodo.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        if not puede(self.request.user, "sgr", escritura=True):
            raise Http404("Tu perfil no configura períodos y metas.")
        elegido = periodo.activa(self.request)
        from apps.sgr.servicios import resumen_periodo

        contexto.update(
            titulo="Configuración del período",
            seccion="periodo_dashboard",
            consola=dashboards.consola_periodo(elegido),
            periodo=elegido,
            periodos=periodo.disponibles(),
            resumen=resumen_periodo(elegido),
        )
        return contexto


class FichaFuncionario(LoginRequiredMixin, TemplateView):
    """La ficha del funcionario: sus metas y su actividad del período."""

    template_name = "panel/funcionario.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        usuario = self.request.user
        if codigo_de(usuario) not in (ADMIN, COORDINADOR, FUNCIONARIO) and not puede(
            usuario, "sgr_records"
        ):
            raise Http404("Tu perfil no tiene ficha de funcionario.")
        contexto.update(
            titulo="Mi ficha",
            seccion="funcionario_dashboard",
            ficha=dashboards.ficha_funcionario(usuario, periodo.activa(self.request)),
            periodo=periodo.activa(self.request),
        )
        return contexto
