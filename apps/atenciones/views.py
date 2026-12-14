from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View

from apps.atenciones.forms import AtencionForm
from apps.atenciones.models import Atencion
from apps.casos.models import CasoSocial
from apps.ciudadanos.models import Vecino
from apps.ciudadanos.servicios import buscar_vecinos, vecinos_autorizados
from apps.common.delegaciones import activa
from apps.common.vistas_base import (
    BorradoBase,
    ConsultaBase,
    DesactivarBase,
    EdicionBase,
    ListadoBase,
    PermisoRequeridoMixin,
    ReactivarBase,
)
from apps.cumplimiento.auditoria import registrar


class Listado(ListadoBase):
    model = Atencion
    template_name = "atenciones/atenciones_lista.html"
    titulo = "Atenciones"
    seccion = "atenciones"
    etiqueta_nueva = "Crear Atención"
    busqueda = (
        "referencia",
        "vecino__nombre",
        "vecino__rut",
        "motivo",
        "tipo_atencion__nombre",
    )
    relacionadas = (
        "vecino",
        "tipo_atencion",
        "sub_atencion",
        "delegacion",
        "funcionario",
    )
    url_nueva = "atenciones:crear"
    url_listado = "atenciones:listado"
    auditar_lectura = True
    exportar_nombre = "atenciones"
    exportar_columnas = (
        ("Fecha", lambda a: a.fecha.strftime("%d-%m-%Y %H:%M") if a.fecha else ""),
        ("Vecino", "vecino.nombre"),
        ("RUT", "vecino.rut"),
        ("Tipo", "tipo_atencion.nombre"),
        ("Sub atención", "sub_atencion.nombre"),
        ("Delegación", "delegacion.nombre"),
        ("Funcionario", "funcionario.get_full_name"),
        ("Estado", "get_estado_display"),
        ("Motivo", "motivo"),
    )


class CrearAtencion(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """El flujo del rol Funcionario: buscar al vecino y registrar la atención.

    Un solo campo busca por RUT, nombre o apellido. Si el vecino existe, se
    muestra su historial y el formulario para la nueva atención. Si no existe,
    se ofrece crearlo y, al guardarlo, se vuelve acá con el vecino ya elegido.
    """

    template_name = "atenciones/crear.html"
    model = Atencion

    def _plantilla(self):
        # En el modal se devuelve solo el fragmento del flujo (búsqueda,
        # historial y formulario); sin el encabezado, la página completa.
        if self.request.headers.get("X-Modal") == "1":
            return "modal/crear_atencion.html"
        return self.template_name

    def get(self, request):
        return render(request, self._plantilla(), self._contexto(request))

    def post(self, request):
        vecino = get_object_or_404(vecinos_autorizados(request), pk=request.POST.get("vecino"))
        form = AtencionForm(request.POST, instance=Atencion(vecino=vecino))
        if form.is_valid():
            atencion = form.save(commit=False)
            atencion.funcionario = request.user
            # La delegación sale del contexto autorizado del usuario; si su
            # perfil no tiene una activa, cae al territorio del vecino.
            atencion.delegacion = activa(request) or request.user.delegacion or vecino.territorio
            atencion.save()
            registrar(request, "crear", atencion, "Alta desde Crear Atención")
            messages.success(
                request,
                f"Atención {atencion.referencia} registrada para {vecino.nombre}.",
            )
            # Vuelve al listado filtrado por el código: la atención recién
            # creada queda a la vista, con su siguiente acción al lado.
            return redirect(f"{reverse('atenciones:listado')}?q={atencion.referencia}")
        return render(
            request,
            self._plantilla(),
            self._contexto(request, form=form, vecino=vecino),
        )

    def _contexto(self, request, form=None, vecino=None):
        consulta = request.GET.get("q", "").strip()
        if vecino is None:
            pk = request.GET.get("vecino")
            if pk:
                vecino = vecinos_autorizados(request).filter(pk=pk).first()
        encontrados = Vecino.objects.none()
        if consulta:
            encontrados = buscar_vecinos(consulta, request)
            if vecino is None and encontrados.count() == 1:
                vecino = encontrados.first()
        caso = None
        caso_id = request.GET.get("caso")
        if caso_id:
            caso = get_object_or_404(CasoSocial, pk=caso_id)
            if not vecinos_autorizados(request).filter(pk=caso.vecino_id).exists():
                raise Http404("Caso fuera de tu ámbito.")
            if vecino is None or vecino.pk != caso.vecino_id:
                vecino = caso.vecino
        if vecino is not None:
            registrar(request, "ver", vecino, "Acceso al historial del vecino")
        return {
            "seccion": "atenciones",
            "consulta": consulta,
            "buscado": bool(consulta),
            "encontrados": encontrados,
            "vecino": vecino,
            "caso": caso,
            "gestiones": caso.gestiones if caso else [],
            "historial": vecino.atenciones.all() if vecino else [],
            "form": form or AtencionForm(initial={"caso": caso} if caso else None),
        }


class Edicion(EdicionBase):
    model = Atencion
    form_class = AtencionForm
    titulo = "Editar atención"
    seccion = "atenciones"
    url_listado = "atenciones:listado"


class Borrado(BorradoBase):
    model = Atencion
    titulo = "Eliminar atención"
    seccion = "atenciones"
    url_listado = "atenciones:listado"


class Desactivar(DesactivarBase):
    model = Atencion
    titulo = "Atención"
    seccion = "atenciones"
    url_listado = "atenciones:listado"


class Reactivar(ReactivarBase):
    model = Atencion
    titulo = "Atención"
    seccion = "atenciones"
    url_listado = "atenciones:listado"


class Consulta(ConsultaBase):
    model = Atencion
    titulo = "Consultar atención"
    seccion = "atenciones"
    url_listado = "atenciones:listado"
    consulta_tubo = (("atencion", "Enviar al tubo"),)
    consulta_campos = (
        ("Código", "referencia"),
        ("Fecha", lambda a: a.fecha.strftime("%d-%m-%Y %H:%M") if a.fecha else ""),
        ("Solicitante", "vecino.nombre"),
        ("RUT", "vecino.rut"),
        ("Tipo", "tipo_atencion.nombre"),
        ("Sub atención", "sub_atencion.nombre"),
        ("Delegación", "delegacion.nombre"),
        ("Responsable", "funcionario.get_full_name"),
        ("Estado", "get_estado_display"),
        ("Canal", "get_canal_display"),
        ("Motivo", "motivo"),
        ("Detalle", "detalle"),
    )
