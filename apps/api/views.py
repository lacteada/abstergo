"""Vistas de la API `v1`: CRUD con borrado lógico, autenticación y recuperación."""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.exceptions import ValidationError as ErrorDeValidacion
from rest_framework.permissions import SAFE_METHODS, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.atenciones.models import Atencion
from apps.casos.models import CasoSocial
from apps.catalogos.models import Meta as MetaModel
from apps.catalogos.models import SubAtencion, TipoAtencion
from apps.ciudadanos.models import Vecino
from apps.common.delegaciones import acotar, campo_delegacion_de
from apps.common.permisos import (
    ADMIN,
    COORDINADOR,
    DELEGADO,
    FUNCIONARIO,
    codigo_de,
    puede,
)
from apps.comunidad.models import Organizacion
from apps.cuentas import otp
from apps.cuentas.models import Rol
from apps.organizacion.models import Cargo, Delegacion, Territorio
from apps.sgr import informes
from apps.sgr.models import (
    AjusteConducta,
    Alerta,
    Area,
    Ausencia,
    Comentario,
    Evidencia,
    Indicador,
    MetaIndicador,
    Periodo,
    RegistroGestion,
    Validacion,
)
from apps.tubo.models import TareaTubo

from .permissions import PermisoPorRol
from .serializers import (
    AjusteConductaSerializer,
    AlertaSerializer,
    AreaSerializer,
    AtencionSerializer,
    AusenciaSerializer,
    CargoSerializer,
    CasoSocialSerializer,
    CierreCompromisoSerializer,
    ComentarioSerializer,
    DelegacionSerializer,
    DetalleSerializer,
    EvidenciaSerializer,
    IndicadorSerializer,
    LogoutSerializer,
    MetaIndicadorSerializer,
    MetaSerializer,
    NuevaPasswordSerializer,
    OrganizacionSerializer,
    PerfilSerializer,
    PeriodoSerializer,
    RecuperarSerializer,
    RegistroGestionSerializer,
    RegistroSerializer,
    RolSerializer,
    SubAtencionSerializer,
    TareaTuboSerializer,
    TerritorioSerializer,
    TipoAtencionSerializer,
    UsuarioSerializer,
    ValidacionSerializer,
    ValidarSerializer,
    VecinoSerializer,
    VerificacionCompromisoSerializer,
)

Usuario = get_user_model()


class BaseViewSet(viewsets.ModelViewSet):
    """CRUD con borrado lógico. El permiso sale de la matriz, vía `modulo`."""

    permission_classes = [IsAuthenticated, PermisoPorRol]
    modulo = None

    def get_queryset(self):
        # Acota a la delegación del usuario cuando el modelo es territorial, igual
        # que la web: el cliente acotado no ve ni toca registros de otra delegación.
        queryset = super().get_queryset()
        campo = campo_delegacion_de(queryset.model)
        if not campo:
            return queryset
        return acotar(self.request._request, queryset, campo)

    def perform_destroy(self, instance):
        instance.eliminar()

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError as error:
            raise ErrorDeValidacion(
                {"detail": "Otro usuario guardó un registro con los mismos datos."}
            ) from error

    def perform_update(self, serializer):
        # Concurrencia optimista (RF-034): si el cliente manda la versión que
        # leyó y ya cambió, se rechaza en vez de sobrescribir.
        esperada = self.request.data.get("version")
        actual = getattr(serializer.instance, "version", None)
        if esperada is not None and actual is not None and str(esperada) != str(actual):
            raise ErrorDeValidacion(
                {"version": "Otro usuario modificó el registro; vuelve a consultarlo."}
            )
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError as error:
            raise ErrorDeValidacion(
                {"detail": "Otro usuario guardó el mismo cambio antes que tú."}
            ) from error


class RolViewSet(BaseViewSet):
    queryset = Rol.objects.all()
    serializer_class = RolSerializer
    modulo = "roles"


class CargoViewSet(BaseViewSet):
    queryset = Cargo.objects.all()
    serializer_class = CargoSerializer
    modulo = "positions"


class UsuarioViewSet(BaseViewSet):
    # El router exige `queryset` para nombrar las rutas; `get_queryset` lo acota.
    queryset = Usuario.vigentes()
    serializer_class = UsuarioSerializer
    modulo = "users"


class DelegacionViewSet(BaseViewSet):
    queryset = Delegacion.objects.all()
    serializer_class = DelegacionSerializer
    modulo = "delegations"


