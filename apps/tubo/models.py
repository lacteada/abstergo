"""Modelo del Tubo de trabajo: las tareas de una delegación, tipo kanban.

Cada tarea tiene un estado (las columnas del tablero) y un funcionario
responsable. El estado es el ciclo de vida de la tarea, no la vigencia del
registro, así que no se usa `ConEstado` (igual que en `Atencion`).

Cerrar un compromiso no lo da por realizado: lo deja «por verificar». Solo un
verificador, al aprobar la evidencia, lo pasa a «realizada». Si la rechaza,
vuelve a «en proceso» para rehacer.
"""

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.common.referencia import ConReferencia
from apps.common.soft_delete import BorradoLogico
from apps.common.validators import validar_texto

# Las columnas del kanban, en orden.
ESTADOS = [
    ("ingresada", "Ingresada"),
    ("pendiente", "Pendiente"),
    ("en_proceso", "En proceso"),
    ("por_verificar", "Por verificar"),
    ("realizada", "Realizada"),
]

# Estados que exigen evidencia adjunta (el cierre del compromiso).
ESTADOS_CON_EVIDENCIA = ("por_verificar", "realizada")

TIPOS = [("externo", "Externo"), ("interno", "Interno")]

# Transiciones permitidas entre estados (RF-018, RF-020).
TRANSICIONES = {
    "ingresada": {"pendiente", "en_proceso"},
    "pendiente": {"ingresada", "en_proceso"},
    "en_proceso": {"pendiente", "por_verificar"},
    "por_verificar": {"en_proceso", "realizada"},
    "realizada": {"en_proceso"},
}

# Solo el verificador (o el admin) puede aprobar el cierre. El resto de cambios
# de estado lo hace el dueño del compromiso.
TRANSICION_DE_VERIFICACION = "realizada"

# El paso hacia adelante del flujo: la acción principal de cada tarjeta.
ACCION_SIGUIENTE = {
    "ingresada": "pendiente",
    "pendiente": "en_proceso",
    "en_proceso": "por_verificar",
}

# Rótulo del botón principal, por estado.
ETIQUETAS_ACCION = {
    "pendiente": "Pasar a pendiente",
    "en_proceso": "Pasar a proceso",
    "por_verificar": "Cerrar y adjuntar",
}


class TareaTubo(ConReferencia, BorradoLogico):
    """Una tarea del tubo de trabajo de la delegación."""

    PREFIJO = "TUB"

    titulo = models.CharField("título", max_length=160, validators=[validar_texto])
    descripcion = models.TextField("descripción", blank=True)
    estado = models.CharField(
        "estado", max_length=16, choices=ESTADOS, default="ingresada"
    )
    delegacion = models.ForeignKey(
        "organizacion.Delegacion",
        on_delete=models.PROTECT,
        related_name="tareas_tubo",
        verbose_name="delegación",
    )
    territorio = models.ForeignKey(
        "organizacion.Territorio",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tareas_tubo",
        verbose_name="territorio (sector)",
    )
    tipo = models.CharField("tipo", max_length=8, choices=TIPOS, default="externo")
    solicitante = models.CharField("solicitante", max_length=160, blank=True)
    responsable = models.ForeignKey(
        "cuentas.Usuario",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tareas_tubo",
        verbose_name="funcionario responsable",
    )
    apoyo = models.ForeignKey(
        "cuentas.Usuario",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tareas_apoyo",
        verbose_name="apoyo",
    )
    vecino = models.ForeignKey(
        "ciudadanos.Vecino",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tareas_tubo",
        verbose_name="vecino",
    )
    atencion = models.ForeignKey(
        "atenciones.Atencion",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="compromisos",
        verbose_name="atención de origen",
    )
    carta = models.ForeignKey(
        "tubo.Carta",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="compromisos",
        verbose_name="carta de origen",
    )
    avance = models.PositiveIntegerField("avance (%)", default=0)
    fecha_ingreso = models.DateTimeField("fecha de ingreso", default=timezone.now)
    fecha_compromiso = models.DateField("fecha de compromiso", null=True, blank=True)
    orden = models.PositiveIntegerField("orden", default=0)
    # RF-020: si el compromiso tiene meta, aprobarlo alimenta ese indicador.
    meta_indicador = models.ForeignKey(
        "sgr.MetaIndicador",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="compromisos",
        verbose_name="meta de indicador",
    )
    # Concurrencia optimista (RF-034/RNF-003/CA-08). Cambia en cada guardado.
    version = models.PositiveIntegerField("versión", default=1)

    class Meta:
        verbose_name = "compromiso"
        verbose_name_plural = "compromisos"
        ordering = ["orden", "-fecha_ingreso"]

    def __str__(self):
        return self.titulo

    def clean(self):
        # Sin responsable ni fecha no se guarda (RF-017).
        if not self.responsable_id:
            raise ValidationError(
                {"responsable": "Toda tarea necesita un funcionario responsable."}
            )
        if not self.fecha_compromiso:
            raise ValidationError(
                {"fecha_compromiso": "Toda tarea necesita una fecha de compromiso."}
            )

    def puede_pasar_a(self, estado):
        """Si el cambio de estado respeta las transiciones permitidas."""
        return estado == self.estado or estado in TRANSICIONES.get(self.estado, set())

    def puede_gestionarse_por(self, usuario):
        """Un funcionario solo mueve, cierra o edita sus propios compromisos."""
        from apps.common.permisos import FUNCIONARIO, codigo_de

        return codigo_de(usuario) != FUNCIONARIO or self.responsable_id == usuario.pk

    @property
    def puede_cerrarse(self):
        """Si la tabla puede ofrecer la acción de cierre con evidencia."""
        return self.estado == "en_proceso"

    @property
    def accion_destino(self):
        """El estado que propone el botón principal de la tarjeta del tablero."""
        return ACCION_SIGUIENTE.get(self.estado, "")

    @property
    def accion_etiqueta(self):
        return ETIQUETAS_ACCION.get(self.accion_destino, "")

    @property
    def exige_evidencia(self):
        """¿El paso siguiente requiere adjuntar evidencia? (cierre del compromiso)"""
        return self.accion_destino in ESTADOS_CON_EVIDENCIA

    @property
    def evidencia_aprobada(self):
        return self.evidencias.filter(estado_revision="aprobada").exists()

    @property
    def ticket_abierto(self):
        """Compromiso abierto: todavía en manos del funcionario."""
        return self.estado in ("ingresada", "pendiente", "en_proceso")

    @property
    def vencida(self):
        """Si la fecha de compromiso ya pasó y la tarea sigue abierta (RF-019)."""
        if not self.fecha_compromiso or self.estado == "realizada":
            return False
        return self.fecha_compromiso < timezone.localdate()

    @property
    def dias_atraso(self):
        if not self.vencida:
            return 0
        return (timezone.localdate() - self.fecha_compromiso).days

    @property
    def ultima_nota(self):
        """La última nota no vacía del historial, para la tarjeta."""
        for cambio in self.historial.all():
            if cambio.motivo:
                return cambio.motivo
        return ""

    def save(self, *args, **kwargs):
        anterior = None
        if self.pk:
            anterior = (
                type(self)
                .objects.filter(pk=self.pk)
                .values_list("estado", flat=True)
                .first()
            )
        # La versión sube incluso cuando el cambio viene por `update_fields`
        # (estado, responsable): así dos operaciones simultáneas no se pisan.
        self.version = (self.version or 0) + 1
        if kwargs.get("update_fields"):
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"version"}
        super().save(*args, **kwargs)
        if anterior is not None and anterior != self.estado:
            HistorialEstado.objects.create(
                tarea=self,
                anterior=anterior,
                estado=self.estado,
                usuario=getattr(self, "_usuario_cambio", None),
                motivo=getattr(self, "_motivo_cambio", "")[:200],
            )


