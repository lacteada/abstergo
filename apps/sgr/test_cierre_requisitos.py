"""Pruebas de los requisitos parciales cerrados el 2026-12-14.

- RF-007/RF-038/HU-22/HU-25: vigencia y foto de reglas.
- RF-034/RNF-003/CA-08/HU-23: concurrencia y versión.
- RF-020: el compromiso alimenta el indicador.
- RF-025/RN-011: valores de ajuste configurables.
- RN-006: umbral colectivo.
- RNF-017: retención de evidencias.
"""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone

from apps.common import actual
from apps.cumplimiento.models import RegistroAuditoria
from apps.organizacion.models import Delegacion
from apps.sgr import servicios, vigencia
from apps.sgr.models import (
    AjusteConducta,
    Area,
    Evidencia,
    Indicador,
    MetaIndicador,
    Periodo,
    RegistroGestion,
    Validacion,
)
from apps.tubo.models import TareaTubo

pytestmark = pytest.mark.django_db


def _periodo(**extra):
    hoy = timezone.localdate()
    datos = {
        "nombre": f"Período {timezone.now().timestamp()}",
        "inicio": hoy - timedelta(days=30),
        "termino": hoy + timedelta(days=30),
    }
    datos.update(extra)
    return Periodo.objects.create(**datos)


def _area(centro=None):
    return Area.objects.create(
        nombre=f"Área {timezone.now().timestamp()}",
        grupo="gestor-social",
        delegacion=centro,
    )


def _indicador():
    return Indicador.objects.create(
        nombre=f"Indicador {timezone.now().timestamp()}", grupo="gestor-social"
    )


# --------------------------------------------------------------- vigencia
def test_el_cierre_congela_reglas_y_metas():
    periodo = _periodo(umbral_minimo=Decimal("0.80"))
    area = _area()
    indicador = _indicador()
    MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=indicador, ponderador=Decimal("1"), meta=10
    )
    periodo.situacion = "cerrado"
    periodo.save()
    periodo.refresh_from_db()

    assert periodo.snapshot_reglas["reglas"]["umbral_minimo"] == "0.80"
    assert periodo.snapshot_reglas["metas"][0]["meta"] == "10.00"

    # Cambiar el período después del cierre no mueve la regla congelada.
    periodo.umbral_minimo = Decimal("0.90")
    periodo.save(update_fields=["umbral_minimo"])
    assert vigencia.reglas(periodo)["umbral_minimo"] == Decimal("0.80")


def test_un_periodo_cerrado_no_permite_cambiar_sus_metas():
    periodo = _periodo()
    area = _area()
    indicador = _indicador()
    meta = MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=indicador, ponderador=Decimal("1"), meta=10
    )
    periodo.situacion = "cerrado"
    periodo.save()

    meta.meta = 20
    with pytest.raises(ValidationError):
        meta.full_clean()


def test_la_meta_vigente_resuelve_por_fecha():
    hoy = timezone.localdate()
    periodo = _periodo()
    area = _area()
    indicador = _indicador()
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1"),
        meta=10,
        vigente_desde=hoy - timedelta(days=30),
    )
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1"),
        meta=20,
        vigente_desde=hoy,
    )
    resumen = servicios.resumen_area(periodo, area)
    assert resumen["filas"][0]["meta"] == 20


def test_la_comparacion_entre_fotos_muestra_las_reglas_cambiadas():
    foto_a = {"reglas": {"tope_item": "1.20"}, "metas": []}
    foto_b = {"reglas": {"tope_item": "1.50"}, "metas": []}
    cambios = vigencia.comparar(foto_a, foto_b)
    assert cambios["reglas"][0]["campo"] == "tope_item"
    assert cambios["reglas"][0]["antes"] == "1.20"


# --------------------------------------------------------------- auditoría
def test_la_auditoria_central_guarda_el_valor_anterior_y_el_nuevo(crear_usuario):
    usuario = crear_usuario("auditor@test.cl", codigo="admin")
    peticion = RequestFactory().post("/")
    peticion.user = usuario
    actual.fijar(peticion)
    try:
        delegacion = Delegacion.objects.create(nombre="Delegación Uno")
        delegacion.nombre = "Delegación Dos"
        delegacion.save()
        delegacion.delete()
    finally:
        actual.limpiar()

    registros = list(
        RegistroAuditoria.objects.filter(tabla="organizacion.Delegacion").order_by("pk")
    )
    assert [registro.accion for registro in registros] == ["crear", "editar", "eliminar"], [
        (registro.accion, registro.detalle) for registro in registros
    ]
    assert "nombre: Delegación Uno → Delegación Dos" in registros[1].detalle
    assert registros[0].usuario == usuario


