"""Serializers de la API IoT: el contrato va en inglés, el dominio en español."""

from rest_framework import serializers

from apps.cuentas.models import Usuario
from apps.iot.models import Barrera, Departamento, EventoAcceso, Residente, Sensor, UltimoUid

from .serializers import CodigoVisibleMixin


class DepartamentoSerializer(CodigoVisibleMixin, serializers.ModelSerializer):
    number = serializers.CharField(source="numero", max_length=10)
    tower = serializers.CharField(
        source="torre", max_length=10, allow_blank=True, required=False
    )
    floor = serializers.CharField(
        source="piso", max_length=10, allow_blank=True, required=False
    )
    condominium = serializers.CharField(
        source="condominio", max_length=80, allow_blank=True, required=False
    )
    administrator = serializers.SerializerMethodField()
    residents_count = serializers.SerializerMethodField()

    class Meta:
        model = Departamento
        fields = [
            "id",
            "reference_code",
            "number",
            "tower",
            "floor",
            "condominium",
            "administrator",
            "residents_count",
        ]

    def get_administrator(self, obj):
        administrador = obj.administrador
        if not administrador:
            return None
        return administrador.get_full_name() or administrador.email

    def get_residents_count(self, obj) -> int:
        return obj.residentes.filter(activo=True).count()


class ResidenteSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        source="usuario", queryset=Usuario.vigentes(), required=False
    )
    # Alta por correo: evita que el administrador del departamento necesite ver
    # el padrón completo de cuentas, que exige un rol global.
    email = serializers.EmailField(write_only=True, required=False)
    department = serializers.PrimaryKeyRelatedField(
        source="departamento", queryset=Departamento.objects.all()
    )
    is_admin = serializers.BooleanField(source="es_administrador", required=False)
    active = serializers.BooleanField(source="activo", required=False)
    user_email = serializers.CharField(source="usuario.email", read_only=True)
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = Residente
        fields = [
            "id",
            "user",
            "email",
            "user_email",
            "user_name",
            "department",
            "is_admin",
            "active",
        ]

    def get_user_name(self, obj) -> str:
        return obj.usuario.get_full_name() or obj.usuario.email or ""

    def validate(self, datos):
        correo = datos.pop("email", None)
        usuario = datos.get("usuario")

        if not usuario and not self.instance:
            if not correo:
                raise serializers.ValidationError(
                    {"email": "Indique el correo de una cuenta existente."}
                )
            usuario = Usuario.vigentes().filter(email__iexact=correo.strip().lower()).first()
            if usuario is None:
                raise serializers.ValidationError(
                    {"email": "No existe una cuenta con ese correo."}
                )
            datos["usuario"] = usuario

        if not self.instance and usuario and Residente.objects.filter(usuario=usuario).exists():
            raise serializers.ValidationError(
                {"email": "Esa cuenta ya pertenece a un departamento."}
            )

        departamento = datos.get("departamento", getattr(self.instance, "departamento", None))
        es_admin = datos.get("es_administrador", getattr(self.instance, "es_administrador", False))
        activo = datos.get("activo", getattr(self.instance, "activo", True))
        if es_admin and activo and departamento:
            repetidos = Residente.objects.filter(
                departamento=departamento, es_administrador=True, activo=True
            )
            if self.instance:
                repetidos = repetidos.exclude(pk=self.instance.pk)
            if repetidos.exists():
                raise serializers.ValidationError(
                    {"is_admin": "El departamento ya tiene un administrador activo."}
                )
        return datos


