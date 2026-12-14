"""Resumen del tubo por colaborador, con las cuatro etapas del cliente."""

from collections import OrderedDict

from apps.tubo.models import TareaTubo


def resumen_tubo(delegacion=None):
    """Conteo de compromisos por colaborador y etapa.

    El cliente usa cuatro etapas. El sistema conserva cinco: `por_verificar`
    se muestra como subcolumna de “En proceso”, no se oculta.
    """
    tareas = TareaTubo.objects.select_related("responsable")
    if delegacion is not None:
        tareas = tareas.filter(delegacion=delegacion)
    grupos = OrderedDict()
    for tarea in tareas:
        persona = tarea.responsable
        clave = (persona.get_full_name() or persona.email) if persona else "Sin responsable"
        fila = grupos.setdefault(
            clave,
            {
                "colaborador": clave,
                "ingresado": 0,
                "pendiente": 0,
                "en_proceso": 0,
                "por_verificar": 0,
                "realizado": 0,
            },
        )
        if tarea.estado == "ingresada":
            fila["ingresado"] += 1
        elif tarea.estado == "pendiente":
            fila["pendiente"] += 1
        elif tarea.estado == "en_proceso":
            fila["en_proceso"] += 1
        elif tarea.estado == "por_verificar":
            fila["por_verificar"] += 1
        elif tarea.estado == "realizada":
            fila["realizado"] += 1
    for fila in grupos.values():
        total = sum(
            fila[clave]
            for clave in (
                "ingresado",
                "pendiente",
                "en_proceso",
                "por_verificar",
                "realizado",
            )
        )
        fila["total"] = total
        fila["en_proceso_cliente"] = fila["en_proceso"] + fila["por_verificar"]
        fila["porcentaje_realizado"] = round(fila["realizado"] * 100 / total, 2) if total else 0
    return list(grupos.values())