class TerritorioViewSet(BaseViewSet):
    queryset = Territorio.objects.select_related("delegacion")
    serializer_class = TerritorioSerializer
    modulo = "territories"


class MetaViewSet(BaseViewSet):
    queryset = MetaModel.objects.all()
    serializer_class = MetaSerializer
    modulo = "goals"


class TipoAtencionViewSet(BaseViewSet):
    queryset = TipoAtencion.objects.all()
    serializer_class = TipoAtencionSerializer
    modulo = "attention_types"


class SubAtencionViewSet(BaseViewSet):
    queryset = SubAtencion.objects.all()
    serializer_class = SubAtencionSerializer
    modulo = "attention_subtypes"


class VecinoViewSet(BaseViewSet):
    queryset = Vecino.objects.all()
    serializer_class = VecinoSerializer
    modulo = "neighbors"


class AtencionViewSet(BaseViewSet):
    queryset = Atencion.objects.select_related("vecino", "tipo_atencion")
    serializer_class = AtencionSerializer
    modulo = "cases"


class OrganizacionViewSet(BaseViewSet):
    queryset = Organizacion.objects.select_related("territorio")
    serializer_class = OrganizacionSerializer
    modulo = "community"


class PeriodoViewSet(BaseViewSet):
    queryset = Periodo.objects.all()
    serializer_class = PeriodoSerializer
    modulo = "sgr"


class AreaViewSet(BaseViewSet):
    queryset = Area.objects.select_related("cargo", "responsable", "delegacion")
    serializer_class = AreaSerializer
    modulo = "sgr"


class IndicadorViewSet(BaseViewSet):
    queryset = Indicador.objects.all()
    serializer_class = IndicadorSerializer
    modulo = "sgr"


class MetaIndicadorViewSet(BaseViewSet):
    queryset = MetaIndicador.objects.select_related("periodo", "area", "indicador")
    serializer_class = MetaIndicadorSerializer
    modulo = "sgr"


class RegistroGestionViewSet(BaseViewSet):
    queryset = RegistroGestion.objects.select_related("area", "indicador", "vecino")
    serializer_class = RegistroGestionSerializer
    modulo = "sgr_records"


class AjusteConductaViewSet(BaseViewSet):
    queryset = AjusteConducta.objects.select_related("area", "periodo")
    serializer_class = AjusteConductaSerializer
    modulo = "sgr_adjustments"


class AusenciaViewSet(BaseViewSet):
    queryset = Ausencia.objects.select_related("area", "periodo")
    serializer_class = AusenciaSerializer
    modulo = "sgr_adjustments"


