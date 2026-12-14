"""Pruebas del módulo de cumplimiento (RNF-009)."""

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_el_funcionario_no_gestiona_las_solicitudes_del_titular(cliente, crear_usuario):
    funcionario = crear_usuario("fun-cumpl@test.cl", codigo="funcionario")
    cliente.force_login(funcionario)
    assert cliente.get(reverse("cumplimiento:solicitudes")).status_code == 403


def test_el_coordinador_lee_y_el_admin_gestiona(cliente, crear_usuario):
    coordinador = crear_usuario("coord-cumpl@test.cl", codigo="coordinador")
    cliente.force_login(coordinador)
    assert cliente.get(reverse("cumplimiento:solicitudes")).status_code == 200
    assert cliente.get(reverse("cumplimiento:consentimientos")).status_code == 200
    assert cliente.get(reverse("cumplimiento:solicitudes_nueva")).status_code == 403

    admin = crear_usuario("admin-cumpl@test.cl", codigo="admin")
    cliente.force_login(admin)
    assert cliente.get(reverse("cumplimiento:solicitudes_nueva")).status_code == 200


def test_el_menu_muestra_cumplimiento_al_admin(cliente, crear_usuario):
    admin = crear_usuario("admin-menu@test.cl", codigo="admin")
    cliente.force_login(admin)
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert "Solicitudes del titular" in respuesta.content.decode()
