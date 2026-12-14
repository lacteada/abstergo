"""Bitácora de auditoría.

Las escrituras las registra la auditoría central (`apps.cumplimiento.senales`);
acá quedan los eventos que no son un `save()` del modelo: lecturas y
exportaciones. Si no se pasa petición, se usa la que está en curso.
"""

from apps.common import actual
from apps.cumplimiento.models import RegistroAuditoria


def ip_de(request):
    """La IP del cliente, mirando primero la cabecera del proxy."""
    if request is None:
        return None
    reenviada = request.META.get("HTTP_X_FORWARDED_FOR")
    if reenviada:
        return reenviada.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR") or None


def registrar(request=None, accion="crear", objeto=None, detalle=""):
    request = request or actual.peticion()
    usuario = getattr(request, "user", None) if request is not None else None
    if usuario is not None and not getattr(usuario, "is_authenticated", False):
        usuario = None
    RegistroAuditoria.objects.create(
        usuario=usuario,
        accion=accion,
        tabla=objeto._meta.label if objeto is not None else "",
        objeto_id=str(getattr(objeto, "pk", "") or ""),
        ip=ip_de(request),
        detalle=detalle or "",
    )
