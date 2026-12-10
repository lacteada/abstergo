"""Control de acceso del condominio con tecnología RFID (evaluación IoT).

El modelo replica la estructura sugerida por la pauta: departamentos, usuarios
(residentes con rol dentro del departamento), sensores RFID y eventos de
acceso. La barrera guarda su último estado para que la app y el NodeMCU lo
consulten.
"""

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.common.referencia import ConReferencia
from apps.common.soft_delete import BorradoLogico
from apps.common.validators import validar_catalogo


class Departamento(ConReferencia, BorradoLogico):
    """Una unidad del condominio. Agrupa residentes, sensores y eventos."""

    PREFIJO = "DEP"

    numero = models.CharField("número", max_length=10)
    torre = models.CharField("torre", max_length=10, blank=True)
    piso = models.CharField("piso", max_length=10, blank=True)
    condominio = models.CharField(
        "condominio", max_length=80, blank=True, validators=[validar_catalogo]
    )

    class Meta:
        verbose_name = "departamento"
        verbose_name_plural = "departamentos"
        ordering = ["torre", "numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["condominio", "torre", "numero"],
                name="iot_departamento_unico",
            )
        ]

    def __str__(self):
        partes = [p for p in (self.torre, self.numero) if p]
        return " · ".join(partes) or f"Departamento {self.pk}"

    @property
    def administrador(self):
        residente = self.residentes.filter(
            es_administrador=True, activo=True
        ).select_related("usuario").first()
        return residente.usuario if residente else None