class TareaTuboViewSet(BaseViewSet):
    queryset = TareaTubo.objects.select_related(
        "delegacion", "responsable", "vecino"
    ).prefetch_related("historial")
    serializer_class = TareaTuboSerializer
    modulo = "tasks"
    # El kanban del móvil: cerrar un compromiso adjunta su evidencia; aprobar
    # esa evidencia (realizar) es del verificador.
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_permissions(self):
        # La verificación se autoriza por `validation`, no por `tasks`: el
        # verificador decide la evidencia sin administrar el kanban.
        if self.action == "review":
            self.modulo = "validation"
        return super().get_permissions()

    def get_object(self):
        tarea = super().get_object()
        if self.request.method in SAFE_METHODS:
            return tarea
        if not tarea.puede_gestionarse_por(self.request.user):
            raise PermissionDenied("Solo puedes modificar tus propios compromisos.")
        if (
            codigo_de(self.request.user) == FUNCIONARIO
            and "assignee" in self.request.data
            and str(self.request.data.get("assignee")) != str(self.request.user.pk)
        ):
            raise PermissionDenied("Un funcionario no puede reasignar compromisos.")
        return tarea

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        tarea = self.get_object()
        if tarea.estado not in ("en_proceso", "pendiente", "ingresada"):
            return Response({"detail": "Solo se cierra un compromiso abierto."}, status=400)
        serializer = CierreCompromisoSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        archivo = serializer.validated_data.get("archivo")
        Evidencia.objects.create(
            compromiso=tarea,
            autor=request.user,
            archivo=archivo,
            vinculo=serializer.validated_data.get("vinculo") or "",
            tipo=serializer.validated_data.get("tipo") or "",
            tamano=archivo.size if archivo else None,
        )
        tarea.estado = "por_verificar"
        tarea._usuario_cambio = request.user
        tarea._motivo_cambio = serializer.validated_data.get("note") or ""
        tarea.save(update_fields=["estado"])
        tarea.refresh_from_db()
        return Response(TareaTuboSerializer(tarea).data)

    @action(detail=True, methods=["post"], url_path="move")
    def move(self, request, pk=None):
        """Cambia el estado y guarda la nota del cambio, como un commit."""
        tarea = self.get_object()
        nuevo = request.data.get("status")
        if nuevo not in dict(TareaTubo._meta.get_field("estado").choices):
            return Response({"detail": "Estado inválido."}, status=400)
        if not tarea.puede_pasar_a(nuevo):
            return Response({"detail": "Transición no permitida."}, status=400)
        if nuevo == "realizada" and not puede(request.user, "validation", escritura=True):
            return Response(
                {"detail": "Solo el verificador da por realizada una tarea."},
                status=403,
            )
        if nuevo == "por_verificar" and not tarea.evidencias.exists():
            return Response(
                {"detail": "Para cerrar el compromiso debes adjuntar evidencia."},
                status=400,
            )
        tarea.estado = nuevo
        tarea._usuario_cambio = request.user
        tarea._motivo_cambio = (request.data.get("note") or "").strip()[:200]
        tarea.save(update_fields=["estado"])
        tarea.refresh_from_db()
        return Response(TareaTuboSerializer(tarea).data)

    @action(detail=True, methods=["post"], url_path="review")
    def review(self, request, pk=None):
        if not puede(request.user, "validation", escritura=True):
            return Response({"detail": "Solo el verificador revisa evidencias."}, status=403)
        serializer = VerificacionCompromisoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decision = serializer.validated_data["decision"]
        observacion = serializer.validated_data.get("observation") or ""
        # Bloqueo del compromiso: dos verificadores simultáneos no aprueban dos
        # veces el mismo cierre (RF-034/CA-08).
        with transaction.atomic():
            tarea = self.get_queryset().select_for_update().filter(pk=pk).first()
            if tarea is None:
                return Response({"detail": "No encontrado."}, status=404)
            if tarea.estado != "por_verificar":
                return Response(
                    {"detail": "El compromiso no está pendiente de verificación."},
                    status=400,
                )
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
                except ValidationError:
                    return Response(
                        {"detail": ("Quien registra no puede validar su propia evidencia.")},
                        status=403,
                    )
                validacion.save()
        tarea.refresh_from_db()
        return Response(TareaTuboSerializer(tarea).data)


class CasoSocialViewSet(BaseViewSet):
    queryset = CasoSocial.objects.select_related("vecino", "responsable")
    serializer_class = CasoSocialSerializer
    modulo = "social_cases"


class ComentarioViewSet(BaseViewSet):
    queryset = Comentario.objects.select_related("registro", "autor")
    serializer_class = ComentarioSerializer
    modulo = "comments"


class AlertaViewSet(BaseViewSet):
    queryset = Alerta.objects.select_related("area")
    serializer_class = AlertaSerializer
    modulo = "alerts"


class EvidenciaViewSet(BaseViewSet):
    queryset = Evidencia.objects.select_related("registro", "autor")
    serializer_class = EvidenciaSerializer
    modulo = "evidence"


class ValidacionViewSet(BaseViewSet):
    queryset = Validacion.objects.select_related("evidencia", "verificador")
    serializer_class = ValidacionSerializer
    modulo = "validation"


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=PerfilSerializer)
    def get(self, request):
        return Response(PerfilSerializer(request.user, context={"request": request}).data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=LogoutSerializer, responses={205: None})
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            RefreshToken(serializer.validated_data["refresh"]).blacklist()
        except Exception:
            return Response({"detail": "Token inválido."}, status=400)
        return Response(status=status.HTTP_205_RESET_CONTENT)


class RecuperarPasswordView(APIView):
    permission_classes = []

    @extend_schema(request=RecuperarSerializer, responses=DetalleSerializer)
    def post(self, request):
        serializer = RecuperarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        otp.solicitar(serializer.validated_data["email"], request)
        return Response({"detail": "Si el correo existe, se envió un código."})


class RegistroView(APIView):
    """Alta pública de usuario: el correo es el identificador."""

    permission_classes = []

    @extend_schema(request=RegistroSerializer, responses={201: UsuarioSerializer})
    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.save()
        return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)


class ValidarCodigoView(APIView):
    permission_classes = []

    @extend_schema(request=ValidarSerializer, responses=DetalleSerializer)
    def post(self, request):
        serializer = ValidarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        errores = otp.verificar(datos["email"], datos["code"])
        if errores:
            return Response({"detail": errores}, status=400)
        return Response({"detail": "Código válido."})


