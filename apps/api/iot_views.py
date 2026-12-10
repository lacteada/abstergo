"""Vistas de la API IoT: control de acceso del condominio.

La lectura se acota al departamento del residente; la escritura queda para el
administrador del departamento o un rol global. El NodeMCU usa los endpoints
`device/`, protegidos por un token compartido opcional (`IOT_DEVICE_TOKEN`).
"""

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import SAFE_METHODS, BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.iot import services
from apps.iot.models import Departamento, EventoAcceso, Residente, Sensor, UltimoUid

from .iot_serializers import (
    BarreraAccionSerializer,
    BarreraSerializer,
    DepartamentoSerializer,
    DispositivoScanSerializer,
    EventoAccesoSerializer,
    ResidenteSerializer,
    SensorSerializer,
    UltimoUidSerializer,
)


class PermisoIot(BasePermission):
    """Lee cualquier residente; escribe solo el administrador del departamento."""

    message = "Tu rol en el departamento no permite esta acción."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        departamento = obj if isinstance(obj, Departamento) else obj.departamento
        return services.puede_administrar(request.user, departamento)


class BaseIotViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, PermisoIot]


class DepartamentoViewSet(BaseIotViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer

    def get_queryset(self):
        return services.departamentos_visibles(self.request.user)

    def perform_create(self, serializer):
        if not services.es_global(self.request.user):
            raise PermissionDenied("Solo un administrador global crea departamentos.")
        serializer.save()


class ResidenteViewSet(BaseIotViewSet):
    queryset = Residente.objects.select_related("usuario", "departamento")
    serializer_class = ResidenteSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if services.es_global(self.request.user):
            return queryset
        return queryset.filter(departamento__in=services.departamentos_visibles(self.request.user))

    def perform_create(self, serializer):
        departamento = serializer.validated_data["departamento"]
        if not services.puede_administrar(self.request.user, departamento):
            raise PermissionDenied("No administras ese departamento.")
        serializer.save()

    def perform_destroy(self, instance):
        # Al quitar al residente, sus tarjetas dejan de abrir: se bloquean, no
        # se eliminan, para conservar el historial.
        services.bloquear_sensores_de(instance.usuario)
        instance.delete()


class SensorViewSet(BaseIotViewSet):
    queryset = Sensor.objects.select_related("departamento", "usuario")
    serializer_class = SensorSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        departamento = self.request.query_params.get("department")
        if departamento:
            queryset = queryset.filter(departamento_id=departamento)
        if services.es_global(self.request.user):
            return queryset
        return queryset.filter(departamento__in=services.departamentos_visibles(self.request.user))

    def perform_create(self, serializer):
        departamento = serializer.validated_data["departamento"]
        if not services.puede_administrar(self.request.user, departamento):
            raise PermissionDenied("No administras ese departamento.")
        serializer.save()


class EventoAccesoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EventoAcceso.objects.select_related("sensor", "usuario", "departamento")
    serializer_class = EventoAccesoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        departamento = self.request.query_params.get("department")
        if departamento:
            queryset = queryset.filter(departamento_id=departamento)
        if services.es_global(self.request.user):
            return queryset
        return queryset.filter(departamento__in=services.departamentos_visibles(self.request.user))


class BarreraView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, departamento_id):
        departamento = get_object_or_404(Departamento, pk=departamento_id)
        if not services.departamentos_visibles(request.user).filter(pk=departamento.pk).exists():
            raise PermissionDenied("Ese departamento no está a tu cargo.")
        return Response(BarreraSerializer(services.sincronizar_barrera(departamento)).data)

    def post(self, request, departamento_id):
        departamento = get_object_or_404(Departamento, pk=departamento_id)
        if not services.departamentos_visibles(request.user).filter(pk=departamento.pk).exists():
            raise PermissionDenied("Ese departamento no está a tu cargo.")
        accion = BarreraAccionSerializer(data=request.data)
        accion.is_valid(raise_exception=True)
        barrera = services.accionar_barrera(
            departamento,
            abrir=accion.validated_data["action"] == "open",
            usuario=request.user,
        )
        return Response(BarreraSerializer(barrera).data)


class DispositivoPermitido(BasePermission):
    """Token compartido del NodeMCU; sin token configurado, queda abierto."""

    def has_permission(self, request, view):
        esperado = getattr(settings, "IOT_DEVICE_TOKEN", "")
        if not esperado:
            return True
        return request.headers.get("X-Device-Token") == esperado


class DispositivoScanView(APIView):
    authentication_classes = []
    permission_classes = [DispositivoPermitido]

    def post(self, request):
        datos = DispositivoScanSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        sensor, permitido, motivo = services.validar_acceso(
            datos.validated_data["sensor_code"],
            datos.validated_data.get("department"),
        )
        departamento = None
        if sensor:
            departamento = sensor.departamento
        elif datos.validated_data.get("department"):
            departamento = Departamento.objects.filter(
                pk=datos.validated_data["department"]
            ).first()

        if departamento:
            UltimoUid.objects.update_or_create(
                departamento=departamento,
                defaults={"codigo": datos.validated_data["sensor_code"].strip().upper()},
            )

        services.registrar_acceso(sensor, permitido, departamento=departamento)
        if permitido and departamento:
            services.mover_barrera(departamento, True, auto_cierra=True)

        return Response(
            {
                "allowed": permitido,
                "led": "green" if permitido else "red",
                "reason": motivo,
                "barrier_open": bool(permitido),
            }
        )


class DispositivoBarreraView(APIView):
    authentication_classes = []
    permission_classes = [DispositivoPermitido]

    def get(self, request):
        departamento = get_object_or_404(
            Departamento, pk=request.query_params.get("department")
        )
        return Response(BarreraSerializer(services.sincronizar_barrera(departamento)).data)


class UltimoUidView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        departamento_id = request.query_params.get("department")
        departamento = get_object_or_404(Departamento, pk=departamento_id)
        if not services.departamentos_visibles(request.user).filter(
            pk=departamento.pk
        ).exists():
            raise PermissionDenied("Ese departamento no está a tu cargo.")
        ultimo = UltimoUid.objects.filter(departamento=departamento).first()
        datos = (
            UltimoUidSerializer(ultimo).data
            if ultimo
            else {"sensor_code": "", "occurred_at": None}
        )
        return Response(datos)
