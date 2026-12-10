"""Pruebas funcionales de listados, búsqueda, exportación y consulta.

Cubren el alcance por delegación en el servidor, la búsqueda parcial, la
exportación que respeta el filtro y la ficha de consulta.
"""

from io import BytesIO

import pytest
from django.urls import reverse
from openpyxl import load_workbook

from apps.ciudadanos.models import Vecino

pytestmark = pytest.mark.django_db


def _vecino(nombre, rut, territorio):
    return Vecino.objects.create(nombre=nombre, rut=rut, territorio=territorio)


def test_el_funcionario_solo_ve_su_delegacion(cliente, crear_usuario, centro, mar):
    _vecino("Ana Centro", "11111111-1", centro)
    _vecino("Beto Mar", "12222222-5", mar)
    usuario = crear_usuario(
        "funcionario@test.cl", codigo="funcionario", delegacion=centro
    )
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("ciudadanos:vecinos"))

    assert respuesta.status_code == 200
    assert [v.nombre for v in respuesta.context["object_list"]] == ["Ana Centro"]


def test_el_rol_global_ve_todas_las_delegaciones(cliente, crear_usuario, centro, mar):
    _vecino("Ana Centro", "11111111-1", centro)
    _vecino("Beto Mar", "12222222-5", mar)
    usuario = crear_usuario("admin@test.cl", codigo="admin", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("ciudadanos:vecinos"))

    assert len(respuesta.context["object_list"]) == 2


