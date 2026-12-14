"""Consulta de permisos: la unión de rol y cargo."""

from .cargos import MATRIZ_CARGO
from .roles import ADMIN, ALCANCE_GLOBAL, MATRIZ

# Modelo -> módulo. Las vistas web no repiten la asignación: la derivan del
# modelo que ya declaran.
MODELO_A_MODULO = {
    "Atencion": "cases",
    "Vecino": "neighbors",
    "Delegacion": "delegations",
    "Territorio": "territories",
    "CasoSocial": "social_cases",
    "Llamada": "cases",
    "Comentario": "comments",
    "Alerta": "alerts",
    "Cargo": "positions",
    "Meta": "goals",
    "TipoAtencion": "attention_types",
    "SubAtencion": "attention_subtypes",
    "Usuario": "users",
    "Rol": "roles",
    "Organizacion": "community",
    "Periodo": "sgr",
    "Area": "sgr",
    "Indicador": "sgr",
    "MetaIndicador": "sgr",
    "RegistroGestion": "sgr_records",
    "AjusteConducta": "sgr_adjustments",
    "Ausencia": "sgr_adjustments",
    "TareaTubo": "tasks",
    "Carta": "tasks",
    "Evidencia": "evidence",
    "Validacion": "validation",
    "Departamento": "iot",
    "Residente": "iot",
    "Sensor": "iot",
    "EventoAcceso": "iot",
    "Barrera": "iot",
    "ActividadTratamiento": "compliance",
    "SolicitudTitular": "compliance",
    "Consentimiento": "compliance",
    "IncidenteSeguridad": "compliance",
}


def codigo_de(usuario):
    """El código de rol del usuario. El superusuario cuenta como `admin`."""
    if not usuario or not getattr(usuario, "is_authenticated", False):
        return None
    if usuario.is_superuser:
        return ADMIN
    return usuario.rol.codigo if usuario.rol_id else None


def cargo_de(usuario):
    """El código de cargo del usuario, o None si no tiene."""
    if not usuario or not getattr(usuario, "is_authenticated", False):
        return None
    return usuario.cargo.codigo if getattr(usuario, "cargo_id", None) else None


def puede(usuario, modulo, escritura=False):
    """¿El usuario puede leer (o escribir) ese módulo?

    Concede el rol **o** el cargo. Así un cargo de la delegación amplía lo que
    ya permite el rol, sin ramificar por rol en ningún otro lugar.
    """
    clave = "write" if escritura else "read"
    if codigo_de(usuario) in MATRIZ.get(modulo, {}).get(clave, set()):
        return True
    return cargo_de(usuario) in MATRIZ_CARGO.get(modulo, {}).get(clave, set())


def modulo_de(modelo):
    """El módulo de un modelo, o None si no está mapeado."""
    return MODELO_A_MODULO.get(modelo.__name__) if modelo else None


def alcance_global(usuario):
    """¿El rol del usuario ve por encima de las delegaciones?

    Admin y coordinador no se acotan a un territorio: ven todos los registros.
    El resto trabaja solo con las delegaciones que tiene autorizadas.
    """
    return codigo_de(usuario) in ALCANCE_GLOBAL


def modulos_de(usuario, escritura=False):
    """Los módulos que el usuario puede leer (o escribir), por rol y por cargo."""
    clave = "write" if escritura else "read"
    modulos = set()
    codigo = codigo_de(usuario)
    if codigo:
        modulos |= {m for m, p in MATRIZ.items() if codigo in p[clave]}
    cargo = cargo_de(usuario)
    if cargo:
        modulos |= {m for m, p in MATRIZ_CARGO.items() if cargo in p[clave]}
    return modulos
