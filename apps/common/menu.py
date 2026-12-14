"""El menú del sistema, en un solo lugar.

La misma estructura alimenta el sidebar y las acciones del panel, así el menú
no se puede desincronizar: cada ítem declara el módulo que lo habilita y quién
no lo lee no lo ve. La clave de sección marca el ítem activo.
"""

from django.urls import reverse

from apps.common.permisos import (
    ADMIN,
    COORDINADOR,
    DELEGADO,
    FUNCIONARIO,
    codigo_de,
    puede,
)

# (título, ruta de la url, módulo, clave de sección)
TRABAJO = [
    ("Resumen", "panel:delegacion", "tasks", "delegacion_dashboard"),
    ("Tubo de trabajo", "tubo:tablero", "tasks", "tubo"),
    ("Por verificar", "tubo:por_verificar", "validation", "tubo_verificar"),
    ("Actividades", "sgr:registros", "sgr_records", "sgr_registros"),
    ("Evidencias", "sgr:evidencias", "evidence", "sgr_evidencias"),
    ("Semáforo", "sgr:tablero", "sgr", "sgr_tablero"),
    ("Metas por cargo", "sgr:metas_por_cargo", "sgr_records", "sgr_metas_cargo"),
    ("Alertas", "sgr:alertas", "alerts", "sgr_alertas"),
    ("Mi ficha", "panel:funcionario", "sgr_records", "funcionario_dashboard"),
]

ATENCION = [
    ("Atenciones", "atenciones:listado", "cases", "atenciones"),
    ("Casos sociales", "casos:casos", "social_cases", "casos"),
    ("Organizaciones", "comunidad:organizaciones", "community", "organizaciones"),
    ("Cartas", "tubo:cartas", "tasks", "tubo_cartas"),
]

DATOS = [
    ("Delegaciones", "organizacion:delegaciones", "delegations", "delegaciones"),
    ("Territorios", "organizacion:territorios", "territories", "territorios"),
    ("Cargos", "organizacion:cargos", "positions", "cargos"),
    ("Vecinos", "ciudadanos:vecinos", "neighbors", "vecinos"),
    ("Usuarios", "cuentas:usuarios", "users", "usuarios"),
    ("Roles", "cuentas:roles", "roles", "roles"),
]

MAS = [
    ("Configuración del período", "panel:periodo", "sgr", "periodo_dashboard"),
    ("Períodos", "sgr:periodos", "sgr", "sgr_periodos"),
    ("Áreas", "sgr:areas", "sgr", "sgr_areas"),
    ("Indicadores", "sgr:indicadores", "sgr", "sgr_indicadores"),
    ("Metas SGR", "sgr:metas", "sgr", "sgr_metas"),
    ("Metas de delegación", "catalogos:metas", "goals", "metas"),
    ("Evidencia de calidad", "calidad", "quality", "calidad"),
    (
        "Solicitudes del titular",
        "cumplimiento:solicitudes",
        "compliance",
        "cumplimiento_solicitudes",
    ),
    (
        "Consentimientos",
        "cumplimiento:consentimientos",
        "compliance",
        "cumplimiento_consentimientos",
    ),
]

# Cuatro secciones como máximo, en el orden en que trabaja la delegación:
# primero el día a día, después la atención al vecino, los datos base y el resto.
GRUPOS = [
    ("trabajo", "Trabajo diario", TRABAJO),
    ("atencion", "Atención al vecino", ATENCION),
    ("datos", "Datos base", DATOS),
    ("mas", "Más", MAS),
]


def _items(usuario, definicion):
    """Los ítems que el usuario puede leer, ya resueltos a su URL.

    Además del módulo de lectura, cada ítem puede exigir una condición de rol:
    “Por verificar” solo aparece a quien puede decidir, y las fichas personales
    no se muestran a quien no tiene una. Así el menú no ofrece callejones sin
    salida ni pantallas vacías.
    """
    items = []
    for titulo, ruta, modulo, seccion in definicion:
        if not puede(usuario, modulo):
            continue
        if seccion == "tubo_verificar" and not puede(usuario, "validation", escritura=True):
            continue
        if seccion == "funcionario_dashboard" and codigo_de(usuario) == DELEGADO:
            continue
        if seccion == "delegacion_dashboard" and codigo_de(usuario) == FUNCIONARIO:
            continue
        if seccion == "sgr_metas_cargo" and codigo_de(usuario) not in {
            ADMIN,
            COORDINADOR,
            DELEGADO,
            FUNCIONARIO,
        }:
            continue
        items.append(
            {
                "titulo": titulo,
                "url": reverse(ruta),
                "seccion": seccion,
            }
        )
    return items


def menu_de(usuario):
    """Los grupos del menú con los ítems que el usuario puede leer."""
    grupos = []
    for clave, titulo, definicion in GRUPOS:
        items = _items(usuario, definicion)
        if items:
            grupos.append(
                {
                    "clave": clave,
                    "titulo": titulo,
                    "items": items,
                }
            )
    return grupos