class HistorialEstado(ConReferencia, BorradoLogico):
    """El registro de cada cambio de estado de una tarea (RF-018)."""

    PREFIJO = "HIS"

    tarea = models.ForeignKey(
        TareaTubo, on_delete=models.PROTECT, related_name="historial", verbose_name="tarea"
    )
    anterior = models.CharField("estado anterior", max_length=16, choices=ESTADOS)
    estado = models.CharField("estado nuevo", max_length=16, choices=ESTADOS)
    usuario = models.ForeignKey(
        "cuentas.Usuario",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="historial_tubo",
        verbose_name="usuario",
    )
    fecha = models.DateTimeField("fecha", default=timezone.now)
    motivo = models.CharField("motivo", max_length=200, blank=True)

    class Meta:
        verbose_name = "cambio de estado"
        verbose_name_plural = "cambios de estado"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.tarea} · {self.anterior} → {self.estado}"


class Carta(ConReferencia, BorradoLogico):
    """Correspondencia con su seguimiento (RF-054)."""

    PREFIJO = "CAR"

    ESTADOS = [
        ("en_proceso", "En proceso"),
        ("aprobada", "Aprobada"),
        ("finalizada", "Finalizada"),
        ("no_aplica", "No aplica"),
    ]
    DESTINATARIOS = [("alcaldesa", "Alcaldesa"), ("delegado", "Delegado")]
    TIPOS = [
        ("correspondencia", "Correspondencia"),
        ("felicitacion", "Felicitación"),
        ("regano", "Regaño"),
    ]

    asunto = models.CharField("asunto", max_length=200, validators=[validar_texto])
    tipo = models.CharField(
        "tipo", max_length=16, choices=TIPOS, default="correspondencia"
    )
    correlativo = models.PositiveIntegerField("correlativo", null=True, blank=True)
    destinatario = models.CharField(
        "destinatario", max_length=10, choices=DESTINATARIOS, default="delegado"
    )
    remitente = models.CharField("remitente", max_length=160, blank=True)
    contacto = models.CharField("contacto", max_length=120, blank=True)
    fecha = models.DateField("fecha", default=timezone.localdate)
    encargado = models.ForeignKey(
        "cuentas.Usuario",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="cartas",
        verbose_name="encargado de seguimiento",
    )
    delegacion = models.ForeignKey(
        "organizacion.Delegacion",
        on_delete=models.PROTECT,
        related_name="cartas",
        verbose_name="delegación",
    )
    estado = models.CharField(
        "estado", max_length=12, choices=ESTADOS, default="en_proceso"
    )
    observacion = models.TextField("observación", blank=True)

    class Meta:
        verbose_name = "carta"
        verbose_name_plural = "cartas"
        ordering = ["-fecha", "-pk"]

    def __str__(self):
        return f"{self.referencia} · {self.asunto}"
