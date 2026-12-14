"""Pruebas del catálogo de Cargos y de su permiso por módulo."""

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse

from apps.organizacion.models import Cargo, Territorio

pytestmark = pytest.mark.django_db


def test_el_cargo_deriva_codigo_y_referencia():
    cargo = Cargo.objects.create(nombre="Gestor Social")
    assert cargo.codigo == "gestor-social"
    assert cargo.referencia.startswith("CRG-")


def test_el_codigo_delegado_es_un_rol_y_no_un_cargo():
    cargo = Cargo(codigo="delegado", nombre="DELEGADO")
    with pytest.raises(ValidationError):
        cargo.full_clean()


def test_el_territorio_deriva_codigo_y_referencia(centro):
    territorio = Territorio.objects.create(nombre="Latorre", delegacion=centro)
    assert territorio.codigo == "latorre"
    assert territorio.referencia.startswith("TER-")


def test_solo_el_admin_administra_los_cargos(cliente, crear_usuario):
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)
    assert cliente.get(reverse("organizacion:cargos")).status_code == 200

    funcionario = crear_usuario("fun@test.cl", codigo="funcionario")
    cliente.force_login(funcionario)
    assert cliente.get(reverse("organizacion:cargos")).status_code == 403


def test_la_api_reserva_positions_al_admin(cliente, crear_usuario):
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)
    assert cliente.get("/api/v1/positions/").status_code == 200

    consulta = crear_usuario("con@test.cl", codigo="consulta")
    cliente.force_login(consulta)
    assert cliente.get("/api/v1/positions/").status_code == 403


def test_la_api_no_permite_crear_el_cargo_delegado(cliente, crear_usuario):
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)
    respuesta = cliente.post(
        "/api/v1/positions/",
        data={"code": "delegado", "name": "DELEGADO"},
        content_type="application/json",
    )
    assert respuesta.status_code == 400
    assert "delegado" in respuesta.content.decode().lower()
