"""Pruebas del Tubo de trabajo: alta, kanban, cambio de estado e historial."""

import json
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.tubo.models import TareaTubo

pytestmark = pytest.mark.django_db


def test_la_tarea_deriva_su_referencia(centro):
    tarea = TareaTubo.objects.create(titulo="Reparar la plaza", delegacion=centro)
    assert tarea.referencia.startswith("TUB-")
    assert tarea.estado == "ingresada"


def test_la_tabla_ofrece_el_siguiente_paso(cliente, crear_usuario, centro):
    """Cada estado tiene una acción visible: avanzar o cerrar con evidencia."""
    cliente.force_login(crear_usuario("del@test.cl", codigo="delegado", delegacion=centro))
    tarea = TareaTubo.objects.create(titulo="Compromiso", delegacion=centro)

    html = cliente.get(reverse("tubo:tareas")).content.decode()
    assert "Pasar a pendiente" in html

    tarea.estado = "en_proceso"
    tarea.save(update_fields=["estado"])
    html = cliente.get(reverse("tubo:tareas")).content.decode()
    assert ">Cerrar<" in html


def test_el_delegado_ve_el_kanban_de_su_delegacion(cliente, crear_usuario, centro, mar):
    TareaTubo.objects.create(titulo="Tarea del Centro", delegacion=centro)
    TareaTubo.objects.create(titulo="Tarea del Mar", delegacion=mar)

    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)
    respuesta = cliente.get(reverse("tubo:tablero"))
    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "Tarea del Centro" in contenido
    assert "Tarea del Mar" not in contenido


def test_mover_cambia_el_estado_de_la_tarea(cliente, crear_usuario, centro):
    tarea = TareaTubo.objects.create(titulo="Tarea", delegacion=centro)
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)
    respuesta = cliente.post(
        reverse("tubo:tareas_mover", args=[tarea.pk]),
        {"estado": "en_proceso"},
        HTTP_X_REQUESTED_WITH="XMLHttpRequest",
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "en_proceso"
    tarea.refresh_from_db()
    assert tarea.estado == "en_proceso"
    assert tarea.historial.count() == 1


def test_mover_guarda_la_nota_en_el_historial(cliente, crear_usuario, centro):
    tarea = TareaTubo.objects.create(titulo="Tarea con nota", delegacion=centro)
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)

    respuesta = cliente.post(
        reverse("tubo:tareas_mover", args=[tarea.pk]),
        {"estado": "en_proceso", "motivo": "Llamé a los vecinos"},
        HTTP_X_REQUESTED_WITH="XMLHttpRequest",
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["motivo"] == "Llamé a los vecinos"
    tarea.refresh_from_db()
    assert tarea.ultima_nota == "Llamé a los vecinos"
    assert tarea.historial.get().motivo == "Llamé a los vecinos"


def test_la_api_mueve_y_expone_la_nota(cliente, crear_usuario, centro):
    tarea = TareaTubo.objects.create(titulo="Tarea API", delegacion=centro)
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)

    respuesta = cliente.post(
        f"/api/v1/tasks/{tarea.pk}/move/",
        data=json.dumps({"status": "en_proceso", "note": "Nota desde la app"}),
        content_type="application/json",
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["last_note"] == "Nota desde la app"
    tarea.refresh_from_db()
    assert tarea.estado == "en_proceso"
    assert tarea.ultima_nota == "Nota desde la app"


def test_mover_rechaza_una_transicion_no_permitida(cliente, crear_usuario, centro):
    tarea = TareaTubo.objects.create(titulo="Tarea", delegacion=centro)
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)
    respuesta = cliente.post(reverse("tubo:tareas_mover", args=[tarea.pk]), {"estado": "realizada"})
    assert respuesta.status_code == 400
    tarea.refresh_from_db()
    assert tarea.estado == "ingresada"


