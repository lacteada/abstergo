"""Armado de los tableros de la Matriz SGR (delegación, personal y global).

Junta, por período, lo avanzado en cada área (registros que puntúan) con su meta
y su ponderador, y le aplica el cálculo puro de `calculos.py`. La vista solo
renderiza lo que esta capa devuelve.
"""

from datetime import date
from decimal import Decimal

from django.db.models import Q
from django.utils import timezone

from apps.sgr import calculos, vigencia
from apps.sgr.models import (
    ESTADOS_VALIDOS,
    AjusteConducta,
    Area,
    Ausencia,
    MetaIndicador,
    Periodo,
    RegistroGestion,
)
from apps.sgr.validaciones import ajuste_conductas


def periodo_activo(pk=None):
    """El período pedido, o el más reciente si no hay ninguno."""
    if pk:
        elegido = Periodo.objects.filter(pk=pk).first()
        if elegido:
            return elegido
    return Periodo.objects.order_by("-inicio").first()


def _avance(periodo, area, indicador, funcionario=None):
    """La cantidad de gestiones que puntúan de un área/indicador en el período.

    Si la meta es de una persona, solo cuentan sus registros. Si el ítem exige
    evidencia validada, solo cuentan los registros aprobados (RN-010); si no,
    los estados válidos corrientes.
    """
    estados = ("aprobada",) if indicador.requiere_evidencia else ESTADOS_VALIDOS
    registros = RegistroGestion.objects.filter(
        area=area,
        indicador=indicador,
        fecha__gte=periodo.inicio,
        fecha__lte=periodo.termino,
        puntua=True,
        estado__in=estados,
    )
    if funcionario is not None:
        registros = registros.filter(funcionario=funcionario)
    return sum(registro.cantidad for registro in registros)


def _conductas(periodo, area):
    conductas = AjusteConducta.objects.filter(area=area)
    if periodo:
        conductas = conductas.filter(periodo=periodo)
    return list(conductas)


def _ajuste_conductas(periodo, area, reglas):
    """La suma de reclamos y felicitaciones del área, con sus topes (doc 3)."""
    return ajuste_conductas(_conductas(periodo, area), periodo, reglas)


def _dias_ausencia(periodo, area):
    """Días de ausencia del área en el período (RF-048, RN-008)."""
    ausencias = Ausencia.objects.filter(area=area).filter(
        Q(periodo=periodo) | Q(periodo__isnull=True)
    )
    return sum(ausencia.dias for ausencia in ausencias)


def _fraccion(periodo, area):
    """Fracción computable del período, descontando las ausencias del área."""
    total = periodo.dias_totales
    if total <= 0:
        return 0.0
    computables = max(0, periodo.dias_transcurridos() - _dias_ausencia(periodo, area))
    return min(1.0, computables / total)


def _preferencia_meta(meta, area):
    """Ordena las metas de un ítem: la del responsable, luego la general.

    Un área puede tener una meta general y una meta por funcionario para el
    mismo indicador. El tablero debe mostrar **una** fila, no sumar ambas: si
    el área tiene responsable, manda su meta individual; si no, la general.
    """
    if area.responsable_id and meta.funcionario_id == area.responsable_id:
        return 0
    if meta.funcionario_id is None:
        return 1
    return 2


def _meta_elegida(metas, area, fecha):
    """La meta que rige a la fecha, respetando la preferencia por responsable.

    Primero se descartan las metas que aún no empezaron a regir (RF-007); si
    ninguna queda, se usan todas para no dejar el área vacía. Entre las
    vigentes manda la del responsable del área y, en empate, la más reciente.
    """
    vigentes = [
        meta
        for meta in metas
        if meta.vigente_desde is None or fecha is None or meta.vigente_desde <= fecha
    ] or metas
    return min(
        vigentes,
        key=lambda meta: (
            _preferencia_meta(meta, area),
            -(meta.vigente_desde or date.min).toordinal(),
            meta.pk,
        ),
    )