class NuevaPasswordView(APIView):
    permission_classes = []

    @extend_schema(request=NuevaPasswordSerializer, responses=DetalleSerializer)
    def post(self, request):
        serializer = NuevaPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        errores = otp.restablecer(datos["email"], datos["password"], datos["code"])
        if errores:
            return Response({"detail": errores}, status=400)
        return Response({"detail": "Contraseña actualizada."})


class ResumenSGRView(APIView):
    """Tablero calculado para la app: cargos, pestañas y resumen del tubo.

    La app no recalcula ponderadores ni avances; recibe números listos.
    """

    permission_classes = [IsAuthenticated, PermisoPorRol]
    modulo = "sgr_records"

    def get(self, request):
        codigo = codigo_de(request.user)
        if codigo not in {ADMIN, COORDINADOR, DELEGADO, FUNCIONARIO}:
            return Response({"detail": "Tu rol no consulta el resumen SGR."}, status=403)
        periodo_id = request.query_params.get("periodo")
        periodo = (
            Periodo.objects.filter(pk=periodo_id).first()
            if periodo_id
            else Periodo.objects.order_by("-inicio").first()
        )
        if periodo is None:
            return Response({"detail": "No hay períodos cargados."}, status=400)

        delegacion = None
        if codigo in {ADMIN, COORDINADOR}:
            delegacion_id = request.query_params.get("delegacion")
            if delegacion_id:
                delegacion = Delegacion.objects.filter(pk=delegacion_id).first()
                if delegacion is None:
                    return Response({"detail": "Delegación no encontrada."}, status=404)
        else:
            delegacion = request.user.delegacion or request.user.delegaciones_autorizadas.first()
            if delegacion is None:
                return Response({"detail": "Sin delegación activa."}, status=400)

        cargos = informes.cargos_con_areas(periodo, delegacion)
        propias = set()
        if codigo == FUNCIONARIO:
            propias = set(
                MetaIndicador.objects.filter(periodo=periodo, funcionario=request.user).values_list(
                    "area_id", flat=True
                )
            )
            for cargo in cargos:
                cargo["areas"] = [
                    area
                    for area in cargo["areas"]
                    if area.responsable_id == request.user.id or area.pk in propias
                ]
            cargos = [cargo for cargo in cargos if cargo["areas"]]

        cargo_filtro = request.query_params.get("cargo")
        if cargo_filtro:
            cargos = [cargo for cargo in cargos if cargo["cargo"] == cargo_filtro]
        area_filtro = request.query_params.get("area")
        if area_filtro:
            for cargo in cargos:
                cargo["areas"] = [
                    area for area in cargo["areas"] if str(area.pk) == str(area_filtro)
                ]
            cargos = [cargo for cargo in cargos if cargo["areas"]]

        resumen = informes.resumen_delegacion(periodo, delegacion)
        if codigo == FUNCIONARIO:
            resumen = [
                fila
                for fila in resumen
                if fila["area"].responsable_id == request.user.id or fila["area"].pk in propias
            ]

        return Response(
            {
                "periodo": {
                    "id": periodo.pk,
                    "nombre": periodo.nombre,
                    "inicio": periodo.inicio.isoformat(),
                    "termino": periodo.termino.isoformat(),
                    "dias_totales": periodo.dias_totales,
                    "umbral_ambar": float(periodo.umbral_ambar),
                },
                "delegacion": (
                    {"id": delegacion.pk, "nombre": delegacion.nombre} if delegacion else None
                ),
                "cargos": [
                    {
                        "cargo": cargo["cargo"],
                        "hoja": cargo["hoja"],
                        "areas": [
                            {
                                "id": area.pk,
                                "nombre": area.nombre,
                                "grupo": area.grupo,
                                "responsable": (
                                    (area.responsable.get_full_name() or area.responsable.email)
                                    if area.responsable
                                    else None
                                ),
                                "matriz": informes.matriz_serializada(
                                    informes.matriz_area(periodo, area)
                                ),
                            }
                            for area in cargo["areas"]
                        ],
                    }
                    for cargo in cargos
                ],
                "resumen": [
                    {
                        "area": fila["area"].nombre,
                        "responsable": (
                            (
                                fila["area"].responsable.get_full_name()
                                or fila["area"].responsable.email
                            )
                            if fila["area"].responsable
                            else None
                        ),
                        "matriz": informes.matriz_serializada(fila["matriz"]),
                    }
                    for fila in resumen
                ],
                "tubo": informes.resumen_tubo(delegacion),
            }
        )