def test_la_tarea_vencida_se_marca(centro):
    ayer = timezone.localdate() - timedelta(days=1)
    tarea = TareaTubo.objects.create(
        titulo="Atrasada", delegacion=centro, estado="pendiente", fecha_compromiso=ayer
    )
    assert tarea.vencida is True
    assert tarea.dias_atraso == 1
    tarea.estado = "realizada"
    assert tarea.vencida is False


def test_la_api_de_tareas_responde_al_admin(cliente, crear_usuario):
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)
    assert cliente.get("/api/v1/tasks/").status_code == 200

    consulta = crear_usuario("con@test.cl", codigo="consulta")
    cliente.force_login(consulta)
    assert cliente.get("/api/v1/tasks/").status_code == 403


def test_el_kanban_destaca_las_tareas_atrasadas(cliente, crear_usuario, centro):
    ayer = timezone.localdate() - timedelta(days=3)
    TareaTubo.objects.create(
        titulo="Reparar la plaza",
        delegacion=centro,
        estado="pendiente",
        fecha_compromiso=ayer,
    )
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)

    respuesta = cliente.get(reverse("tubo:tablero"))

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "kanban-tarjeta-atrasada" in contenido
    assert "Atrasada · 3 días" in contenido
    assert "1 atrasada" in contenido


def test_la_atencion_pasa_al_tubo_solo_al_pedirlo(cliente, crear_usuario, centro):
    """La atención no entra sola al tubo: se envía a mano con el botón (RF-021)."""
    from apps.atenciones.models import Atencion
    from apps.catalogos.models import TipoAtencion
    from apps.ciudadanos.models import Vecino

    vecino = Vecino.objects.create(nombre="Ana", rut="11111111-1", territorio=centro)
    tipo = TipoAtencion.objects.create(nombre="Consulta")
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)

    atencion = Atencion.objects.create(
        vecino=vecino,
        tipo_atencion=tipo,
        delegacion=centro,
        funcionario=funcionario,
        motivo="Poda",
    )

    # Nada automático: todavía no hay compromiso.
    assert not TareaTubo.todos.filter(atencion=atencion).exists()

    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)
    cliente.post(reverse("tubo:enviar", args=["atencion", atencion.pk]))

    compromiso = TareaTubo.todos.get(atencion=atencion)
    assert compromiso.delegacion == centro
    assert compromiso.estado == "ingresada"
    assert compromiso.responsable == funcionario
    assert compromiso.vecino == vecino

    # Reenviarla no duplica el compromiso.
    cliente.post(reverse("tubo:enviar", args=["atencion", atencion.pk]))
    assert TareaTubo.todos.filter(atencion=atencion).count() == 1


def test_la_carta_se_desactiva_y_reactiva(cliente, crear_usuario, centro):
    from apps.tubo.models import Carta

    carta = Carta.objects.create(asunto="Oficio a la alcaldesa", delegacion=centro)
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)

    cliente.post(reverse("tubo:cartas_desactivar", args=[carta.pk]))
    carta.refresh_from_db()
    assert carta.eliminado is not None

    cliente.post(reverse("tubo:cartas_reactivar", args=[carta.pk]))
    carta.refresh_from_db()
    assert carta.eliminado is None


def test_el_kanban_de_cartas_agrupa_por_estado(cliente, crear_usuario, centro):
    from apps.tubo.models import Carta

    Carta.objects.create(asunto="Oficio A", delegacion=centro, estado="en_proceso")
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)

    respuesta = cliente.get(reverse("tubo:cartas_kanban"))

    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "data-kanban" in contenido
    assert "Oficio A" in contenido
    assert "En proceso" in contenido


def test_mover_una_carta_cambia_su_estado(cliente, crear_usuario, centro):
    from apps.tubo.models import Carta

    carta = Carta.objects.create(asunto="Oficio B", delegacion=centro, estado="en_proceso")
    delegado = crear_usuario("del@test.cl", codigo="delegado", delegacion=centro)
    cliente.force_login(delegado)

    respuesta = cliente.post(reverse("tubo:cartas_mover", args=[carta.pk]), {"estado": "aprobada"})

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "aprobada"
    carta.refresh_from_db()
    assert carta.estado == "aprobada"


