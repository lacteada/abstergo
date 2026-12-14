"""Shells de los cargos operativos del rol funcionario."""

from apps.common.lenguaje import (
    ITEMS_APOYO,
    ITEMS_COMPRAS,
    ITEMS_DISERCO,
    ITEMS_OOCC,
    ITEMS_PLANIFICACION,
    ITEMS_SEGURIDAD,
    ITEMS_SOCIAL,
)

from .modelos import Shell


def _shell_cargo(codigo, hoja, titulo, subtitulo, items):
    return Shell(
        codigo=codigo,
        hoja=hoja,
        titulo=titulo,
        subtitulo=subtitulo,
        items=items,
        etiquetas={
            "tubo": "TUBO DE TRABAJO",
            "tubo_cartas": "CARTAS",
            "tubo_verificar": "POR VERIFICAR",
            "delegacion_dashboard": "RESUMEN",
            "sgr_tablero": "SEMAFORO",
            "sgr_metas_cargo": hoja,
            "atenciones": "ATENCIONES",
            "casos": "CASOS SOCIALES",
            "sgr_ajustes": "RECLAMOS",
            "sgr_registros": "ACTIVIDADES",
            "sgr_evidencias": "EVIDENCIAS",
            "organizaciones": "ORGANIZACIONES",
            "sgr_alertas": "ALERTAS",
            "funcionario_dashboard": hoja,
        },
        grupos={
            "trabajo": hoja,
            "mantenedores": "MANTENEDORES",
        },
        acciones={
            "Mi ficha": hoja,
            "Mis compromisos": "TUBO DE TRABAJO",
            "Compromisos": "TUBO DE TRABAJO",
            "Registrar actividad": "REGISTRAR ACTIVIDAD",
            "Mis actividades": "ACTIVIDADES",
            "Actividades": "ACTIVIDADES",
            "Registrar atención": "REGISTRAR ATENCIÓN",
            "Evidencias por verificar": "POR VERIFICAR",
            "Evidencias": "EVIDENCIAS",
            "Tablero de la delegación": "RESUMEN",
            "Tablero de delegación": "RESUMEN",
            "Tablero global": "RESUMEN",
            "Tablero SGR": "SEMAFORO",
            "Configuración del período": "PERÍODO",
            "Metas": "METAS",
            "Usuarios": "USUARIOS",
            "Períodos": "PERÍODOS",
        },
    )


SHELLS_POR_CARGO = {
    "apoyo-administrativo": _shell_cargo(
        "apoyo-administrativo",
        "AP ADM.",
        "AP ADM.",
        "APOYO ADMINISTRATIVO",
        ITEMS_APOYO,
    ),
    "gestor-social": _shell_cargo(
        "gestor-social",
        "G. SOCIAL",
        "G. SOCIAL",
        "GESTOR SOCIAL",
        ITEMS_SOCIAL,
    ),
    "organizaciones-comunitarias": _shell_cargo(
        "organizaciones-comunitarias",
        "T. OO.CC.",
        "T. OO.CC.",
        "TERRITORIAL OO.CC.",
        ITEMS_OOCC,
    ),
    "coordinador-de-servicios-comunitarios": _shell_cargo(
        "coordinador-de-servicios-comunitarios",
        "COOR. DISERCO",
        "COOR. DISERCO",
        "COORDINADOR DISERCO",
        ITEMS_DISERCO,
    ),
    "gestion-y-planificacion": _shell_cargo(
        "gestion-y-planificacion",
        "PLAN y CON",
        "PLAN y CON",
        "PROF PLANIF Y CONTROL",
        ITEMS_PLANIFICACION,
    ),
    "gestor-de-compras-y-proyectos": _shell_cargo(
        "gestor-de-compras-y-proyectos",
        "G. COMPRAS",
        "G. COMPRAS",
        "GESTOR DE COMPRAS Y PROYECTOS",
        ITEMS_COMPRAS,
    ),
    "gestor-de-seguridad": _shell_cargo(
        "gestor-de-seguridad",
        "GES SEG",
        "GES SEG",
        "GESTOR SEGURIDAD",
        ITEMS_SEGURIDAD,
    ),
}

SHELL_FUNCIONARIO = _shell_cargo(
    "funcionario",
    "MI MATRIZ",
    "MI MATRIZ",
    "FUNCIONARIO",
    (),
)
