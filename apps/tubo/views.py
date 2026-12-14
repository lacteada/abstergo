"""El Tubo de trabajo: mantenedor de tareas y tablero kanban.

El tablero lista cada tarea en la columna de su estado. Mover una tarjeta
(llamar a `Mover`) cambia el estado de la tarea.
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import TemplateView, View

from apps.atenciones.models import Atencion
from apps.common.delegaciones import acotar, campo_delegacion_de
from apps.common.permisos import FUNCIONARIO, codigo_de, puede
from apps.common.vistas_base import (
    AltaBase,
    BorradoBase,
    ConsultaBase,
    DesactivarBase,
    EdicionBase,
    ListadoBase,
    PermisoRequeridoMixin,
    ReactivarBase,
    SoloPropietarioMixin,
)
from apps.cuentas.models import Usuario
from apps.sgr.models import Evidencia, RegistroGestion, Validacion
from apps.sgr.validaciones import falta_evidencia_cierre
from apps.tubo import servicios
from apps.tubo.forms import (
    CartaForm,
    CierreForm,
    TareaTuboForm,
    VerificacionForm,
)
from apps.tubo.models import (
    ESTADOS,
    TRANSICION_DE_VERIFICACION,
    Carta,
    TareaTubo,
)

# Origen del paso manual al tubo: slug -> (modelo de origen, fábrica).
ORIGENES = {
    "atencion": (Atencion, servicios.desde_atencion),
    "carta": (Carta, servicios.desde_carta),
    "actividad": (RegistroGestion, servicios.desde_registro),
}


class _Tubo:
    model = TareaTubo
    form_class = TareaTuboForm
    seccion = "tubo"
    url_listado = "tubo:tareas"


def _marcar_gestionables(tareas, usuario):
    """Marca en cada tarjeta si el usuario puede moverla o editarla."""
    for tarea in tareas:
        tarea.gestionable = tarea.puede_gestionarse_por(usuario)


class Listado(_Tubo, ListadoBase):
    template_name = "tubo/tareas_lista.html"
    titulo = "Tubo de trabajo"
    etiqueta_nueva = "Nuevo ingreso"
    busqueda = ("referencia", "titulo", "descripcion", "responsable__first_name")
    relacionadas = ("delegacion", "responsable", "vecino")
    exportar_nombre = "tubo_tareas"
    exportar_columnas = (
        ("N°", "referencia"),
        ("ACTIVIDAD/ SOLICITUD/ PROBLEMA", "titulo"),
        ("ESTATUS", "get_estado_display"),
        ("DELEGACION", "delegacion.nombre"),
        ("RESPONSABLE", "responsable.get_full_name"),
        ("FECHA SOLICITUD", "fecha_ingreso"),
        ("FECHA DE COMPROMISO", "fecha_compromiso"),
    )
    url_nueva = "tubo:tareas_nueva"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("historial")

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        _marcar_gestionables(contexto["object_list"], self.request.user)
        return contexto


class Alta(_Tubo, AltaBase):
    titulo = "Nuevo ingreso"


class Edicion(SoloPropietarioMixin, _Tubo, EdicionBase):
    titulo = "Editar ingreso"


class Borrado(SoloPropietarioMixin, _Tubo, BorradoBase):
    titulo = "Eliminar ingreso"


class Desactivar(SoloPropietarioMixin, _Tubo, DesactivarBase):
    pass


class Reactivar(SoloPropietarioMixin, _Tubo, ReactivarBase):
    pass


class Consulta(_Tubo, ConsultaBase):
    titulo = "Consultar ingreso"
    consulta_campos = (
        ("N°", "referencia"),
        ("Actividad / solicitud / problema", "titulo"),
        ("Avance, observaciones", "descripcion"),
        ("Estatus", "get_estado_display"),
        ("Int./Ext.", "get_tipo_display"),
        ("Delegación", "delegacion.nombre"),
        ("Territorio", "territorio.nombre"),
        ("Solicitante", "solicitante"),
        ("Responsable", "responsable.get_full_name"),
        ("Área / persona de apoyo", "apoyo.get_full_name"),
        ("Atención de origen", "atencion.referencia"),
        ("Unidad", "avance"),
        ("Vecino", "vecino.nombre"),
        ("Fecha de solicitud", "fecha_ingreso"),
        ("Fecha de compromiso", "fecha_compromiso"),
    )


class Tablero(LoginRequiredMixin, PermisoRequeridoMixin, TemplateView):
    """El kanban: una columna por estado, con las tareas de la delegación."""

    template_name = "tubo/tablero.html"
    model = TareaTubo
    titulo = "Tubo de trabajo"
    seccion = "tubo"
    url_listado = "tubo:tablero"

    # El tablero rotula y colorea las columnas; el modelo usa singular.
    ETIQUETAS = {
        "ingresada": "Ingresado",
        "pendiente": "Pendiente",
        "en_proceso": "En proceso",
        "por_verificar": "Por verificar",
        "realizada": "Realizado",
    }
    COLORES = {
        "ingresada": "gris",
        "pendiente": "rojo",
        "en_proceso": "ambar",
        "por_verificar": "azul",
        "realizada": "verde",
    }

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        codigo_rol = codigo_de(self.request.user)
        parametro = self.request.GET.get("mios")
        if parametro is None:
            solo_mios = codigo_rol == FUNCIONARIO
        else:
            solo_mios = parametro == "1"
        base = TareaTubo.objects.select_related(
            "responsable", "delegacion", "apoyo", "atencion"
        ).prefetch_related("historial")
        if solo_mios:
            base = base.filter(responsable=self.request.user)
        tareas = list(acotar(self.request, base, "delegacion"))
        _marcar_gestionables(tareas, self.request.user)
        columnas = []
        for numero, (codigo, etiqueta) in enumerate(ESTADOS, start=1):
            en_columna = [tarea for tarea in tareas if tarea.estado == codigo]
            columnas.append(
                {
                    "codigo": codigo,
                    "etiqueta": self.ETIQUETAS.get(codigo, etiqueta),
                    "numero": numero,
                    "color": self.COLORES.get(codigo, ""),
                    "tareas": en_columna,
                    # Las vencidas se cuentan por columna para avisar en la cabecera.
                    "atrasadas": len([tarea for tarea in en_columna if tarea.vencida]),
                }
            )
        total = len(tareas)
        realizadas = len([tarea for tarea in tareas if tarea.estado == "realizada"])
        tasa = (realizadas * 100 / total) if total else 0
        por_verificar = len([t for t in tareas if t.estado == "por_verificar"])
        contexto.update(
            titulo="Tubo de trabajo · solo míos" if solo_mios else self.titulo,
            seccion=self.seccion,
            url_listado="tubo:tablero",
            url_nueva="tubo:tareas_nueva",
            columnas=columnas,
            usuarios=Usuario.vigentes(),
            solo_mios=solo_mios,
            codigo_rol=codigo_rol,
            puede_escribir=puede(self.request.user, "tasks", escritura=True),
            puede_reasignar=puede(self.request.user, "tasks", escritura=True)
            and codigo_rol != FUNCIONARIO,
            puede_verificar=puede(self.request.user, "validation", escritura=True),
            vencidas=len([tarea for tarea in tareas if tarea.vencida]),
            kpis=[
                {
                    "titulo": "Gestiones en tubo",
                    "numero": total,
                    "subtitulo": "Derivadas para seguimiento",
                    "color": "rojo",
                },
                {
                    "titulo": "Realizadas / concluidas",
                    "numero": realizadas,
                    "subtitulo": f"Tasa de resolución: {tasa:.1f}%".replace(".", ","),
                    "color": "verde",
                },
                {
                    "titulo": "Por verificar",
                    "numero": por_verificar,
                    "subtitulo": "Evidencias esperando al verificador",
                    "color": "azul",
                },
                {
                    "titulo": "En proceso activo",
                    "numero": len([t for t in tareas if t.estado == "en_proceso"]),
                    "subtitulo": "Con cuadrilla o área de apoyo",
                    "color": "ambar",
                },
                {
                    "titulo": "Pendientes / alerta",
                    "numero": len([t for t in tareas if t.estado == "pendiente"]),
                    "subtitulo": "Esperando gestión técnica",
                    "color": "rojo",
                },
            ],
        )
        return contexto


class Historial(LoginRequiredMixin, PermisoRequeridoMixin, TemplateView):
    """El historial de estados de una tarea (RF-018)."""

    template_name = "tubo/historial.html"
    model = TareaTubo
    titulo = "Historial de la tarea"
    seccion = "tubo"
    url_listado = "tubo:tablero"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        tarea = get_object_or_404(
            acotar(
                self.request,
                TareaTubo.todos.select_related("responsable"),
                campo_delegacion_de(TareaTubo),
            ),
            pk=self.kwargs["pk"],
        )
        contexto.update(
            titulo=f"Historial · {tarea.titulo}",
            seccion=self.seccion,
            url_listado=self.url_listado,
            tarea=tarea,
            historial=tarea.historial.select_related("usuario"),
        )
        return contexto


class Cerrar(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """Cierra un compromiso: exige evidencia y lo deja «por verificar»."""

    model = TareaTubo

    def _tarea(self, request, pk, bloquear=False):
        consulta = acotar(
            request, TareaTubo.todos.all(), campo_delegacion_de(TareaTubo)
        )
        if bloquear:
            consulta = consulta.select_for_update()
        tarea = get_object_or_404(consulta, pk=pk)
        if not tarea.puede_gestionarse_por(request.user):
            raise PermissionDenied("Solo puedes cerrar tus propios compromisos.")
        return tarea

    def get(self, request, pk):
        tarea = self._tarea(request, pk)
        if not tarea.puede_cerrarse:
            messages.error(
                request,
                f"{tarea.referencia} no se puede cerrar desde su estado actual. "
                "Solo se cierra un compromiso abierto; revisa su estado en el tablero.",
            )
            return redirect("tubo:tablero")
        return render(
            request,
            "tubo/cierre.html",
            {
                "tarea": tarea,
                "formulario": CierreForm(compromiso=tarea),
                "titulo": "Cerrar compromiso",
            },
        )

    def post(self, request, pk):
        formulario = CierreForm(request.POST, request.FILES, compromiso=self._tarea(request, pk))
        if not formulario.is_valid():
            return render(
                request,
                "tubo/cierre.html",
                {
                    "tarea": self._tarea(request, pk),
                    "formulario": formulario,
                    "titulo": "Cerrar compromiso",
                },
                status=400,
            )
        archivo = formulario.cleaned_data.get("archivo")
        # El bloqueo se toma dentro de la transacción: si otra persona ya cerró
        # el compromiso, esta operación no lo pisa (RF-034/CA-08).
        with transaction.atomic():
            tarea = self._tarea(request, pk, bloquear=True)
            if not tarea.puede_cerrarse:
                messages.error(
                    request,
                    f"{tarea.referencia} ya cambió de estado: otro usuario lo movió "
                    "mientras cerrabas. Revisa el tablero.",
                )
                return redirect("tubo:tablero")
            Evidencia.objects.create(
                compromiso=tarea,
                autor=request.user,
                archivo=archivo,
                vinculo=formulario.cleaned_data.get("vinculo") or "",
                tipo=formulario.cleaned_data.get("tipo") or "",
                tamano=archivo.size if archivo else None,
            )
            tarea.estado = "por_verificar"
            tarea._usuario_cambio = request.user
            tarea._motivo_cambio = formulario.cleaned_data.get("observacion") or ""
            tarea._auditoria_detalle = "Compromiso cerrado con evidencia."
            tarea.save(update_fields=["estado"])
        messages.success(
            request,
            f"Compromiso {tarea.referencia} cerrado. Queda a la espera de la verificación.",
        )
        return redirect("tubo:tablero")


class Verificar(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """La decisión del verificador sobre la evidencia de cierre.

    El permiso se resuelve por `validation` (no por `tasks`): quien verifica no
    administra el tablero, solo aprueba el cierre.
    """

    model = Validacion

    def _tarea(self, request, pk, bloquear=False):
        consulta = acotar(
            request, TareaTubo.todos.all(), campo_delegacion_de(TareaTubo)
        )
        if bloquear:
            consulta = consulta.select_for_update()
        return get_object_or_404(consulta, pk=pk)

    def get(self, request, pk):
        tarea = self._tarea(request, pk)
        if not puede(request.user, "validation", escritura=True):
            raise Http404("Tu rol no verifica evidencias.")
        return render(
            request,
            "tubo/verificar.html",
            {
                "tarea": tarea,
                "evidencias": tarea.evidencias.select_related("autor"),
                "formulario": VerificacionForm(),
                "titulo": "Verificar cierre",
            },
        )

    def post(self, request, pk):
        if not puede(request.user, "validation", escritura=True):
            raise Http404("Tu rol no verifica evidencias.")
        formulario = VerificacionForm(request.POST)
        if not formulario.is_valid():
            tarea = self._tarea(request, pk)
            return render(
                request,
                "tubo/verificar.html",
                {
                    "tarea": tarea,
                    "evidencias": tarea.evidencias.select_related("autor"),
                    "formulario": formulario,
                    "titulo": "Verificar cierre",
                },
                status=400,
            )
        decision = formulario.cleaned_data["decision"]
        observacion = formulario.cleaned_data.get("observacion") or ""
        # La decisión se toma con el compromiso bloqueado: dos verificadores a
        # la vez no pueden aprobar dos veces el mismo cierre.
        with transaction.atomic():
            tarea = self._tarea(request, pk, bloquear=True)
            if tarea.estado != "por_verificar":
                messages.error(
                    request,
                    "El compromiso ya no está pendiente de verificación: "
                    "otro usuario lo resolvió primero.",
                )
                return redirect("tubo:por_verificar")
            evidencias = tarea.evidencias.exclude(estado_revision="aprobada")
            if not evidencias.exists():
                evidencias = tarea.evidencias.all()
            for evidencia in evidencias:
                validacion = Validacion(
                    evidencia=evidencia,
                    verificador=request.user,
                    decision=decision,
                    observacion=observacion,
                )
                try:
                    validacion.full_clean()
                except ValidationError as error:
                    raise PermissionDenied(
                        "Quien registra no puede validar su propia evidencia."
                    ) from error
                validacion.save()
            tarea._auditoria_detalle = f"Verificación: {decision}."
        if decision == "aprobada":
            messages.success(request, f"Compromiso {tarea.referencia} dado por realizado.")
        else:
            messages.warning(
                request,
                f"{tarea.referencia} vuelve a «En proceso»: se pidió rehacer el compromiso.",
            )
        return redirect("tubo:por_verificar")


class PorVerificar(LoginRequiredMixin, PermisoRequeridoMixin, TemplateView):
    """La cola simple del verificador: compromisos con evidencia por revisar."""

    template_name = "tubo/por_verificar.html"
    model = Validacion
    titulo = "Evidencias por verificar"
    seccion = "tubo_verificar"
    url_listado = "tubo:por_verificar"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        tareas = acotar(
            self.request,
            TareaTubo.todos.filter(estado="por_verificar").select_related(
                "delegacion", "responsable"
            ),
            campo_delegacion_de(TareaTubo),
        ).prefetch_related("evidencias")
        contexto.update(
            titulo=self.titulo,
            seccion=self.seccion,
            tareas=tareas,
            puede_verificar=puede(self.request.user, "validation", escritura=True),
        )
        return contexto


class Mover(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """Cambia el estado de una tarea y reordena su columna (arrastre del kanban).

    Cerrar un compromiso exige evidencia y lo deja «por verificar». Aprobar esa
    evidencia lo pasa a «realizada» y solo lo puede hacer el verificador.
    """

    model = TareaTubo

    def post(self, request, pk, *args, **kwargs):
        tarea = get_object_or_404(
            acotar(request, TareaTubo.todos.all(), campo_delegacion_de(TareaTubo)), pk=pk
        )
        if not tarea.puede_gestionarse_por(request.user):
            return JsonResponse(
                {"error": "Solo puedes mover tus propios compromisos."}, status=403
            )
        nuevo = request.POST.get("estado")
        if nuevo not in dict(ESTADOS):
            return JsonResponse({"error": "estado inválido"}, status=400)
        # Quien no verifica no «realiza»: su cierre es «por verificar». Se
        # normaliza antes de mirar las transiciones, así el arrastre a la última
        # columna se convierte en un cierre con evidencia.
        if nuevo == TRANSICION_DE_VERIFICACION and not puede(
            request.user, "validation", escritura=True
        ):
            nuevo = "por_verificar"
        if not tarea.puede_pasar_a(nuevo):
            return JsonResponse({"error": "transición no permitida"}, status=400)
        if nuevo == "por_verificar" and not tarea.evidencias.exists():
            return JsonResponse(
                {"error": falta_evidencia_cierre(None, None), "exige_evidencia": True},
                status=400,
            )
        motivo = (request.POST.get("motivo") or "").strip()[:200]
        if tarea.estado != nuevo:
            tarea.estado = nuevo
            tarea._usuario_cambio = request.user
            tarea._motivo_cambio = motivo
            tarea.save(update_fields=["estado"])
        self._reordenar(request, nuevo)
        # El tablero mueve con fetch y espera JSON; la tabla envía un formulario
        # normal y merece un aviso con el código y la siguiente acción.
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse(
                {
                    "pk": tarea.pk,
                    "estado": tarea.estado,
                    "motivo": motivo,
                    "exige_evidencia": tarea.exige_evidencia,
                }
            )
        messages.success(
            request,
            f"Compromiso {tarea.referencia} pasó a «{tarea.get_estado_display()}».",
        )
        return redirect(f"{reverse('tubo:tareas')}?q={tarea.referencia}")

    @staticmethod
    def _reordenar(request, estado):
        """Guarda el orden de la columna tal como llega del tablero."""
        pks = [int(valor) for valor in request.POST.get("orden", "").split(",") if valor.isdigit()]
        if not pks:
            return
        columna = acotar(
            request,
            TareaTubo.todos.filter(estado=estado),
            campo_delegacion_de(TareaTubo),
        )
        for posicion, pk in enumerate(pks, start=1):
            columna.filter(pk=pk).update(orden=posicion)


class EnviarAlTubo(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """Crea a mano un compromiso desde una atención, una carta o una actividad."""

    model = TareaTubo

    def post(self, request, origen, pk):
        entrada = ORIGENES.get(origen)
        if entrada is None:
            raise Http404("Origen desconocido.")
        modelo, fabrica = entrada
        gestor = getattr(modelo, "todos", modelo.objects)
        objeto = get_object_or_404(
            acotar(request, gestor.all(), campo_delegacion_de(modelo)), pk=pk
        )
        tarea, creado = fabrica(objeto, request.user)
        if creado:
            messages.success(request, f"Compromiso {tarea.referencia} creado en el tubo.")
        else:
            messages.info(request, f"{tarea.referencia} ya estaba en el tubo.")
        # La tabla filtrada por el código deja el compromiso a la vista, con su
        # botón de cierre al lado.
        return redirect(f"{reverse('tubo:tareas')}?q={tarea.referencia}")


class Reasignar(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """Reasigna el funcionario responsable de una tarea (RF-053).

    Es una atribución de la delegación: el rol funcionario no reasigna, aunque
    tenga escritura en el módulo.
    """

    model = TareaTubo

    def post(self, request, pk, *args, **kwargs):
        if codigo_de(request.user) == FUNCIONARIO:
            raise PermissionDenied("Un funcionario no puede reasignar compromisos.")
        tarea = get_object_or_404(
            acotar(request, TareaTubo.todos.all(), campo_delegacion_de(TareaTubo)), pk=pk
        )
        tarea.responsable_id = request.POST.get("responsable") or None
        tarea.save(update_fields=["responsable"])
        return JsonResponse({"pk": tarea.pk, "responsable": tarea.responsable_id})


# ------------------------------------------------------- Tubo de cartas (RF-054)
class _Cartas:
    model = Carta
    form_class = CartaForm
    titulo = "Tubo de cartas"
    seccion = "tubo_cartas"
    url_listado = "tubo:cartas"


class CartasListado(_Cartas, ListadoBase):
    template_name = "tubo/cartas_lista.html"
    etiqueta_nueva = "Nueva carta"
    busqueda = ("referencia", "asunto", "remitente", "destinatario", "tipo")
    relacionadas = ("delegacion", "encargado")
    exportar_nombre = "cartas"
    exportar_columnas = (
        ("Código", "referencia"),
        ("Asunto", "asunto"),
        ("Tipo", "get_tipo_display"),
        ("Destinatario", "get_destinatario_display"),
        ("Remitente", "remitente"),
        ("Estado", "get_estado_display"),
        ("Fecha", "fecha"),
    )
    url_nueva = "tubo:cartas_nueva"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        totales = {codigo: 0 for codigo, _ in Carta.ESTADOS}
        for estado in self.get_queryset().values_list("estado", flat=True):
            totales[estado] = totales.get(estado, 0) + 1
        contexto["subtitulo"] = " · ".join(
            f"{etiqueta}: {totales[codigo]}" for codigo, etiqueta in Carta.ESTADOS
        )
        return contexto


class CartasAlta(_Cartas, AltaBase):
    titulo = "Nueva carta"


class CartasEdicion(_Cartas, EdicionBase):
    titulo = "Editar carta"


class CartasBorrado(_Cartas, BorradoBase):
    titulo = "Eliminar carta"


class CartasDesactivar(_Cartas, DesactivarBase):
    titulo = "Carta"


class CartasReactivar(_Cartas, ReactivarBase):
    titulo = "Carta"


class CartasTablero(LoginRequiredMixin, PermisoRequeridoMixin, TemplateView):
    """El kanban de cartas: una columna por estado (RF-054)."""

    template_name = "tubo/cartas_tablero.html"
    model = Carta
    titulo = "Tubo de cartas"
    seccion = "tubo_cartas"
    url_listado = "tubo:cartas"

    # El paso hacia adelante de cada carta (no_aplica queda sin acción).
    COLORES = {
        "en_proceso": "ambar",
        "aprobada": "verde",
        "finalizada": "verde",
        "no_aplica": "gris",
    }
    ACCION_SIGUIENTE = {"en_proceso": "aprobada", "aprobada": "finalizada"}
    ACCION_ETIQUETA = {"aprobada": "Aprobar", "finalizada": "Finalizar"}

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        cartas = list(
            acotar(
                self.request,
                Carta.objects.select_related("delegacion", "encargado"),
                "delegacion",
            )
        )
        columnas = []
        for numero, (codigo, etiqueta) in enumerate(Carta.ESTADOS, start=1):
            en_columna = [carta for carta in cartas if carta.estado == codigo]
            columnas.append(
                {
                    "codigo": codigo,
                    "etiqueta": etiqueta,
                    "numero": numero,
                    "color": self.COLORES.get(codigo, ""),
                    "cartas": [
                        {
                            "carta": carta,
                            "accion": self.ACCION_SIGUIENTE.get(carta.estado, ""),
                            "accion_etiqueta": self.ACCION_ETIQUETA.get(
                                self.ACCION_SIGUIENTE.get(carta.estado, ""), ""
                            ),
                        }
                        for carta in en_columna
                    ],
                }
            )
        contexto.update(
            titulo=self.titulo,
            seccion=self.seccion,
            url_listado=self.url_listado,
            url_nueva="tubo:cartas_nueva",
            columnas=columnas,
            total=len(cartas),
            puede_escribir=puede(self.request.user, "tasks", escritura=True),
        )
        return contexto


class CartaMover(LoginRequiredMixin, PermisoRequeridoMixin, View):
    """Cambia el estado de una carta: el arrastre o el botón del kanban."""

    model = Carta

    def post(self, request, pk, *args, **kwargs):
        carta = get_object_or_404(
            acotar(request, Carta.todos.all(), campo_delegacion_de(Carta)), pk=pk
        )
        nuevo = request.POST.get("estado")
        if nuevo not in dict(Carta.ESTADOS):
            return JsonResponse({"error": "estado inválido"}, status=400)
        carta.estado = nuevo
        carta._auditoria_detalle = "Cambio de estado (kanban de cartas)."
        carta.save(update_fields=["estado"])
        return JsonResponse({"pk": carta.pk, "estado": carta.estado})


class CartasConsulta(_Cartas, ConsultaBase):
    consulta_tubo = (("carta", "Enviar al tubo"),)
    consulta_campos = (
        ("Código", "referencia"),
        ("Correlativo", "correlativo"),
        ("Asunto", "asunto"),
        ("Tipo", "get_tipo_display"),
        ("Destinatario", "get_destinatario_display"),
        ("Remitente", "remitente"),
        ("Contacto", "contacto"),
        ("Estado", "get_estado_display"),
        ("Encargado", "encargado.get_full_name"),
        ("Fecha", "fecha"),
        ("Observación", "observacion"),
    )


class Agenda(_Tubo, ListadoBase):
    """Agenda del delegado: sus compromisos por fecha, con exportación (RF-055)."""

    template_name = "tubo/agenda.html"
    titulo = "Mi agenda"
    etiqueta_nueva = "Nuevo compromiso"
    busqueda = ("referencia", "titulo", "descripcion")
    relacionadas = ("delegacion", "responsable", "territorio")
    exportar_nombre = "agenda"
    exportar_columnas = (
        ("Código", "referencia"),
        ("Título", "titulo"),
        ("Responsable", "responsable.get_full_name"),
        ("Compromiso", "fecha_compromiso"),
        ("Estado", "get_estado_display"),
        ("Territorio", "territorio.nombre"),
    )
    url_nueva = "tubo:tareas_nueva"
    url_listado = "tubo:agenda"

    def get_queryset(self):
        return super().get_queryset().order_by("fecha_compromiso", "orden")

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        _marcar_gestionables(contexto["object_list"], self.request.user)
        return contexto