def resumen_area(periodo, area):
    """El detalle de un área: indicadores, ponderado, semáforo y alertas."""
    fraccion = _fraccion(periodo, area)
    reglas = vigencia.reglas(periodo)
    corte = vigencia.corte(periodo)
    metas = list(
        MetaIndicador.objects.filter(periodo=periodo, area=area).select_related(
            "indicador", "funcionario"
        )
    )
    por_indicador = {}
    for meta in metas:
        por_indicador.setdefault(meta.indicador_id, []).append(meta)
    elegidas = [
        _meta_elegida(grupo, area, corte) for grupo in por_indicador.values()
    ]
    filas = []
    for meta in elegidas:
        avance = _avance(periodo, area, meta.indicador, meta.funcionario)
        porcentaje = calculos.porcentaje(avance, meta.meta, reglas["tope_item"])
        filas.append(
            {
                "indicador": meta.indicador,
                "meta_registro": meta,
                "funcionario": meta.funcionario,
                "ponderador": meta.ponderador,
                "ponderador_porcentaje": (
                    meta.ponderador * 100
                ).quantize(Decimal("0.001")).normalize(),
                "meta": meta.meta,
                "avance": avance,
                "porcentaje": porcentaje,
                "ponderado": calculos.ponderado(
                    meta.ponderador, avance, meta.meta, reglas["tope_item"]
                ),
                "bajo_umbral": porcentaje < reglas["umbral_minimo"],
                "en_tope": porcentaje >= reglas["tope_item"],
            }
        )
    logrado_items = sum((fila["ponderado"] for fila in filas), Decimal("0"))
    ajuste = _ajuste_conductas(periodo, area, reglas)
    logrado = logrado_items + ajuste
    suma_ponderadores = sum((fila["ponderador"] for fila in filas), Decimal("0"))
    esperado = suma_ponderadores * Decimal(str(fraccion))
    reclamos = len([c for c in _conductas(periodo, area) if c.tipo == "reclamo"])
    registros = RegistroGestion.objects.filter(
        area=area, fecha__gte=periodo.inicio, fecha__lte=periodo.termino
    )
    ultimo = registros.order_by("-fecha").values_list("fecha", flat=True).first()
    ingresos = registros.count()
    dias = periodo.dias_transcurridos() or 1
    logrado_total = calculos.total_ponderado([logrado], reglas["tope_total"])
    esperado_total = calculos.meta_al_dia(esperado, 1)
    # RN-006: además de la bandera por ítem, el cumplimiento colectivo del área
    # es el ponderado alcanzado sobre el peso total (sin el ajuste de conductas).
    colectivo = (
        (logrado_items / suma_ponderadores).quantize(Decimal("0.001"))
        if suma_ponderadores
        else Decimal("0")
    )
    return {
        "area": area,
        "filas": filas,
        "logrado": logrado_total,
        "esperado": esperado_total,
        "relativo": calculos.relativo(logrado_total, esperado_total),
        "semaforo": calculos.semaforo(
            logrado, esperado, reglas["umbral_ambar"]
        ),
        "colectivo": colectivo,
        "bajo_umbral_colectivo": colectivo < reglas["umbral_minimo"],
        "reclamos": reclamos,
        "felicitaciones": len([c for c in _conductas(periodo, area) if c.tipo == "felicitacion"]),
        "ajuste": ajuste,
        "alerta_reclamos": reclamos > reglas["tope_reclamos"],
        # RN-001: la suma de ponderadores del área debe dar 100 %, salvo la
        # excepción configurada. No bloquea: advierte.
        "suma_ponderadores": suma_ponderadores,
        "suma_incompleta": suma_ponderadores != Decimal("1") and not area.excepcion_ponderadores,
        # RF-030: actividad reciente del área.
        "ultimo_ingreso": ultimo,
        "dias_sin_ingreso": (timezone.localdate() - ultimo).days if ultimo else None,
        "ingresos": ingresos,
        "promedio_diario": round(ingresos / dias, 2),
    }


