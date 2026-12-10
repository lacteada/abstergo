"""Reglas del control de acceso, compartidas por la API y el Admin."""

from django.utils import timezone

from apps.common.permisos import ADMIN, codigo_de
from apps.iot.models import Barrera, Departamento, EventoAcceso, Residente, Sensor


def es_global(usuario):
    """Quien ve y administra todos los departamentos."""
    return bool(usuario and (usuario.is_superuser or codigo_de(usuario) == ADMIN))


def residente_de(usuario):
    return Residente.objects.filter(usuario=usuario, activo=True).select_related(
        "departamento"
    ).first()


def departamentos_visibles(usuario):
    """Los departamentos que el usuario puede leer.

    Los globales ven todos; el resto, solo el suyo. Una cuenta sin residencia
    no ve ninguno (el cliente lo avisa).
    """
    if es_global(usuario):
        return Departamento.objects.all()
    residente = residente_de(usuario)
    if not residente:
        return Departamento.objects.none()
    return Departamento.objects.filter(pk=residente.departamento_id)


def puede_administrar(usuario, departamento):
    """Solo el administrador del departamento (o un rol global) escribe."""
    if es_global(usuario):
        return True
    if not departamento:
        return False
    return Residente.objects.filter(
        usuario=usuario,
        departamento=departamento,
        es_administrador=True,
        activo=True,
    ).exists()


def sensor_por_codigo(codigo):
    if not codigo:
        return None
    return Sensor.objects.filter(codigo_sensor=codigo.strip().upper()).select_related(
        "departamento", "usuario__residente"
    ).first()


def validar_acceso(codigo, departamento_id=None):
    """Valida un UID/MAC y devuelve (sensor, permitido, motivo)."""
    sensor = sensor_por_codigo(codigo)
    if sensor is None:
        return None, False, "Sensor no registrado."
    if sensor.eliminado is not None:
        return sensor, False, "Sensor dado de baja."
    if departamento_id and sensor.departamento_id != int(departamento_id):
        return sensor, False, "El sensor pertenece a otro departamento."
    if sensor.estado != Sensor.ACTIVO:
        return sensor, False, f"Sensor {sensor.get_estado_display().lower()}."
    residente = getattr(sensor.usuario, "residente", None) if sensor.usuario_id else None
    if residente and not residente.activo:
        return sensor, False, "Usuario inactivo."
    return sensor, True, "Acceso permitido."


def bloquear_sensores_de(usuario):
    """Al dar de baja al usuario, sus sensores quedan bloqueados, no se borran.

    Una tarjeta sin dueño activo no debe seguir abriendo la barrera; se conserva
    la fila para no perder el historial ni el UID.
    """
    if not usuario:
        return 0
    return (
        Sensor.objects.filter(usuario=usuario)
        .exclude(estado=Sensor.BLOQUEADO)
        .update(estado=Sensor.BLOQUEADO)
    )


def registrar_acceso(sensor, permitido, departamento=None, usuario=None, origen=None):
    if sensor is not None:
        departamento = departamento or sensor.departamento
        usuario = usuario or sensor.usuario
    return EventoAcceso.objects.create(
        departamento=departamento,
        sensor=sensor,
        usuario=usuario,
        tipo_evento=EventoAcceso.ACCESO_VALIDO if permitido else EventoAcceso.ACCESO_RECHAZADO,
        resultado=EventoAcceso.PERMITIDO if permitido else EventoAcceso.DENEGADO,
        origen=origen or (EventoAcceso.RFID if sensor else EventoAcceso.DISPOSITIVO),
    )


def barrera_de(departamento):
    barrera, _ = Barrera.objects.get_or_create(departamento=departamento)
    return barrera


def mover_barrera(departamento, abrir, auto_cierra=False):
    """Cambia el estado y deja el comando para que el NodeMCU lo lea."""
    barrera = barrera_de(departamento)
    barrera.abierta = abrir
    barrera.comando = Barrera.ABRIR if abrir else Barrera.CERRAR
    barrera.auto_cierra = auto_cierra
    barrera.save()
    return barrera


def sincronizar_barrera(departamento):
    """Cierra sola la barrera abierta por RFID tras 10 segundos."""
    barrera = barrera_de(departamento)
    if barrera.abierta and barrera.auto_cierra:
        if (timezone.now() - barrera.actualizada).total_seconds() >= 10:
            barrera.abierta = False
            barrera.comando = Barrera.CERRAR
            barrera.auto_cierra = False
            barrera.save(update_fields=["abierta", "comando", "auto_cierra", "actualizada"])
    return barrera


def accionar_barrera(departamento, abrir, usuario=None):
    """Acción manual desde la app: mueve la barrera y registra el evento."""
    barrera = mover_barrera(departamento, abrir)
    EventoAcceso.objects.create(
        departamento=departamento,
        usuario=usuario,
        tipo_evento=EventoAcceso.APERTURA_MANUAL if abrir else EventoAcceso.CIERRE_MANUAL,
        resultado=EventoAcceso.PERMITIDO,
        origen=EventoAcceso.APP if usuario else EventoAcceso.DISPOSITIVO,
    )
    return barrera