def test_el_verificador_no_valida_su_propia_evidencia(cliente, crear_usuario, centro):
    from apps.sgr.models import Evidencia, Validacion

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
        reverse("tubo:tareas_verificar", args=[tarea.pk]),
        {"decision": "aprobada"},
    )

    assert respuesta.status_code == 403
    assert Validacion.objects.count() == 0


def test_el_verificador_aprueba_la_evidencia_de_otro(cliente, crear_usuario, centro):
    from apps.sgr.models import Evidencia, Validacion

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
        reverse("tubo:tareas_verificar", args=[tarea.pk]),
        {"decision": "aprobada"},
    )

    assert respuesta.status_code == 302
    tarea.refresh_from_db()
    assert tarea.estado == "realizada"
    assert Validacion.objects.filter(decision="aprobada").count() == 1


def test_el_verificador_no_verifica_una_tarea_fuera_de_cola(cliente, crear_usuario, centro):
    from apps.sgr.models import Evidencia, Validacion

    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Aún en proceso",
        delegacion=centro,
        estado="en_proceso",
        responsable=funcionario,
    )
    Evidencia.objects.create(
        compromiso=tarea,
        autor=funcionario,
        vinculo="https://example.com/evidencia.pdf",
    )
    cliente.force_login(verificador)

    respuesta = cliente.post(
        reverse("tubo:tareas_verificar", args=[tarea.pk]),
        {"decision": "aprobada"},
    )

    assert respuesta.status_code == 302
    assert Validacion.objects.count() == 0


def test_la_cola_no_ofrece_verificar_a_quien_solo_lee(cliente, crear_usuario, centro):
    """Coordinador ve la cola, pero la decisión es del verificador."""
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    coordinador = crear_usuario("coor@test.cl", codigo="coordinador", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Cierre por revisar",
        delegacion=centro,
        estado="por_verificar",
        responsable=funcionario,
    )
    cliente.force_login(coordinador)

    contenido = cliente.get(reverse("tubo:por_verificar")).content.decode()

    assert tarea.referencia in contenido
    assert "Revisar la siguiente" not in contenido
    assert reverse("tubo:tareas_verificar", args=[tarea.pk]) not in contenido


def test_el_verificador_ve_la_accion_verificar_en_la_cola(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Cierre por revisar",
        delegacion=centro,
        estado="por_verificar",
        responsable=funcionario,
    )
    cliente.force_login(verificador)

    contenido = cliente.get(reverse("tubo:por_verificar")).content.decode()

    assert reverse("tubo:tareas_verificar", args=[tarea.pk]) in contenido


def test_el_tablero_usa_el_lenguaje_del_cliente(cliente, crear_usuario, centro):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("tubo:tablero"))

    contenido = respuesta.content.decode()
    assert "Tubo de trabajo" in contenido
    assert "Ingresado" in contenido


