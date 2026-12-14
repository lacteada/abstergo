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
from apps.common.shells import shell_de

# (título, ruta de la url, módulo, clave de sección)
TRABAJO = [
    ("Tablero de la delegación", "panel:delegacion", "tasks", "delegacion_dashboard"),
    ("Mi ficha", "panel:funcionario", "sgr_records", "funcionario_dashboard"),
    ("Metas por cargo", "sgr:metas_por_cargo", "sgr_records", "sgr_metas_cargo"),
    ("Atenciones", "atenciones:listado", "cases", "atenciones"),
    ("Compromisos", "tubo:tablero", "tasks", "tubo"),
    ("Cartas", "tubo:cartas", "tasks", "tubo_cartas"),
    ("Por verificar", "tubo:por_verificar", "validation", "tubo_verificar"),
    ("Actividades", "sgr:registros", "sgr_records", "sgr_registros"),
    ("Evidencias", "sgr:evidencias", "evidence", "sgr_evidencias"),
    ("Tablero SGR", "sgr:tablero", "sgr", "sgr_tablero"),
    ("Casos sociales", "casos:casos", "social_cases", "casos"),
    ("Organizaciones", "comunidad:organizaciones", "community", "organizaciones"),
    ("Alertas", "sgr:alertas", "alerts", "sgr_alertas"),
]

MANTENEDORES = [
    ("Configuración del período", "panel:periodo", "sgr", "periodo_dashboard"),
    ("Evidencia de calidad", "calidad", "quality", "calidad"),
    ("Delegaciones", "organizacion:delegaciones", "delegations", "delegaciones"),
    ("Territorios", "organizacion:territorios", "territories", "territorios"),
    ("Cargos", "organizacion:cargos", "positions", "cargos"),
    ("Vecinos", "ciudadanos:vecinos", "neighbors", "vecinos"),
    ("Usuarios", "cuentas:usuarios", "users", "usuarios"),
    ("Roles", "cuentas:roles", "roles", "roles"),
    ("Períodos", "sgr:periodos", "sgr", "sgr_periodos"),
    ("Áreas", "sgr:areas", "sgr", "sgr_areas"),
    ("Indicadores", "sgr:indicadores", "sgr", "sgr_indicadores"),
    ("Metas SGR", "sgr:metas", "sgr", "sgr_metas"),
    ("Metas de delegación", "catalogos:metas", "goals", "metas"),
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

GRUPOS = [
    ("trabajo", "Trabajo", TRABAJO),
    ("mantenedores", "Mantenedores", MANTENEDORES),
]


def _items(usuario, definicion):
    """Los ítems que el usuario puede leer, ya resueltos a su URL.

    Además del módulo de lectura, cada ítem puede exigir una condición de rol:
    “Por verificar” solo aparece a quien puede decidir, y las fichas personales
    no se muestran a quien no tiene una. Así el menú no ofrece callejones sin
    salida ni pantallas vacías.
    """
    items = []
    shell = shell_de(usuario)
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
                "titulo": shell.etiqueta(seccion, titulo),
                "url": reverse(ruta),
                "seccion": seccion,
            }
        )
    return items


def menu_de(usuario):
    """Los grupos del menú con los ítems que el usuario puede leer."""
    grupos = []
    shell = shell_de(usuario)
    for clave, titulo, definicion in GRUPOS:
        items = _items(usuario, definicion)
        if items:
            grupos.append(
                {
                    "clave": clave,
                    "titulo": shell.grupo(clave, titulo),
                    "items": items,
                }
            )
    return grupos
