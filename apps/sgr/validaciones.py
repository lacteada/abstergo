"""Reglas de negocio del 4° trimestre (documento 1).

Funciones puras y cortas: no consultan la base. Las vistas y los modelos les
pasan los datos ya contados.
"""

from datetime import timedelta
from decimal import Decimal

# Doc 1, punto 3: el ingreso diario no puede superar las 7 gestiones.
MAX_REGISTROS_DIA = 7

# Doc 1, reglas 7 y 8: valor de cada reclamo y de cada felicitación. El período
# manda; sin período, el cargo puede declarar su propio valor (RN-011). Ya no
# hay un −0,30 fijo para Apoyo Administrativo: vive en `Cargo.valor_reclamo`.
VALOR_RECLAMO = Decimal("-0.2")
VALOR_FELICITACION = Decimal("0.1")
MAX_FELICITACIONES = 3
MAX_RECLAMOS = 2
TOPE_AJUSTE = Decimal("0.30")

# RN-017: plazos objetivo del caso social, en días entre hitos (inferidos de la
# planilla; parámetros, no valores fijos).
PLAZO_VISITA_DIAS = 10
PLAZO_INFORME_DIAS = 4
PLAZO_BENEFICIO_DIAS = 4
PLAZO_TOTAL_DIAS = 20

# RN-018: valor del informe según la cantidad de devoluciones (parámetro).
VALOR_INFORME = {0: Decimal("1"), 1: Decimal("0.20"), 2: Decimal("0.05")}

# RN-019: meta de "soluciones de ingreso al tubo" (proporción realizada).
META_TUBO = Decimal("0.8")


def lunes_de(fecha):
    """El lunes de la semana a la que pertenece `fecha`."""
    return fecha - timedelta(days=fecha.weekday())


def en_semana_actual(fecha, hoy):
    """¿La fecha cae en la semana en curso? (doc 1, punto 4).

    La semana se cierra el lunes siguiente: lo anterior al lunes de esta semana
    ya no se puede ingresar.
    """
    return fecha >= lunes_de(hoy)


def excede_tope_diario(ingresados, extra=1, tope=MAX_REGISTROS_DIA):
    """¿Estos ingresos, sumados a los ya hechos, pasan el máximo del día?"""
    return ingresados + extra > tope


def valor_conducta(tipo, cargo=None, periodo=None, fecha=None):
    """El valor por defecto de un reclamo o una felicitación.

    El período manda si lo trae o si la fecha cae dentro de uno; así topes y
    valores se configuran por trimestre. Si no hay período, el cargo puede
    declarar su propio valor de reclamo (RN-011) y, si tampoco, se usa el
    histórico −0,20.
    """
    if periodo is None and fecha is not None:
        from apps.sgr.models import Periodo

        periodo = Periodo.objects.filter(
            inicio__lte=fecha, termino__gte=fecha
        ).first()
    if periodo is not None:
        return periodo.valor_reclamo if tipo == "reclamo" else periodo.valor_felicitacion
    if tipo == "reclamo" and cargo is not None:
        declarado = getattr(cargo, "valor_reclamo", None)
        if declarado is not None:
            return declarado
    return VALOR_RECLAMO if tipo == "reclamo" else VALOR_FELICITACION


def _regla(reglas, campo, periodo, defecto):
    """Lee una regla de la foto congelada, del período o del histórico."""
    if reglas is not None and campo in reglas:
        return reglas[campo]
    return getattr(periodo, campo, defecto)


def ajuste_conductas(conductas, periodo=None, reglas=None):
    """La suma neta de reclamos y felicitaciones de un área en el período.

    Cada tipo se corta en su tope (cuántos cuentan) y el total se recorta en el
    tope de ajuste del período, en valor absoluto. Una sola fuente para el
    tablero y la ficha. `reglas` permite usar la foto congelada de un período
    cerrado (RF-038).
    """
    tope_felicitaciones = _regla(
        reglas, "tope_felicitaciones", periodo, MAX_FELICITACIONES
    )
    tope_reclamos = _regla(reglas, "tope_reclamos", periodo, MAX_RECLAMOS)
    tope = _regla(reglas, "tope_ajuste", periodo, TOPE_AJUSTE)

    felicitaciones = sorted(
        (c.valor for c in conductas if c.tipo == "felicitacion"), reverse=True
    )[:tope_felicitaciones]
    reclamos = sorted(c.valor for c in conductas if c.tipo == "reclamo")[:tope_reclamos]

    total = sum(felicitaciones, Decimal("0")) + sum(reclamos, Decimal("0"))
    return max(-tope, min(tope, total))


def evaluar_puntaje(etapa, tipo_solicitante, contacto_nombre, contacto_telefono):
    """Decide si una gestión puntúa y, si no, por qué (C1, C2, C5).

    Devuelve `(puntua, motivo)`. Reglas del correo: la etapa preparatoria no
    puntúa, el solicitante delegado es "otra gestión", y sin nombre y teléfono
    del usuario no hay puntaje.
    """
    if etapa != "ejecutada":
        return False, "Etapa preparatoria: no puntúa."
    if tipo_solicitante == "delegado":
        return False, "El solicitante es el delegado: otra gestión."
    if not (contacto_nombre and contacto_telefono):
        return False, "Falta nombre o teléfono del usuario."
    return True, ""


def falta_evidencia(indicador, archivo, vinculo):
    """El mensaje de RN-010 si el indicador exige evidencia y no se adjuntó.

    Una sola fuente para la web y la API: devuelve el texto del error, o None si
    no falta nada. Cada borde lo pone en el error del campo que le corresponde.
    """
    if indicador and indicador.requiere_evidencia and not (archivo or vinculo):
        return "Este indicador requiere evidencia: adjunta un archivo o un vínculo."
    return None


def falta_evidencia_cierre(archivo, vinculo):
    """El mensaje si un compromiso se cierra sin evidencia adjunta.

    El requisito cambió: la evidencia ya no se pide al crear cualquier registro,
    sino al **pasar el compromiso a completado**. Compartido por la web y la API.
    """
    if not (archivo or vinculo):
        return "Para cerrar el compromiso adjunta una evidencia (archivo o vínculo)."
    return None