def resumen_periodo(periodo, delegacion=None):
    """Todas las áreas del período (opcionalmente de una delegación) y totales."""
    if not periodo:
        return {"periodo": None, "areas": [], "totales": {}}
    reglas = vigencia.reglas(periodo)
    areas = Area.objects.select_related("cargo", "responsable", "delegacion")
    if delegacion is not None:
        areas = areas.filter(delegacion=delegacion)
    resumen = [resumen_area(periodo, area) for area in areas.order_by("grupo", "nombre")]
    logrado = sum((fila["logrado"] for fila in resumen), Decimal("0"))
    esperado = sum((fila["esperado"] for fila in resumen), Decimal("0"))
    relativo = calculos.relativo(logrado, esperado)
    promedio = logrado / len(resumen) if resumen else Decimal("0")
    promedio_esperado = esperado / len(resumen) if resumen else Decimal("0")
    return {
        "periodo": periodo,
        "fraccion": periodo.fraccion_transcurrida(),
        "areas": resumen,
        "totales": {
            "logrado": logrado,
            "esperado": esperado,
            "relativo": relativo,
            # RN-006: el umbral mínimo también se evalúa sobre el agregado.
            "colectivo": relativo,
            "bajo_umbral": relativo < reglas["umbral_minimo"],
            "areas_bajo_umbral": len(
                [fila for fila in resumen if fila["bajo_umbral_colectivo"]]
            ),
            "promedio": promedio,
            "promedio_esperado": promedio_esperado,
            "semaforo": calculos.semaforo(logrado, esperado, reglas["umbral_ambar"]),
        },
    }


def comparar_periodos(periodo, anterior=None):
    """La brecha entre dos períodos cerrados (HU-22).

    Sin `anterior` toma el período inmediatamente previo por fecha de inicio.
    Devuelve las fotos de reglas y metas cambiadas, más el avance de cada uno.
    """
    if not periodo:
        return None
    if anterior is None:
        anterior = (
            Periodo.objects.filter(inicio__lt=periodo.inicio)
            .order_by("-inicio")
            .first()
        )
    if anterior is None:
        return {"actual": periodo, "anterior": None, "cambios": {"reglas": [], "metas": []}}
    actual_foto = periodo.snapshot_reglas or vigencia.congelar(periodo)
    anterior_foto = anterior.snapshot_reglas or vigencia.congelar(anterior)
    return {
        "actual": periodo,
        "anterior": anterior,
        "cambios": vigencia.comparar(anterior_foto, actual_foto),
        "resumen_actual": resumen_periodo(periodo)["totales"],
        "resumen_anterior": resumen_periodo(anterior)["totales"],
    }


def resumen_por_cargo(periodo):
    """Consolida las áreas por cargo (vista global, RF-031)."""
    if not periodo:
        return []
    grupos = {}
    for area in Area.objects.select_related("cargo").order_by("nombre"):
        clave = area.cargo.nombre if area.cargo_id else "Sin cargo"
        item = resumen_area(periodo, area)
        fila = grupos.setdefault(
            clave,
            {"cargo": clave, "areas": 0, "logrado": Decimal("0"), "esperado": Decimal("0")},
        )
        fila["areas"] += 1
        fila["logrado"] += item["logrado"]
        fila["esperado"] += item["esperado"]
    for fila in grupos.values():
        fila["promedio"] = fila["logrado"] / fila["areas"] if fila["areas"] else Decimal("0")
        fila["promedio_esperado"] = (
            fila["esperado"] / fila["areas"] if fila["areas"] else Decimal("0")
        )
        fila["relativo"] = calculos.relativo(fila["logrado"], fila["esperado"])
        fila["semaforo"] = calculos.semaforo(
            fila["logrado"], fila["esperado"], periodo.umbral_ambar
        )
    return sorted(grupos.values(), key=lambda fila: fila["cargo"])


def alimentar_indicador(compromiso):
    """RF-020: aprobar un compromiso suma su gestión al indicador configurado.

    El compromiso declara qué meta alimenta (`meta_indicador`). Al aprobarse la
    evidencia se crea, una sola vez, el registro de gestión que el tablero
    cuenta. El registro nace aprobado para que el `save()` no lo reevalúe.
    """
    meta = compromiso.meta_indicador
    if meta is None or compromiso.responsable_id is None:
        return None
    # Un período cerrado conserva su foto: no se alimenta hasta reabrirlo.
    if meta.periodo.esta_cerrado():
        return None
    existente = RegistroGestion.todos.filter(
        compromiso=compromiso, indicador=meta.indicador
    ).first()
    if existente is not None:
        return existente
    hoy = timezone.localdate()
    fecha = min(max(hoy, meta.periodo.inicio), meta.periodo.termino)
    return RegistroGestion.objects.create(
        fecha=fecha,
        area=meta.area,
        indicador=meta.indicador,
        funcionario_id=compromiso.responsable_id,
        cantidad=1,
        detalle=f"Compromiso {compromiso.referencia}: {compromiso.titulo}",
        estado="aprobada",
        puntua=True,
        compromiso=compromiso,
    )
