"""Pruebas del healthcheck de operación."""

import pytest

pytestmark = pytest.mark.django_db


def test_el_healthcheck_responde_ok(cliente):
    respuesta = cliente.get("/health/")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok", "base": "ok"}
