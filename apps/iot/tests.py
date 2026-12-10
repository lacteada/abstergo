"""Regla IoT: al borrar o dar de baja al usuario, sus tarjetas se bloquean.

El sensor nunca se elimina: se conserva la fila y el historial de accesos.
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.iot.models import Departamento, Residente, Sensor

pytestmark = pytest.mark.django_db
Usuario = get_user_model()


def _departamento():
    return Departamento.objects.create(numero="101", torre="A")


def _sensor(departamento, usuario=None):
    return Sensor.objects.create(
        codigo_sensor="AA11BB22", departamento=departamento, usuario=usuario
    )


def test_dar_de_baja_al_usuario_bloquea_sus_sensores():
    usuario = Usuario.objects.create_user(email="baja@test.cl", password="Clave.123")
    sensor = _sensor(_departamento(), usuario)

    usuario.eliminar()

    sensor.refresh_from_db()
    assert sensor.estado == Sensor.BLOQUEADO
    assert Sensor.objects.filter(pk=sensor.pk).exists()


def test_borrar_al_usuario_conserva_el_sensor_bloqueado():
    usuario = Usuario.objects.create_user(email="borrar@test.cl", password="Clave.123")
    sensor = _sensor(_departamento(), usuario)

    usuario.delete()

    sensor.refresh_from_db()
    assert sensor.estado == Sensor.BLOQUEADO
    assert sensor.usuario is None


def test_los_sensores_perdidos_y_bloqueados_siguen_visibles():
    departamento = _departamento()
    admin = Usuario.objects.create_user(email="admin-lista@test.cl", password="Clave.123")
    Residente.objects.create(
        usuario=admin, departamento=departamento, es_administrador=True
    )
    Sensor.objects.create(
        codigo_sensor="PERD01", departamento=departamento, estado=Sensor.PERDIDO
    )
    Sensor.objects.create(
        codigo_sensor="BLOQ01", departamento=departamento, estado=Sensor.BLOQUEADO
    )

    api = APIClient()
    api.force_authenticate(user=admin)
    respuesta = api.get(f"/api/v1/iot/sensors/?department={departamento.pk}")

    assert respuesta.status_code == 200
    codigos = {sensor["sensor_code"] for sensor in respuesta.json()["results"]}
    assert {"PERD01", "BLOQ01"} <= codigos


def test_quitar_al_residente_bloquea_sus_sensores():
    departamento = _departamento()
    admin = Usuario.objects.create_user(email="admin101@test.cl", password="Clave.123")
    Residente.objects.create(
        usuario=admin, departamento=departamento, es_administrador=True
    )
    usuario = Usuario.objects.create_user(email="inquilino@test.cl", password="Clave.123")
    residente = Residente.objects.create(usuario=usuario, departamento=departamento)
    sensor = _sensor(departamento, usuario)

    api = APIClient()
    api.force_authenticate(user=admin)
    respuesta = api.delete(f"/api/v1/iot/residents/{residente.pk}/")

    assert respuesta.status_code == 204
    sensor.refresh_from_db()
    assert sensor.estado == Sensor.BLOQUEADO
    assert Sensor.objects.filter(pk=sensor.pk).exists()
