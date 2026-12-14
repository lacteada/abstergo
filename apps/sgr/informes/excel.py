"""Exportación Excel de la matriz del área."""

from django.http import HttpResponse

from apps.common.lenguaje import (
    COLUMNAS_PONDERACION,
    COLUMNAS_RESUMEN,
    COLUMNAS_ULTIMOS_INGRESOS,
)


def exportar_excel(periodo, area, matriz):
    """Descarga la matriz del área con los encabezados del cliente."""
    from openpyxl import Workbook
    from openpyxl.styles import Font

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Matriz SGR"
    hoja.append([f"Matriz SGR · {area} · {periodo.nombre}"])
    hoja["A1"].font = Font(bold=True, size=14)
    hoja.append([])
    hoja.append(list(COLUMNAS_PONDERACION))
    for celda in hoja[hoja.max_row]:
        celda.font = Font(bold=True)
    for fila in matriz["filas_cliente"]:
        hoja.append(
            [
                fila["indicador"].nombre,
                float(fila["ponderador"]),
                float(fila["meta"]),
                float(fila["avance"]),
                float(fila["porcentaje_crudo"]),
                float(fila["ponderado_crudo"]),
            ]
        )
    hoja.append(["CUMPLIMIENTO TOTAL PONDERADO", "", "", "", "", float(matriz["total_cliente"])])
    hoja.append(["FELICITACIONES (MAX 3)", "", "", "", "", matriz["felicitaciones"]])
    hoja.append(["RECLAMOS", "", "", "", "", matriz["reclamos"]])
    hoja.append([])
    hoja.append(
        list(COLUMNAS_RESUMEN) + ["LICENCIAS", "VACACIONES", "EMERGENCIAS", "COMPENSATORIOS"]
    )
    for celda in hoja[hoja.max_row]:
        celda.font = Font(bold=True)
    hoja.append(
        [
            area.nombre,
            str(area.responsable or ""),
            float(matriz["objetivo_cliente"]),
            float(periodo.umbral_ambar),
            float(matriz["total_cliente"]),
            matriz["semaforo_cliente"],
            matriz["ultimo_ingreso"],
            matriz["dias_sin_ingreso"],
            matriz["ingresos"],
            float(matriz["promedio_diario"]),
            matriz["ausencias"].get("licencia", 0),
            matriz["ausencias"].get("vacaciones", 0),
            matriz["ausencias"].get("emergencia", 0),
            matriz["ausencias"].get("compensatorio", 0),
        ]
    )
    hoja.append([])
    hoja.append(["ULTIMOS INGRESOS"])
    hoja[hoja.max_row][0].font = Font(bold=True)
    hoja.append(list(COLUMNAS_ULTIMOS_INGRESOS))
    for celda in hoja[hoja.max_row]:
        celda.font = Font(bold=True)
    for registro in matriz["actividades_recientes"]:
        hoja.append(
            [
                registro.fecha,
                registro.indicador.nombre,
                registro.detalle or registro.accion or "",
                registro.contacto_nombre or "",
                registro.get_estado_display(),
            ]
        )
    for columna in "ABCDEFGHIJKLMN":
        hoja.column_dimensions[columna].width = 18

    respuesta = HttpResponse(
        content_type=("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    )
    respuesta["Content-Disposition"] = f'attachment; filename="matriz-sgr-{area.pk}.xlsx"'
    libro.save(respuesta)
    return respuesta
