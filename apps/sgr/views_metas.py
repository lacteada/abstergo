"""Vista de la matriz por cargo y por funcionario."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.views.generic import TemplateView

from apps.common import delegaciones as contexto_delegacion
from apps.common import periodo as contexto_periodo
from apps.common.permisos import ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO, codigo_de
from apps.common.vistas_base import PermisoRequeridoMixin
from apps.sgr import informes, servicios
from apps.sgr.models import MetaIndicador, Periodo, RegistroGestion


class MetasPorCargo(LoginRequiredMixin, PermisoRequeridoMixin, TemplateView):
    """La matriz del cliente: pestañas por cargo y por funcionario."""

    template_name = "sgr/metas_por_cargo.html"
    model = RegistroGestion
    titulo = "Metas por cargo"
    seccion = "sgr_metas_cargo"
    url_listado = "sgr:metas_por_cargo"

    def get(self, request, *args, **kwargs):
        if request.GET.get("exportar"):
            contexto = self.get_context_data(**kwargs)
            if contexto.get("periodo") and contexto.get("area_actual") and contexto.get("matriz"):
                return informes.exportar_excel(
                    contexto["periodo"],
                    contexto["area_actual"],
                    contexto["matriz"],
                )
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        if codigo_de(self.request.user) not in {
            ADMIN,
            COORDINADOR,
            DELEGADO,
            FUNCIONARIO,
        }:
            raise PermissionDenied("Tu rol no consulta metas por cargo.")
        contexto = super().get_context_data(**kwargs)
        elegido = self.request.GET.get("periodo")
        periodo = (
            servicios.periodo_activo(elegido) if elegido else contexto_periodo.activa(self.request)
        )
        delegacion = contexto_delegacion.activa(self.request)
        cargos = informes.cargos_con_areas(periodo, delegacion) if periodo else []
        usuario = self.request.user
        propias = set()
        if periodo and codigo_de(usuario) == FUNCIONARIO:
            propias = set(
                MetaIndicador.objects.filter(periodo=periodo, funcionario=usuario).values_list(
                    "area_id", flat=True
                )
            )
            for cargo in cargos:
                cargo["areas"] = [
                    area
                    for area in cargo["areas"]
                    if area.responsable_id == usuario.id or area.pk in propias
                ]
            cargos = [cargo for cargo in cargos if cargo["areas"]]
        cargo_sel = self.request.GET.get("cargo")
        cargo_actual = next((c for c in cargos if c["cargo"] == cargo_sel), None)
        if cargo_actual is None and cargos:
            cargo_actual = cargos[0]
        areas = cargo_actual["areas"] if cargo_actual else []
        area_sel = self.request.GET.get("area")
        area_actual = next((area for area in areas if str(area.pk) == str(area_sel)), None)
        if area_actual is None and areas:
            area_actual = areas[0]
        matriz = informes.matriz_area(periodo, area_actual) if periodo and area_actual else None
        resumen_del = informes.resumen_delegacion(periodo, delegacion) if periodo else []
        if codigo_de(usuario) == FUNCIONARIO:
            resumen_del = [
                fila
                for fila in resumen_del
                if fila["area"].responsable_id == usuario.id or fila["area"].pk in propias
            ]
        resumen_tubo = informes.resumen_tubo(delegacion) if periodo else []
        contexto.update(
            titulo=self.titulo,
            seccion=self.seccion,
            url_listado=self.url_listado,
            periodo=periodo,
            periodos=Periodo.objects.all(),
            delegacion=delegacion,
            cargos=cargos,
            cargo_actual=cargo_actual,
            areas=areas,
            area_actual=area_actual,
            matriz=matriz,
            resumen_delegacion=resumen_del,
            resumen_tubo=resumen_tubo,
        )
        return contexto
