"""Pruebas básicas de la API v1 que no cubren las apps de dominio."""

import json
from datetime import date
from decimal import Decimal

import pytest

from apps.organizacion.models import Cargo
from apps.sgr.models import (
    Area,
    Evidencia,
    Indicador,
    MetaIndicador,
    Periodo,
    Validacion,
)
from apps.tubo.models import TareaTubo

pytestmark = pytest.mark.django_db


def test_login_y_me(cliente, crear_usuario):
    crear_usuario("admin@test.cl", codigo="admin")

    respuesta = cliente.post(
        "/api/v1/auth/login/", {"email": "admin@test.cl", "password": "Clave.123"}
    )

    assert respuesta.status_code == 200
    token = respuesta.json()["access"]
    perfil = cliente.get("/api/v1/auth/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
    assert perfil.status_code == 200
    assert perfil.json()["role_code"] == "admin"


def test_sin_token_da_401(cliente):
    assert cliente.get("/api/v1/neighbors/").status_code == 401


def test_credenciales_invalidas_dan_401(cliente, crear_usuario):
    crear_usuario("admin@test.cl", codigo="admin")
    respuesta = cliente.post("/api/v1/auth/login/", {"email": "admin@test.cl", "password": "mala"})
    assert respuesta.status_code == 401


def test_la_api_deja_que_el_verificador_apruebe_una_evidencia_ajena(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Cierre ajeno",
        delegacion=centro,
        estado="por_verificar",
        responsable=funcionario,
    )
    Evidencia.objects.create(
        compromiso=tarea,
        autor=funcionario,
        vinculo="https://example.com/evidencia.pdf",
    )
    cliente.force_login(verificador)

    respuesta = cliente.post(
        f"/api/v1/tasks/{tarea.pk}/review/",
        data=json.dumps({"decision": "aprobada"}),
        content_type="application/json",
    )

    assert respuesta.status_code == 200
    tarea.refresh_from_db()
    assert tarea.estado == "realizada"
    assert Validacion.objects.filter(decision="aprobada").count() == 1


def test_la_api_rechaza_que_el_verificador_valide_lo_propio(cliente, crear_usuario, centro):
    tarea = TareaTubo.objects.create(
        titulo="Cierre propio",
        delegacion=centro,
        estado="por_verificar",
    )
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    Evidencia.objects.create(
        compromiso=tarea,
        autor=verificador,
        vinculo="https://example.com/evidencia.pdf",
    )
    cliente.force_login(verificador)

    respuesta = cliente.post(
        f"/api/v1/tasks/{tarea.pk}/review/",
        data=json.dumps({"decision": "aprobada"}),
        content_type="application/json",
    )

    assert respuesta.status_code == 403
    assert Validacion.objects.count() == 0


def _periodo_sgr(nombre="Q3 2026"):
    periodo, _ = Periodo.objects.get_or_create(
        nombre=nombre,
        defaults={"inicio": date(2026, 7, 1), "termino": date(2026, 9, 30)},
    )
    return periodo


def _area_sgr(centro, usuario, nombre="AP 1"):
    cargo = Cargo.objects.create(
        codigo=f"cargo-{nombre.lower().replace(' ', '-')}",
        nombre=f"Cargo {nombre}",
    )
    area = Area.objects.create(
        nombre=nombre,
        grupo="apoyo-administrativo",
        cargo=cargo,
        responsable=usuario,
        delegacion=centro,
    )
    indicador = Indicador.objects.create(nombre=f"Indicador {nombre}", grupo="apoyo-administrativo")
    periodo = _periodo_sgr()
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1"),
        meta=100,
    )
    return area, periodo


def test_el_resumen_sgr_responde_al_delegado(cliente, crear_usuario, centro):
    usuario = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    _area_sgr(centro, usuario, nombre="AP 1")
    cliente.force_login(usuario)

    respuesta = cliente.get("/api/v1/sgr/summary/")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["periodo"]["nombre"] == "Q3 2026"
    assert datos["cargos"][0]["areas"][0]["nombre"] == "AP 1"
    assert datos["resumen"][0]["area"] == "AP 1"
    assert "tubo" in datos


def test_el_resumen_sgr_no_expone_otra_delegacion(cliente, crear_usuario, centro, mar):
    usuario = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    _area_sgr(centro, usuario, nombre="AREA CENTRO")
    _area_sgr(mar, usuario, nombre="AREA MAR")
    cliente.force_login(usuario)

    respuesta = cliente.get("/api/v1/sgr/summary/")

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "AREA CENTRO" in contenido
    assert "AREA MAR" not in contenido


def test_el_funcionario_solo_ve_su_area_en_la_api(cliente, crear_usuario, centro):
    usuario = crear_usuario(
        "fun@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    otro = crear_usuario(
        "otro@test.cl", codigo="funcionario", cargo="gestor-social", delegacion=centro
    )
    _area_sgr(centro, usuario, nombre="MI AREA")
    _area_sgr(centro, otro, nombre="AREA AJENA")
    cliente.force_login(usuario)

    respuesta = cliente.get("/api/v1/sgr/summary/")

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "MI AREA" in contenido
    assert "AREA AJENA" not in contenido


def test_el_verificador_no_entra_al_resumen_sgr(cliente, crear_usuario):
    usuario = crear_usuario("ver@test.cl", codigo="verificador")
    cliente.force_login(usuario)

    assert cliente.get("/api/v1/sgr/summary/").status_code == 403


def test_el_resumen_sgr_sin_periodo_da_400(cliente, crear_usuario):
    usuario = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(usuario)

    assert cliente.get("/api/v1/sgr/summary/").status_code == 400
