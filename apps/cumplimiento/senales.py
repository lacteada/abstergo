"""Auditoría central: toda escritura deja su rastro, sin llamarla vista por vista.

Se engancha con señales de Django. En `pre_save` se guarda el estado anterior;
en `post_save` se compara y se escribe el valor anterior y el nuevo; en
`post_delete` se registra el borrado. El usuario y la IP salen de la petición
en curso (`apps.common.actual`), así las vistas no repiten la llamada.

Solo se audita cuando hay una petición: las cargas de datos y las migraciones
no ensucian la bitácora.
"""

from django.apps import apps as django_apps
from django.db.models.signals import post_delete, post_save, pre_save

from apps.common import actual
from apps.cumplimiento.models import RegistroAuditoria

# Entidades de negocio y de configuración que dejan rastro. Se nombran por
# "app.Model" para no importar modelos antes de que las apps estén listas.
AUDITADOS = (
    "organizacion.Delegacion",
    "organizacion.Cargo",
    "organizacion.Territorio",
    "cuentas.Rol",
    "ciudadanos.Vecino",
    "atenciones.Atencion",
    "casos.CasoSocial",
    "casos.Llamada",
    "comunidad.Organizacion",
    "sgr.Periodo",
    "sgr.Area",
    "sgr.Indicador",
    "sgr.MetaIndicador",
    "sgr.RegistroGestion",
    "sgr.AjusteConducta",
    "sgr.Ausencia",
    "sgr.Evidencia",
    "sgr.Validacion",
    "sgr.Comentario",
    "sgr.Alerta",
    "tubo.TareaTubo",
    "tubo.Carta",
    "cumplimiento.ActividadTratamiento",
    "cumplimiento.SolicitudTitular",
    "cumplimiento.Consentimiento",
    "cumplimiento.IncidenteSeguridad",
)

# Campos que no aportan a la explicación o cambian solos.
IGNORADOS = {
    "id",
    "version",
    "snapshot_reglas",
    "fecha",
    "fecha_ingreso",
    "creado",
    "actualizado",
}


def _conectar():
    for etiqueta in AUDITADOS:
        try:
            modelo = django_apps.get_model(etiqueta)
        except LookupError:
            continue
        pre_save.connect(
            _recoger_anterior, sender=modelo, dispatch_uid=f"audita-pre-{etiqueta}"
        )
        post_save.connect(
            _registrar_alta_o_edicion,
            sender=modelo,
            dispatch_uid=f"audita-{etiqueta}",
        )
        post_delete.connect(
            _registrar_borrado,
            sender=modelo,
            dispatch_uid=f"audita-del-{etiqueta}",
        )


def _texto(valor):
    if valor is None:
        return ""
    if hasattr(valor, "isoformat"):
        return valor.isoformat()
    return str(valor)


def _valores(instancia):
    """Los campos concretos de la fila, con el nombre que se muestra."""
    valores = {}
    for campo in instancia._meta.concrete_fields:
        if campo.attname in IGNORADOS:
            continue
        valores[campo.attname] = _texto(getattr(instancia, campo.attname, None))
    return valores


def _etiqueta_campo(instancia, attname):
    for campo in instancia._meta.concrete_fields:
        if campo.attname == attname:
            return str(campo.verbose_name)
    return attname


def _diferencias(instancia, antes, ahora):
    cambios = []
    for attname, valor in ahora.items():
        previo = antes.get(attname, "")
        if previo != valor:
            etiqueta = _etiqueta_campo(instancia, attname)
            cambios.append(f"{etiqueta}: {previo or '—'} → {valor or '—'}")
    return cambios


def _recoger_anterior(sender, instance, **kwargs):
    if not instance.pk:
        instance._auditoria_antes = {}
        return
    gestor = getattr(sender, "todos", sender.objects)
    anterior = gestor.filter(pk=instance.pk).first()
    instance._auditoria_antes = _valores(anterior) if anterior is not None else {}


def _escribir(peticion, accion, instancia, detalle):
    usuario = getattr(peticion, "user", None)
    if usuario is not None and not getattr(usuario, "is_authenticated", False):
        usuario = None
    from apps.cumplimiento.auditoria import ip_de

    RegistroAuditoria.objects.create(
        usuario=usuario,
        accion=accion,
        tabla=instancia._meta.label,
        objeto_id=str(instancia.pk or ""),
        ip=ip_de(peticion),
        detalle=detalle[:200],
    )


def _registrar_alta_o_edicion(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    if getattr(instance, "_auditoria_omitir", False):
        instance._auditoria_omitir = False
        return
    peticion = actual.peticion()
    if peticion is None:
        return
    antes = getattr(instance, "_auditoria_antes", {})
    if created:
        accion = RegistroAuditoria.CREAR
        detalle = getattr(instance, "_auditoria_detalle", "") or "Alta de registro."
    else:
        accion = RegistroAuditoria.EDITAR
        cambios = _diferencias(instance, antes, _valores(instance))
        partes = [
            getattr(instance, "_auditoria_detalle", ""),
            ", ".join(cambios[:4]),
        ]
        detalle = " · ".join(parte for parte in partes if parte) or "Sin cambios de valor."
    _escribir(peticion, accion, instance, detalle)
    instance._auditoria_antes = {}


def _registrar_borrado(sender, instance, **kwargs):
    peticion = actual.peticion()
    if peticion is None:
        return
    _escribir(
        peticion,
        RegistroAuditoria.ELIMINAR,
        instance,
        getattr(instance, "_auditoria_detalle", "") or "Eliminación definitiva.",
    )


def conectar():
    _conectar()