# ------------------------------------------------------------ RF-020
def test_aprobar_el_compromiso_alimenta_el_indicador_una_sola_vez(crear_usuario, centro):
    responsable = crear_usuario("resp@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("verif@test.cl", codigo="verificador", delegacion=centro)
    periodo = _periodo()
    area = _area(centro)
    indicador = _indicador()
    meta = MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=indicador, ponderador=Decimal("1"), meta=10
    )
    tarea = TareaTubo.objects.create(
        titulo="Visita comprometida",
        delegacion=centro,
        responsable=responsable,
        fecha_compromiso=timezone.localdate(),
        estado="por_verificar",
        meta_indicador=meta,
    )
    evidencia = Evidencia.objects.create(
        compromiso=tarea, autor=responsable, vinculo="https://ejemplo.cl/respaldo"
    )
    Validacion.objects.create(
        evidencia=evidencia, verificador=verificador, decision="aprobada"
    )

    registros = RegistroGestion.objects.filter(compromiso=tarea)
    assert registros.count() == 1
    assert registros.first().estado == "aprobada"
    assert servicios.resumen_area(periodo, area)["filas"][0]["avance"] == 1


# ------------------------------------------------- RN-006 y ajustes
def test_el_cumplimiento_colectivo_puede_quedar_bajo_el_umbral(crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    periodo = _periodo(umbral_minimo=Decimal("0.80"))
    area = _area()
    primero = Indicador.objects.create(nombre="Cumple", grupo="gestor-social")
    segundo = Indicador.objects.create(nombre="No cumple", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=primero, ponderador=Decimal("0.2"), meta=10
    )
    MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=segundo, ponderador=Decimal("0.8"), meta=10
    )
    RegistroGestion.objects.create(
        fecha=timezone.localdate(),
        area=area,
        indicador=primero,
        funcionario=usuario,
        cantidad=10,
        estado="aprobada",
        puntua=True,
    )
    resumen = servicios.resumen_area(periodo, area)
    assert resumen["colectivo"] == Decimal("0.200")
    assert resumen["bajo_umbral_colectivo"] is True


def test_la_conducta_toma_el_periodo_de_su_fecha():
    periodo = _periodo(valor_reclamo=Decimal("-0.15"))
    area = _area()
    reclamo = AjusteConducta.objects.create(
        area=area, tipo="reclamo", fecha=timezone.localdate()
    )
    assert reclamo.periodo == periodo
    assert reclamo.valor == Decimal("-0.15")


# -------------------------------------------------------- concurrencia
def test_la_tarea_sube_su_version_en_cada_cambio(crear_usuario, centro):
    responsable = crear_usuario("resp2@test.cl", codigo="funcionario", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Tarea con versión",
        delegacion=centro,
        responsable=responsable,
        fecha_compromiso=timezone.localdate(),
        estado="en_proceso",
    )
    inicial = tarea.version
    tarea.estado = "pendiente"
    tarea.save(update_fields=["estado"])
    tarea.refresh_from_db()
    assert tarea.version == inicial + 1


def test_el_segundo_cierre_no_duplica_la_evidencia(cliente, crear_usuario, centro):
    delegado = crear_usuario("del2@test.cl", codigo="delegado", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Cierre simultáneo",
        delegacion=centro,
        responsable=delegado,
        fecha_compromiso=timezone.localdate(),
        estado="en_proceso",
    )
    cliente.force_login(delegado)
    url = reverse("tubo:tareas_cerrar", args=[tarea.pk])
    cliente.post(url, {"vinculo": "https://ejemplo.cl/uno"})
    cliente.post(url, {"vinculo": "https://ejemplo.cl/dos"})
    assert Evidencia.objects.filter(compromiso=tarea).count() == 1
    tarea.refresh_from_db()
    assert tarea.estado == "por_verificar"


# ------------------------------------------------------------ retención
def test_la_retencion_purga_solo_las_evidencias_vencidas(crear_usuario, centro):
    usuario = crear_usuario("ret@test.cl", codigo="funcionario", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Evidencias",
        delegacion=centro,
        responsable=usuario,
        fecha_compromiso=timezone.localdate(),
    )
    vieja = Evidencia.objects.create(
        compromiso=tarea, autor=usuario, vinculo="https://ejemplo.cl/vieja"
    )
    nueva = Evidencia.objects.create(
        compromiso=tarea, autor=usuario, vinculo="https://ejemplo.cl/nueva"
    )
    Evidencia.todos.filter(pk=vieja.pk).update(
        fecha=timezone.now() - timedelta(days=400)
    )
    call_command("retener_evidencias", dias=365)
    assert not Evidencia.todos.filter(pk=vieja.pk).exists()
    assert Evidencia.todos.filter(pk=nueva.pk).exists()