class Residente(models.Model):
    """Vínculo entre una cuenta del sistema y un departamento.

    Un usuario pertenece a un solo departamento. Exactamente uno de sus
    residentes activos puede ser administrador; el resto opera la app.
    """

    usuario = models.OneToOneField(
        "cuentas.Usuario",
        on_delete=models.CASCADE,
        related_name="residente",
        verbose_name="usuario",
    )
    departamento = models.ForeignKey(
        Departamento,
        on_delete=models.CASCADE,
        related_name="residentes",
        verbose_name="departamento",
    )
    es_administrador = models.BooleanField("es administrador", default=False)
    activo = models.BooleanField("activo", default=True)
    creado = models.DateTimeField("creado", auto_now_add=True)

    class Meta:
        verbose_name = "residente"
        verbose_name_plural = "residentes"
        ordering = ["departamento", "usuario"]

    def __str__(self):
        return f"{self.usuario} · {self.departamento}"

    def clean(self):
        if not (self.es_administrador and self.activo):
            return
        otros = Residente.objects.filter(
            departamento=self.departamento, es_administrador=True, activo=True
        ).exclude(pk=self.pk)
        if otros.exists():
            raise ValidationError(
                {"es_administrador": "El departamento ya tiene un administrador activo."}
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Sensor(ConReferencia, BorradoLogico):
    """Tarjeta o llavero RFID, identificado por su UID/MAC."""

    PREFIJO = "SEN"

    LLAVERO = "llavero"
    TARJETA = "tarjeta"
    TIPOS = [(LLAVERO, "Llavero"), (TARJETA, "Tarjeta")]

    ACTIVO = "activo"
    INACTIVO = "inactivo"
    PERDIDO = "perdido"
    BLOQUEADO = "bloqueado"
    ESTADOS = [
        (ACTIVO, "Activo"),
        (INACTIVO, "Inactivo"),
        (PERDIDO, "Perdido"),
        (BLOQUEADO, "Bloqueado"),
    ]

    codigo_sensor = models.CharField("código UID/MAC", max_length=40, unique=True)
    tipo = models.CharField("tipo", max_length=10, choices=TIPOS, default=TARJETA)
    estado = models.CharField("estado", max_length=10, choices=ESTADOS, default=ACTIVO)
    departamento = models.ForeignKey(
        Departamento,
        on_delete=models.PROTECT,
        related_name="sensores",
        verbose_name="departamento",
    )
    usuario = models.ForeignKey(
        "cuentas.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sensores",
        verbose_name="usuario",
    )
    fecha_alta = models.DateField("fecha de alta", default=timezone.localdate)
    fecha_baja = models.DateField("fecha de baja", null=True, blank=True)

    class Meta:
        verbose_name = "sensor"
        verbose_name_plural = "sensores"
        ordering = ["departamento", "codigo_sensor"]

    def __str__(self):
        return f"{self.referencia} · {self.codigo_sensor}"

    def clean(self):
        residente = getattr(self.usuario, "residente", None) if self.usuario_id else None
        if residente and residente.departamento_id != self.departamento_id:
            raise ValidationError(
                {"usuario": "El usuario pertenece a otro departamento."}
            )

    def save(self, *args, **kwargs):
        if self.codigo_sensor:
            self.codigo_sensor = self.codigo_sensor.strip().upper()
        super().save(*args, **kwargs)


class EventoAcceso(models.Model):
    """Bitácora de accesos y acciones manuales sobre la barrera."""

    ACCESO_VALIDO = "acceso_valido"
    ACCESO_RECHAZADO = "acceso_rechazado"
    APERTURA_MANUAL = "apertura_manual"
    CIERRE_MANUAL = "cierre_manual"
    TIPOS = [
        (ACCESO_VALIDO, "Acceso válido"),
        (ACCESO_RECHAZADO, "Acceso rechazado"),
        (APERTURA_MANUAL, "Apertura manual"),
        (CIERRE_MANUAL, "Cierre manual"),
    ]

    PERMITIDO = "permitido"
    DENEGADO = "denegado"
    RESULTADOS = [(PERMITIDO, "Permitido"), (DENEGADO, "Denegado")]

    RFID = "rfid"
    APP = "app"
    DISPOSITIVO = "dispositivo"
    ORIGENES = [(RFID, "RFID"), (APP, "App"), (DISPOSITIVO, "Dispositivo")]

    departamento = models.ForeignKey(
        Departamento,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="eventos",
        verbose_name="departamento",
    )
    sensor = models.ForeignKey(
        Sensor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="eventos",
        verbose_name="sensor",
    )
    usuario = models.ForeignKey(
        "cuentas.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="eventos_acceso",
        verbose_name="usuario",
    )
    tipo_evento = models.CharField("tipo de evento", max_length=20, choices=TIPOS)
    resultado = models.CharField(
        "resultado", max_length=10, choices=RESULTADOS, default=PERMITIDO
    )
    origen = models.CharField("origen", max_length=12, choices=ORIGENES, default=RFID)
    fecha_hora = models.DateTimeField("fecha y hora", auto_now_add=True)

    class Meta:
        verbose_name = "evento de acceso"
        verbose_name_plural = "eventos de acceso"
        ordering = ["-fecha_hora", "-pk"]

    def __str__(self):
        return f"{self.get_tipo_evento_display()} · {self.fecha_hora:%d-%m-%Y %H:%M}"


class Barrera(models.Model):
    """Estado de la barrera de un departamento y último comando para el NodeMCU."""

    ABRIR = "abrir"
    CERRAR = "cerrar"
    COMANDOS = [("", "Sin comando"), (ABRIR, "Abrir"), (CERRAR, "Cerrar")]

    departamento = models.OneToOneField(
        Departamento,
        on_delete=models.CASCADE,
        related_name="barrera",
        verbose_name="departamento",
    )
    abierta = models.BooleanField("abierta", default=False)
    auto_cierra = models.BooleanField("cierra automáticamente", default=False)
    comando = models.CharField(
        "último comando", max_length=10, choices=COMANDOS, blank=True, default=""
    )
    actualizada = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "barrera"
        verbose_name_plural = "barreras"

    def __str__(self):
        return f"Barrera {self.departamento} · {'abierta' if self.abierta else 'cerrada'}"


class UltimoUid(models.Model):
    """Último UID leído por el NodeMCU, para el alta de sensores sin teclear."""

    departamento = models.OneToOneField(
        Departamento,
        on_delete=models.CASCADE,
        related_name="ultimo_uid",
        verbose_name="departamento",
    )
    codigo = models.CharField("código UID", max_length=40, blank=True)
    actualizado = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "último UID"
        verbose_name_plural = "últimos UID"

    def __str__(self):
        return f"{self.departamento} · {self.codigo}"