def test_el_delegado_no_gestiona_usuarios(cliente, crear_usuario, centro):
    crear_usuario("user_centro@test.cl", codigo="funcionario", delegacion=centro)
    usuario = crear_usuario("delegado@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(usuario)

    assert cliente.get(reverse("cuentas:usuarios")).status_code == 403


def test_el_supervisor_ve_todas_las_delegaciones(cliente, crear_usuario, centro, mar):
    crear_usuario("user_centro@test.cl", codigo="funcionario", delegacion=centro)
    crear_usuario("user_mar@test.cl", codigo="funcionario", delegacion=mar)
    usuario = crear_usuario("supervisor@test.cl", codigo="coordinador", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("cuentas:usuarios"))

    assert respuesta.status_code == 200
    correos = {u.email for u in respuesta.context["object_list"]}
    assert "user_centro@test.cl" in correos
    assert "user_mar@test.cl" in correos


def test_la_busqueda_es_parcial_y_no_distingue_mayusculas(cliente, crear_usuario, centro):
    _vecino("Rosa Alvarado", "11111111-1", centro)
    _vecino("Manuel Contreras", "12222222-5", centro)
    usuario = crear_usuario("admin@test.cl", codigo="admin", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("ciudadanos:vecinos"), {"q": "ALVAR"})

    assert [v.nombre for v in respuesta.context["object_list"]] == ["Rosa Alvarado"]


def test_la_exportacion_respeta_el_filtro(cliente, crear_usuario, centro):
    _vecino("Rosa Alvarado", "11111111-1", centro)
    _vecino("Manuel Contreras", "12222222-5", centro)
    usuario = crear_usuario("admin@test.cl", codigo="admin", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get(
        reverse("ciudadanos:vecinos"), {"exportar": "1", "q": "alvar"}
    )

    assert respuesta.status_code == 200
    assert "spreadsheetml" in respuesta["Content-Type"]
    hoja = load_workbook(BytesIO(respuesta.content)).active
    filas = list(hoja.iter_rows(values_only=True))
    assert len(filas) == 3  # fila de título + encabezado + la única coincidencia
    assert "generado el" in filas[0][0]
    assert filas[2][0] == "Rosa Alvarado"


def test_la_ficha_de_consulta_muestra_el_registro(cliente, crear_usuario, centro):
    vecino = _vecino("Rosa Alvarado", "11111111-1", centro)
    usuario = crear_usuario("admin@test.cl", codigo="admin", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get(
        reverse("ciudadanos:vecinos_consultar", args=[vecino.pk])
    )

    assert respuesta.status_code == 200
    assert b"Rosa Alvarado" in respuesta.content


def test_el_acotamiento_vale_al_ver_editar_y_borrar(cliente, crear_usuario, centro, mar):
    """No basta con acotar el listado: el detalle, la edición y las acciones de un
    registro de otra delegación responden 404 aunque se conozca la clave."""
    propio = _vecino("Ana Centro", "11111111-1", centro)
    ajeno = _vecino("Beto Mar", "12222222-5", mar)
    usuario = crear_usuario("func@test.cl", codigo="funcionario", delegacion=centro)
    cliente.force_login(usuario)

    assert cliente.get(
        reverse("ciudadanos:vecinos_consultar", args=[propio.pk])
    ).status_code == 200
    assert cliente.get(
        reverse("ciudadanos:vecinos_consultar", args=[ajeno.pk])
    ).status_code == 404
    assert cliente.get(
        reverse("ciudadanos:vecinos_editar", args=[ajeno.pk])
    ).status_code == 404
    cliente.post(reverse("ciudadanos:vecinos_desactivar", args=[ajeno.pk]))
    ajeno.refresh_from_db()
    assert ajeno.eliminado is None, "no debía tocar un vecino de otra delegación"


def test_la_api_acota_por_delegacion(cliente, crear_usuario, centro, mar):
    """La API aplica el mismo acotamiento que la web: no expone otra delegación."""
    _vecino("Ana Centro", "11111111-1", centro)
    _vecino("Beto Mar", "12222222-5", mar)
    usuario = crear_usuario("func@test.cl", codigo="funcionario", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get("/api/v1/neighbors/")

    assert respuesta.status_code == 200
    assert [v["name"] for v in respuesta.json()["results"]] == ["Ana Centro"]


def test_el_listado_pagina_y_ofrece_tamanos(cliente, crear_usuario, centro):
    """El listado arranca en 8 filas y el selector `?por=` permite ver más."""
    for i in range(20):
        _vecino(f"Vecino {i:02d}", f"{10_000_000 + i}-1", centro)
    usuario = crear_usuario("admin@test.cl", codigo="admin", delegacion=centro)
    cliente.force_login(usuario)

    por_defecto = cliente.get(reverse("ciudadanos:vecinos"))
    assert len(por_defecto.context["object_list"]) == 8
    assert list(por_defecto.context["tamanos_pagina"]) == [8, 16, 32, 64]

    ampliado = cliente.get(reverse("ciudadanos:vecinos"), {"por": "16"})
    assert len(ampliado.context["object_list"]) == 16

    invalido = cliente.get(reverse("ciudadanos:vecinos"), {"por": "99"})
    assert len(invalido.context["object_list"]) == 8


def test_el_listado_muestra_el_filtro_activo(cliente, crear_usuario, centro):
    _vecino("Ana Centro", "11111111-1", centro)
    cliente.force_login(crear_usuario("admin@test.cl", codigo="admin"))

    html = cliente.get(
        reverse("ciudadanos:vecinos"), {"q": "ana", "por": 16}
    ).content.decode()

    assert "Búsqueda: ana" in html
    assert "1 registro con «ana»" in html
    assert "?por=16" in html, "quitar la búsqueda debe conservar el tamaño de página"


def test_el_listado_sin_coincidencias_ensena_que_hacer(cliente, crear_usuario, centro):
    _vecino("Ana Centro", "11111111-1", centro)
    cliente.force_login(crear_usuario("admin@test.cl", codigo="admin"))

    html = cliente.get(reverse("ciudadanos:vecinos"), {"q": "zzz"}).content.decode()

    assert "Sin coincidencias para «zzz»" in html
    assert "Limpiar búsqueda" in html


def test_la_exportacion_conserva_el_filtro(cliente, crear_usuario, centro):
    _vecino("Ana Centro", "11111111-1", centro)
    cliente.force_login(crear_usuario("admin@test.cl", codigo="admin"))

    html = cliente.get(reverse("ciudadanos:vecinos"), {"q": "ana"}).content.decode()

    assert "exportar=1" in html and "q=ana" in html


def test_la_pagina_permite_saltar_al_contenido(cliente, crear_usuario):
    """Primer tabulador útil y atajos de teclado (WCAG 2.4.1)."""
    cliente.force_login(crear_usuario("admin@test.cl", codigo="admin"))

    html = cliente.get(reverse("panel:inicio")).content.decode()

    assert 'class="saltar"' in html and 'href="#contenido"' in html
    assert 'id="contenido"' in html
    assert 'id="atajos"' in html
