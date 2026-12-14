"""Vocabulario único de la planilla del cliente.

No importa Django ni modelos: solo nombres de hojas, columnas, ítems y
etiquetas. Las shells, los formularios y la exportación consumen este módulo
para no repetir el mismo texto en tres lugares.
"""

COLUMNAS_PONDERACION = (
    "ITEM",
    "PONDERADOR",
    "META TRIMESTRE",
    "AVANCE ACTUAL META",
    "% DE CUMPLIMIENTO MAX 150%",
    "CUMPLIMIENTO PONDERADO",
)

COLUMNAS_RESUMEN = (
    "AREA",
    "RESPONSABLE",
    "OBJETIVO AL DIA DE HOY",
    "0.6",
    "AVANCE",
    "🚥",
    "ultimo ingreso",
    "dias pasados ala fecha de hoy",
    "N° INGRESOS",
    "INGRESOS DIARIOS",
)

COLUMNAS_TUBO = (
    "Colaborador",
    "INGRESADO",
    "PENDIENTE",
    "EN PROCESO",
    "REALIZADO",
    "% REALIZADO",
)

COLUMNAS_CARTAS = (
    "Fecha",
    "Nº",
    "PARA",
    "REMITE",
    "FONO CONTACTO",
    "ACTIVIDAD O TEMA",
    "FECHA DE LA ACTIVIDAD",
    "ENCARGADO DE SEGUIMIENTO",
    "ESTADO",
    "PRONUNICAMIENTO",
    "DERIVADA A",
    "OBSERVACION",
    "UNIDAD",
    "ESTATUS",
    "ESTADO",
)

COLUMNAS_ULTIMOS_INGRESOS = (
    "FECHA",
    "ITEM",
    "DETALLE",
    "CONTACTO",
    "ESTADO",
)

ITEMS_APOYO = (
    "ATENCION DE USUARIO TELEFONO Y PRESENCIAL",
    "LLAMADAS PREVENTIVAS A USUARIOS",
    "INFORME DE INVENTARIOS",
    "INFORME A COMUNICACIONES",
)

ITEMS_SOCIAL = (
    "ATENCIÓN SOCIAL A USUARIO PRESENCIAL",
    "VISITA TERRENO",
    "ENTREGA INFORME",
    "ENTREGA BENEFICIO",
    "EMERGENCIA",
)

ITEMS_OOCC = (
    "ATENCION DE USUARIO TELEFONO Y PRESENCIAL",
    "VISITAS, REUNIONES CON ORGANIZACIONES",
    "CONFORMACION DE ORGANIZACIONES",
    "GESTION DE TALLERES Y ACTIVIDADES",
)

ITEMS_DISERCO = (
    "INFORMES PERSONAL",
    "INFORME TRABAJO",
    "OPERATIVO DELEGACION",
    "OPERATIVO DISERCO",
)

ITEMS_PLANIFICACION = (
    "REUNION SEMANAL CON EL EQUIPO",
    "SOLUCION DE PROBLEMAS A USUARIOS PARTICULARES",
    "EMERGENCIA",
    "SOLUCIONES DE INGRESOS AL TUBO",
)

ITEMS_SEGURIDAD = (
    "FORMACION DE COMITES DE SEGURIDAD",
    "LEVANTAMIENTO DE INCIVILIDADES",
    "GESTION DE MEDIACION",
    "RECUPERACION DE ESPACIOS PUBLICOS",
)

ITEMS_COMPRAS = ("GESTION DE COMPRAS",)

HOJAS_POR_CARGO = {
    "apoyo-administrativo": "AP ADM.",
    "gestor-social": "G. SOCIAL",
    "organizaciones-comunitarias": "T. OO.CC.",
    "coordinador-de-servicios-comunitarios": "COOR. DISERCO",
    "gestion-y-planificacion": "PLAN y CON",
    "gestor-de-compras-y-proyectos": "G. COMPRAS",
    "gestor-de-seguridad": "GES SEG",
}

ETIQUETAS_TUBO = {
    "ingresada": "INGRESADO",
    "pendiente": "PENDIENTE",
    "en_proceso": "EN PROCESO",
    "por_verificar": "POR VERIFICAR",
    "realizada": "REALIZADO",
}

ETIQUETAS_TUBO_CAMPOS = {
    "titulo": "Actividad / solicitud / problema",
    "descripcion": "Avance, observaciones",
    "estado": "Estatus",
    "delegacion": "Delegación",
    "territorio": "Territorio",
    "tipo": "Int./Ext.",
    "solicitante": "Solicitante",
    "responsable": "Responsable",
    "apoyo": "Área / persona de apoyo",
    "vecino": "Vecino",
    "atencion": "Atención de origen",
    "avance": "Unidad",
    "fecha_ingreso": "Fecha de solicitud",
    "fecha_compromiso": "Fecha de compromiso",
}

ETIQUETAS_CARTA_CAMPOS = {
    "asunto": "Actividad o tema",
    "tipo": "Tipo",
    "correlativo": "N.º",
    "destinatario": "Para",
    "remitente": "Remite",
    "contacto": "Fono contacto",
    "fecha": "Fecha",
    "encargado": "Encargado de seguimiento",
    "delegacion": "Delegación",
    "estado": "Estado",
    "observacion": "Observación",
}


def hoja_de_cargo(codigo, defecto=""):
    """La hoja del Excel para un código de cargo, o el defecto."""
    return HOJAS_POR_CARGO.get(codigo, defecto)
