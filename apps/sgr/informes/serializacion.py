"""Serialización de la matriz para la API, sin objetos de Django."""


def matriz_serializada(matriz):
    """Convierte la matriz del informe a JSON, sin objetos de Django."""
    return {
        "total_cliente": float(matriz["total_cliente"]),
        "objetivo_cliente": float(matriz["objetivo_cliente"]),
        "relativo_cliente": float(matriz["relativo_cliente"] or 0),
        "semaforo": matriz["semaforo_cliente"],
        "filas": [
            {
                "indicador": fila["indicador"].nombre,
                "ponderador": float(fila["ponderador"]),
                "meta": float(fila["meta"]),
                "avance": float(fila["avance"]),
                "porcentaje": float(fila["porcentaje_crudo"]),
                "ponderado": float(fila["ponderado_crudo"]),
            }
            for fila in matriz["filas_cliente"]
        ],
        "felicitaciones": float(matriz["felicitaciones"]),
        "reclamos": float(matriz["reclamos"]),
        "ausencias": matriz["ausencias"],
        "ultimo_ingreso": (
            matriz["ultimo_ingreso"].isoformat() if matriz["ultimo_ingreso"] else None
        ),
        "dias_sin_ingreso": matriz["dias_sin_ingreso"],
        "ingresos": matriz["ingresos"],
        "promedio_diario": float(matriz["promedio_diario"] or 0),
        "actividades": [
            {
                "fecha": registro.fecha.isoformat(),
                "indicador": registro.indicador.nombre,
                "detalle": registro.detalle or registro.accion or "",
                "contacto": registro.contacto_nombre,
                "estado": registro.get_estado_display(),
            }
            for registro in matriz["actividades_recientes"]
        ],
    }