class SensorSerializer(CodigoVisibleMixin, serializers.ModelSerializer):
    sensor_code = serializers.CharField(source="codigo_sensor", max_length=40)
    kind = serializers.ChoiceField(source="tipo", choices=Sensor.TIPOS)
    status = serializers.ChoiceField(source="estado", choices=Sensor.ESTADOS)
    department = serializers.PrimaryKeyRelatedField(
        source="departamento", queryset=Departamento.objects.all()
    )
    user = serializers.PrimaryKeyRelatedField(
        source="usuario",
        queryset=Usuario.vigentes(),
        allow_null=True,
        required=False,
    )
    activated_at = serializers.DateField(source="fecha_alta", required=False)
    deactivated_at = serializers.DateField(
        source="fecha_baja", allow_null=True, required=False
    )
    user_name = serializers.SerializerMethodField()
    department_label = serializers.SerializerMethodField()

    class Meta:
        model = Sensor
        fields = [
            "id",
            "reference_code",
            "sensor_code",
            "kind",
            "status",
            "department",
            "department_label",
            "user",
            "user_name",
            "activated_at",
            "deactivated_at",
        ]

    def validate_sensor_code(self, valor):
        codigo = valor.strip().upper()
        repetidos = Sensor.objects.filter(codigo_sensor=codigo)
        if self.instance:
            repetidos = repetidos.exclude(pk=self.instance.pk)
        if repetidos.exists():
            raise serializers.ValidationError("Ese código ya está registrado.")
        return codigo

    def validate(self, datos):
        departamento = datos.get(
            "departamento", getattr(self.instance, "departamento", None)
        )
        usuario = datos.get("usuario", getattr(self.instance, "usuario", None))
        residente = getattr(usuario, "residente", None) if usuario else None
        if residente and departamento and residente.departamento_id != departamento.pk:
            raise serializers.ValidationError(
                {"user": "El usuario pertenece a otro departamento."}
            )
        return datos

    def get_user_name(self, obj) -> str | None:
        if not obj.usuario:
            return None
        return obj.usuario.get_full_name() or obj.usuario.email

    def get_department_label(self, obj) -> str:
        return str(obj.departamento)


class EventoAccesoSerializer(serializers.ModelSerializer):
    sensor_code = serializers.SerializerMethodField()
    user = serializers.PrimaryKeyRelatedField(source="usuario", read_only=True)
    user_name = serializers.SerializerMethodField()
    department = serializers.IntegerField(source="departamento_id", read_only=True)
    event_type = serializers.CharField(source="tipo_evento", read_only=True)
    result = serializers.CharField(source="resultado", read_only=True)
    source = serializers.CharField(source="origen", read_only=True)
    occurred_at = serializers.DateTimeField(source="fecha_hora", read_only=True)

    class Meta:
        model = EventoAcceso
        fields = [
            "id",
            "sensor",
            "sensor_code",
            "user",
            "user_name",
            "department",
            "event_type",
            "result",
            "source",
            "occurred_at",
        ]

    def get_sensor_code(self, obj) -> str | None:
        return obj.sensor.codigo_sensor if obj.sensor_id else None

    def get_user_name(self, obj) -> str | None:
        if not obj.usuario_id:
            return None
        return obj.usuario.get_full_name() or obj.usuario.email


class BarreraSerializer(serializers.ModelSerializer):
    department = serializers.IntegerField(source="departamento_id", read_only=True)
    is_open = serializers.BooleanField(source="abierta", read_only=True)
    command = serializers.CharField(source="comando", read_only=True)
    updated_at = serializers.DateTimeField(source="actualizada", read_only=True)

    class Meta:
        model = Barrera
        fields = ["department", "is_open", "command", "updated_at"]


class UltimoUidSerializer(serializers.ModelSerializer):
    department = serializers.IntegerField(source="departamento_id", read_only=True)
    sensor_code = serializers.CharField(source="codigo", read_only=True)
    occurred_at = serializers.DateTimeField(source="actualizado", read_only=True)

    class Meta:
        model = UltimoUid
        fields = ["department", "sensor_code", "occurred_at"]


class DispositivoScanSerializer(serializers.Serializer):
    sensor_code = serializers.CharField(max_length=40)
    department = serializers.IntegerField(required=False, allow_null=True)


class BarreraAccionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["open", "close"])
