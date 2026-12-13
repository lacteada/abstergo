"""Vistas de la API `v1`: CRUD con borrado lógico, autenticación y recuperación."""

from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.atenciones.models import Atencion
from apps.casos.models import CasoSocial
from apps.catalogos.models import Meta as MetaModel
from apps.catalogos.models import SubAtencion, TipoAtencion
from apps.ciudadanos.models import Vecino
from apps.common.delegaciones import acotar, campo_delegacion_de
from apps.common.permisos import puede
from apps.comunidad.models import Organizacion
from apps.cuentas import otp
from apps.cuentas.models import Rol
from apps.organizacion.models import Cargo, Delegacion, Territorio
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

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        tarea = self.get_object()
        if tarea.estado not in ("en_proceso", "pendiente", "ingresada"):
            return Response(
                {"detail": "Solo se cierra un compromiso abierto."}, status=400
            )
        serializer = CierreCompromisoSerializer(
            data=request.data, context={"request": request}
        )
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
        if nuevo == "realizada" and not puede(
            request.user, "validation", escritura=True
        ):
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
            return Response(
                {"detail": "Solo el verificador revisa evidencias."}, status=403
            )
        tarea = self.get_object()
        if tarea.estado != "por_verificar":
            return Response(
                {"detail": "El compromiso no está pendiente de verificación."},
                status=400,
            )
        serializer = VerificacionCompromisoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decision = serializer.validated_data["decision"]
        observacion = serializer.validated_data.get("observation") or ""
        evidencias = tarea.evidencias.exclude(estado_revision="aprobada")
        if not evidencias.exists():
            evidencias = tarea.evidencias.all()
        for evidencia in evidencias:
            Validacion.objects.create(
                evidencia=evidencia,
                verificador=request.user,
                decision=decision,
                observacion=observacion,
            )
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
        return Response(
            PerfilSerializer(request.user, context={"request": request}).data
        )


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