def test_el_funcionario_no_mueve_compromisos_ajenos(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    otro = crear_usuario("otro@test.cl", codigo="funcionario", delegacion=centro)
    tarea = TareaTubo.objects.create(titulo="Ajena", delegacion=centro, responsable=otro)
    cliente.force_login(funcionario)

    respuesta = cliente.post(
        reverse("tubo:tareas_mover", args=[tarea.pk]),
        {"estado": "pendiente"},
        HTTP_X_REQUESTED_WITH="XMLHttpRequest",
    )

    assert respuesta.status_code == 403
    tarea.refresh_from_db()
    assert tarea.estado == "ingresada"


def test_el_funcionario_mueve_su_propio_compromiso(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Propia", delegacion=centro, responsable=funcionario
    )
    cliente.force_login(funcionario)

    respuesta = cliente.post(
        reverse("tubo:tareas_mover", args=[tarea.pk]),
        {"estado": "pendiente"},
        HTTP_X_REQUESTED_WITH="XMLHttpRequest",
    )

    assert respuesta.status_code == 200
    tarea.refresh_from_db()
    assert tarea.estado == "pendiente"


def test_el_funcionario_no_reasigna_ningun_compromiso(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    otro = crear_usuario("otro@test.cl", codigo="funcionario", delegacion=centro)
    propia = TareaTubo.objects.create(
        titulo="Propia", delegacion=centro, responsable=funcionario
    )
    ajena = TareaTubo.objects.create(titulo="Ajena", delegacion=centro, responsable=otro)
    cliente.force_login(funcionario)

    for tarea in (propia, ajena):
        respuesta = cliente.post(
            reverse("tubo:tareas_reasignar", args=[tarea.pk]), {"responsable": otro.pk}
        )
        assert respuesta.status_code == 403

    propia.refresh_from_db()
    ajena.refresh_from_db()
    assert propia.responsable == funcionario
    assert ajena.responsable == otro


def test_el_funcionario_no_edita_ni_cierra_compromisos_ajenos(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    otro = crear_usuario("otro@test.cl", codigo="funcionario", delegacion=centro)
    propia = TareaTubo.objects.create(
        titulo="Propia", delegacion=centro, responsable=funcionario, estado="en_proceso"
    )
    ajena = TareaTubo.objects.create(
        titulo="Ajena", delegacion=centro, responsable=otro, estado="en_proceso"
    )
    cliente.force_login(funcionario)

    assert cliente.get(reverse("tubo:tareas_editar", args=[propia.pk])).status_code == 200
    assert cliente.get(reverse("tubo:tareas_editar", args=[ajena.pk])).status_code == 403
    assert cliente.get(reverse("tubo:tareas_cerrar", args=[propia.pk])).status_code == 200
    assert cliente.get(reverse("tubo:tareas_cerrar", args=[ajena.pk])).status_code == 403


def test_la_api_no_deja_que_el_funcionario_toque_compromisos_ajenos(
    cliente, crear_usuario, centro
):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    otro = crear_usuario("otro@test.cl", codigo="funcionario", delegacion=centro)
    propia = TareaTubo.objects.create(
        titulo="Propia", delegacion=centro, responsable=funcionario
    )
    ajena = TareaTubo.objects.create(titulo="Ajena", delegacion=centro, responsable=otro)
    cliente.force_login(funcionario)

    mover = cliente.post(
        f"/api/v1/tasks/{ajena.pk}/move/",
        data=json.dumps({"status": "pendiente"}),
        content_type="application/json",
    )
    editar = cliente.patch(
        f"/api/v1/tasks/{ajena.pk}/",
        data=json.dumps({"title": "Cambiada"}),
        content_type="application/json",
    )
    reasignar = cliente.patch(
        f"/api/v1/tasks/{propia.pk}/",
        data=json.dumps({"assignee": otro.pk}),
        content_type="application/json",
    )

    assert mover.status_code == 403
    assert editar.status_code == 403
    assert reasignar.status_code == 403
    ajena.refresh_from_db()
    propia.refresh_from_db()
    assert ajena.titulo == "Ajena"
    assert propia.responsable == funcionario


def test_el_funcionario_ve_solo_sus_compromisos_en_el_tablero(cliente, crear_usuario, centro):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    otro = crear_usuario("otro@test.cl", codigo="funcionario", delegacion=centro)
    TareaTubo.objects.create(titulo="MIA", delegacion=centro, responsable=usuario)
    TareaTubo.objects.create(titulo="AJENA", delegacion=centro, responsable=otro)
    cliente.force_login(usuario)

    respuesta = cliente.get(reverse("tubo:tablero"))
    contenido = respuesta.content.decode()
    assert "MIA" in contenido
    assert "AJENA" not in contenido

    respuesta = cliente.get(reverse("tubo:tablero") + "?mios=0")
    contenido = respuesta.content.decode()
    assert "AJENA" in contenido
