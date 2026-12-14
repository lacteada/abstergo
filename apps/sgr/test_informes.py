"""Pruebas del informe de matriz por cargo y de sus pestañas."""

from datetime import date
from decimal import Decimal
from io import BytesIO

import pytest
from django.urls import reverse
from openpyxl import load_workbook

from apps.organizacion.models import Cargo
from apps.sgr import informes, servicios
from apps.sgr.models import Area, Indicador, MetaIndicador, Periodo, RegistroGestion
from apps.tubo.models import TareaTubo

pytestmark = pytest.mark.django_db


def _periodo(nombre="Q3 2026"):
    return Periodo.objects.create(
        nombre=nombre,
        inicio=date(2026, 7, 1),
        termino=date(2026, 9, 30),
    )


def _area(centro, usuario, cargo=None, nombre="Gestor Social 3"):
    return Area.objects.create(
        nombre=nombre,
        grupo="gestor-social",
        cargo=cargo,
        responsable=usuario,
        delegacion=centro,
    )


def _registro(area, indicador, usuario, cantidad):
    return RegistroGestion.objects.create(
        area=area,
        indicador=indicador,
        funcionario=usuario,
        fecha=date(2026, 8, 1),
        cantidad=cantidad,
        contacto_nombre="Ana Pérez",
        contacto_telefono="912345678",
    )


def test_el_informe_reproduce_el_ejemplo_del_cliente(crear_usuario, centro):
    usuario = crear_usuario(
        "fun@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    cargo = Cargo.objects.get(codigo="gestor-social")
    area = _area(centro, usuario, cargo=cargo)
    periodo = _periodo()
    datos = [
        ("Atención social", "0.25", "90", 28),
        ("Visita terreno", "0.20", "12", 4),
        ("Entrega informe", "0.20", "40", 0),
        ("Entrega beneficio", "0.20", "8", 110),
        ("Emergencia", "0.05", "10", 10),
    ]
    for nombre, ponderador, meta, cantidad in datos:
        indicador = Indicador.objects.create(nombre=nombre, grupo="gestor-social")
        MetaIndicador.objects.create(
            periodo=periodo,
            area=area,
            indicador=indicador,
            ponderador=Decimal(ponderador),
            meta=Decimal(meta),
        )
        if cantidad:
            _registro(area, indicador, usuario, cantidad)
    indicador = Indicador.objects.create(
        nombre="Soluciones de ingresos",
        grupo="gestor-social",
        unidad="porcentaje",
    )
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("0.10"),
        meta=Decimal("0.8"),
    )

    matriz = informes.matriz_area(periodo, area)

    assert matriz["total_cliente"] == Decimal("2.944")
    assert len(matriz["filas_cliente"]) == 6


def test_no_duplica_la_meta_general_y_la_personal(crear_usuario, centro):
    usuario = crear_usuario(
        "fun@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    area = _area(centro, usuario)
    periodo = _periodo("Q4 2026")
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("0.50"),
        meta=10,
    )
    propia = MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        funcionario=usuario,
        ponderador=Decimal("0.50"),
        meta=10,
    )

    resumen = servicios.resumen_area(periodo, area)

    assert len(resumen["filas"]) == 1
    assert resumen["filas"][0]["meta_registro"] == propia
    assert resumen["suma_ponderadores"] == Decimal("0.50")


def test_metas_por_cargo_responde_al_delegado(cliente, crear_usuario, centro):
    usuario = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cargo = Cargo.objects.create(codigo="apoyo-administrativo", nombre="Apoyo Administrativo")
    area = _area(centro, usuario, cargo=cargo, nombre="APOYO ADMINISTRATIVO 1")
    periodo = _periodo()
    indicador = Indicador.objects.create(nombre="Atención de usuario", grupo="apoyo-administrativo")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1"),
        meta=100,
    )
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("sgr:metas_por_cargo"))

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "APOYO ADMINISTRATIVO 1" in contenido
    assert "Atención de usuario" in contenido


def test_el_funcionario_solo_ve_su_area(cliente, crear_usuario, centro):
    usuario = crear_usuario(
        "fun@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    otro = crear_usuario(
        "otro@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    cargo = Cargo.objects.get(codigo="gestor-social")
    _periodo("Período del funcionario")
    _area(centro, usuario, cargo=cargo, nombre="MI AREA")
    _area(centro, otro, cargo=cargo, nombre="AREA AJENA")
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("sgr:metas_por_cargo"))

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "MI AREA" in contenido
    assert "AREA AJENA" not in contenido


def test_el_delegado_no_ve_otra_delegacion(cliente, crear_usuario, centro, mar):
    usuario = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cargo = Cargo.objects.create(codigo="apoyo-administrativo", nombre="Apoyo Administrativo")
    _periodo("Período del delegado")
    _area(centro, usuario, cargo=cargo, nombre="AREA CENTRO")
    _area(mar, usuario, cargo=cargo, nombre="AREA MAR")
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("sgr:metas_por_cargo"))

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "AREA CENTRO" in contenido
    assert "AREA MAR" not in contenido


def test_el_verificador_no_entra_a_metas_por_cargo(cliente, crear_usuario):
    usuario = crear_usuario("ver@test.cl", codigo="verificador")
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("sgr:metas_por_cargo"))

    assert respuesta.status_code == 403


def test_el_informe_se_exporta_a_excel(cliente, crear_usuario, centro):
    usuario = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cargo = Cargo.objects.create(codigo="apoyo-administrativo", nombre="Apoyo Administrativo")
    area = _area(centro, usuario, cargo=cargo, nombre="APOYO ADMINISTRATIVO 1")
    periodo = _periodo("Período de exportación")
    indicador = Indicador.objects.create(nombre="Atención de usuario", grupo="apoyo-administrativo")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1"),
        meta=100,
    )
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("sgr:metas_por_cargo") + "?exportar=1")

    assert respuesta.status_code == 200
    assert "spreadsheetml" in respuesta["Content-Type"]
    libro = load_workbook(BytesIO(respuesta.content))
    valores = [
        celda.value
        for fila in libro.active.iter_rows()
        for celda in fila
        if celda.value is not None
    ]
    assert "ITEM" in valores
    assert "CUMPLIMIENTO TOTAL PONDERADO" in valores
    assert "Atención de usuario" in valores


def test_el_resumen_del_tubo_cuenta_las_cinco_etapas(crear_usuario, centro):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    for estado in ("ingresada", "pendiente", "en_proceso", "por_verificar", "realizada"):
        TareaTubo.objects.create(
            titulo=f"Tarea {estado}",
            delegacion=centro,
            estado=estado,
            responsable=usuario,
        )

    filas = informes.resumen_tubo(centro)

    assert len(filas) == 1
    fila = filas[0]
    assert fila["ingresado"] == 1
    assert fila["pendiente"] == 1
    assert fila["en_proceso"] == 1
    assert fila["por_verificar"] == 1
    assert fila["en_proceso_cliente"] == 2
    assert fila["realizado"] == 1
    assert fila["porcentaje_realizado"] == 20.0


def test_las_pestanas_por_cargo_usan_la_hoja_del_cliente(crear_usuario, centro):
    usuario = crear_usuario(
        "fun@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    cargo = Cargo.objects.get(codigo="gestor-social")
    _area(centro, usuario, cargo=cargo)
    periodo = _periodo("Período de la hoja")

    cargos = informes.cargos_con_areas(periodo, centro)

    assert cargos[0]["hoja"] == "G. SOCIAL"
