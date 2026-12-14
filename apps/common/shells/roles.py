"""Shells de los roles de acceso."""

from apps.common.permisos import (
    ADMIN,
    CONSULTA,
    COORDINADOR,
    DELEGADO,
    FUNCIONARIO,
    VERIFICADOR,
)

from .cargos import SHELL_FUNCIONARIO
from .modelos import Shell

SHELL_DELEGADO = Shell(
    codigo="delegado",
    hoja="RESUMEN",
    titulo="RESUMEN",
    subtitulo="DELEGADO",
    etiquetas={
        "tubo": "TUBO DE TRABAJO",
        "tubo_cartas": "CARTAS",
        "delegacion_dashboard": "RESUMEN",
        "sgr_tablero": "SEMAFORO",
        "sgr_metas_cargo": "METAS POR CARGO",
        "atenciones": "ATENCIONES",
        "casos": "CASOS SOCIALES",
        "sgr_ajustes": "RECLAMOS",
        "sgr_registros": "ACTIVIDADES",
        "sgr_evidencias": "EVIDENCIAS",
        "organizaciones": "ORGANIZACIONES",
        "sgr_alertas": "ALERTAS",
    },
    grupos={"trabajo": "RESUMEN", "mantenedores": "MANTENEDORES"},
    acciones={
        "Tablero de la delegación": "RESUMEN",
        "Compromisos": "TUBO DE TRABAJO",
        "Registrar atención": "REGISTRAR ATENCIÓN",
        "Mi agenda": "AGENDA",
        "Actividades": "ACTIVIDADES",
    },
)

SHELL_COORDINADOR = Shell(
    codigo="coordinador",
    hoja="RESUMEN",
    titulo="RESUMEN",
    subtitulo="COORDINADOR",
    etiquetas={
        "tubo": "TUBO DE TRABAJO",
        "tubo_cartas": "CARTAS",
        "delegacion_dashboard": "RESUMEN",
        "sgr_tablero": "SEMAFORO",
        "sgr_metas_cargo": "METAS POR CARGO",
        "atenciones": "ATENCIONES",
        "casos": "CASOS SOCIALES",
        "sgr_ajustes": "RECLAMOS",
        "sgr_registros": "ACTIVIDADES",
        "sgr_evidencias": "EVIDENCIAS",
        "organizaciones": "ORGANIZACIONES",
        "sgr_alertas": "ALERTAS",
    },
    grupos={"trabajo": "RESUMEN", "mantenedores": "ADMINISTRACIÓN"},
    acciones={
        "Configuración del período": "PERÍODO",
        "Tablero global": "RESUMEN",
        "Tablero de delegación": "RESUMEN",
        "Por verificar": "POR VERIFICAR",
        "Metas": "METAS",
    },
)

SHELL_ADMIN = Shell(
    codigo="admin",
    hoja="METAS POR CARGO",
    titulo="METAS POR CARGO",
    subtitulo="ADMINISTRACIÓN",
    etiquetas={
        "tubo": "TUBO DE TRABAJO",
        "tubo_cartas": "CARTAS",
        "delegacion_dashboard": "RESUMEN",
        "sgr_tablero": "SEMAFORO",
        "sgr_metas_cargo": "METAS POR CARGO",
        "atenciones": "ATENCIONES",
        "casos": "CASOS SOCIALES",
        "sgr_ajustes": "RECLAMOS",
        "sgr_registros": "ACTIVIDADES",
        "sgr_evidencias": "EVIDENCIAS",
        "organizaciones": "ORGANIZACIONES",
        "sgr_alertas": "ALERTAS",
    },
    grupos={"trabajo": "METAS POR CARGO", "mantenedores": "ADMINISTRACIÓN"},
    acciones={
        "Tablero SGR": "SEMAFORO",
        "Configuración del período": "PERÍODO",
        "Tablero de delegación": "RESUMEN",
        "Usuarios": "USUARIOS",
        "Períodos": "PERÍODOS",
    },
)

SHELL_VERIFICADOR = Shell(
    codigo="verificador",
    hoja="TUBO DE TRABAJO",
    titulo="TUBO DE TRABAJO",
    subtitulo="VERIFICADOR",
    etiquetas={
        "tubo": "TUBO DE TRABAJO",
        "tubo_cartas": "CARTAS",
        "tubo_verificar": "POR VERIFICAR",
        "sgr_evidencias": "EVIDENCIAS",
        "sgr_registros": "ACTIVIDADES",
    },
    grupos={"trabajo": "TUBO DE TRABAJO", "mantenedores": "EVIDENCIAS"},
    acciones={
        "Evidencias por verificar": "POR VERIFICAR",
        "Evidencias": "EVIDENCIAS",
    },
)

SHELL_CONSULTA = Shell(
    codigo="consulta",
    hoja="RESUMEN",
    titulo="RESUMEN",
    subtitulo="CONSULTA",
    etiquetas={
        "delegacion_dashboard": "RESUMEN",
        "sgr_tablero": "SEMAFORO",
        "sgr_registros": "ACTIVIDADES",
        "organizaciones": "ORGANIZACIONES",
    },
    grupos={"trabajo": "RESUMEN", "mantenedores": "CONSULTA"},
    acciones={
        "Tablero SGR": "SEMAFORO",
        "Actividades": "ACTIVIDADES",
        "Organizaciones": "ORGANIZACIONES",
    },
)

SHELL_PUBLICO = Shell(
    codigo="publico",
    hoja="ABSTERGO",
    titulo="ABSTERGO",
    subtitulo="SISTEMA MUNICIPAL",
)

SHELLS_POR_ROL = {
    ADMIN: SHELL_ADMIN,
    COORDINADOR: SHELL_COORDINADOR,
    DELEGADO: SHELL_DELEGADO,
    VERIFICADOR: SHELL_VERIFICADOR,
    CONSULTA: SHELL_CONSULTA,
    FUNCIONARIO: SHELL_FUNCIONARIO,
}
