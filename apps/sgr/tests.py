"""Pruebas de la Matriz SGR: cálculo puro, reglas del 4° trimestre y permisos."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

from apps.sgr import calculos, servicios
from apps.sgr.models import (
    AjusteConducta,
    Area,
    Ausencia,
    Comentario,
    Evidencia,
    Indicador,
    MetaIndicador,
    Periodo,
    RegistroGestion,
    Validacion,
)
from apps.sgr.validaciones import en_semana_actual, evaluar_puntaje, lunes_de, valor_conducta

pytestmark = pytest.mark.django_db


def test_el_porcentaje_se_recorta_en_el_tope():
    assert calculos.porcentaje(100, 100) == Decimal("1")
    assert calculos.porcentaje(150, 100) == Decimal("1.2")
    assert calculos.porcentaje(0, 100) == Decimal("0")
    assert calculos.porcentaje(10, 0) == Decimal("0")


def test_el_ponderado_multiplica_ponderador_por_porcentaje():
    assert calculos.ponderado(Decimal("0.2"), 150, 100) == Decimal("0.240")


def test_el_semaforo_usa_el_objetivo_al_dia():
    assert calculos.semaforo(Decimal("1.30"), Decimal("1.187")) == calculos.VERDE
    assert calculos.semaforo(Decimal("0.90"), Decimal("1.187")) == calculos.NARANJA
    assert calculos.semaforo(Decimal("0.70"), Decimal("1.187")) == calculos.ROJO


def test_el_total_ponderado_no_pasa_del_150():
    assert calculos.total_ponderado([Decimal("1.0"), Decimal("1.0")]) == Decimal("1.5")


def test_la_semana_cierra_el_lunes_siguiente():
    hoy = timezone.localdate()
    assert en_semana_actual(hoy, hoy) is True
    assert en_semana_actual(hoy - timedelta(days=8), hoy) is False
    assert lunes_de(hoy).weekday() == 0


def test_el_valor_de_la_conducta():
    assert valor_conducta("reclamo") == Decimal("-0.2")
    assert valor_conducta("felicitacion") == Decimal("0.1")


def _area():
    return Area.objects.create(nombre="Gestor Social 1", grupo="gestor-social")


def test_el_registro_no_supera_los_siete_del_dia(crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(nombre="Visita terreno", grupo="gestor-social")
    hoy = timezone.localdate()
    for _ in range(7):
        RegistroGestion.objects.create(
            fecha=hoy, area=area, indicador=indicador, funcionario=usuario
        )
    octavo = RegistroGestion(fecha=hoy, area=area, indicador=indicador, funcionario=usuario)
    with pytest.raises(ValidationError):
        octavo.clean()


def test_el_registro_rechaza_una_semana_pasada(crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(nombre="Operativo", grupo="gestor-social")
    registro = RegistroGestion(
        fecha=timezone.localdate() - timedelta(days=14),
        area=area,
        indicador=indicador,
        funcionario=usuario,
    )
    with pytest.raises(ValidationError):
        registro.clean()


def test_el_tablero_responde_al_admin(cliente, crear_usuario):
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)
    assert cliente.get(reverse("sgr:tablero")).status_code == 200


def test_la_api_de_registros_lee_el_contexto_y_escribe_solo_quien_corresponde(
    cliente, crear_usuario
):
    admin = crear_usuario("admin@test.cl", codigo="admin")
    cliente.force_login(admin)
    assert cliente.get("/api/v1/sgr-records/").status_code == 200

    verificador = crear_usuario("ver@test.cl", codigo="verificador")
    cliente.force_login(verificador)
    # Lee el contexto de la actividad que respalda la evidencia.
    assert cliente.get("/api/v1/sgr-records/").status_code == 200
    # No escribe registros: esa potestad sigue en admin, delegado y funcionario.
    assert (
        cliente.post("/api/v1/sgr-records/", data={}, content_type="application/json").status_code
        == 403
    )


def test_los_periodos_calculan_sus_dias():
    periodo = Periodo.objects.create(
        nombre="3er trimestre 2026",
        inicio=timezone.localdate(),
        termino=timezone.localdate() + timedelta(days=90),
    )
    assert periodo.dias_totales == 91


def test_regla_de_puntaje_del_correo():
    assert evaluar_puntaje("ejecutada", "externo", "Ana", "912345678")[0] is True
    assert evaluar_puntaje("preparatoria", "externo", "Ana", "912345678")[0] is False
    assert evaluar_puntaje("ejecutada", "delegado", "Ana", "912345678")[0] is False
    assert evaluar_puntaje("ejecutada", "externo", "", "")[0] is False


def test_el_registro_guarda_si_puntua(crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    con_punto = RegistroGestion.objects.create(
        fecha=timezone.localdate(),
        area=area,
        indicador=indicador,
        funcionario=usuario,
        contacto_nombre="Ana",
        contacto_telefono="912345678",
    )
    assert con_punto.puntua is True
    sin_punto = RegistroGestion.objects.create(
        fecha=timezone.localdate(),
        area=area,
        indicador=indicador,
        funcionario=usuario,
        etapa="preparatoria",
        contacto_nombre="Ana",
        contacto_telefono="912345678",
    )
    assert sin_punto.puntua is False
    assert sin_punto.motivo_no_puntua


def test_un_periodo_cerrado_bloquea_el_registro(crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    hoy = timezone.localdate()
    Periodo.objects.create(
        nombre="Trimestre cerrado",
        inicio=hoy - timedelta(days=5),
        termino=hoy + timedelta(days=5),
        situacion="cerrado",
    )
    registro = RegistroGestion(fecha=hoy, area=area, indicador=indicador, funcionario=usuario)
    with pytest.raises(ValidationError):
        registro.clean()


def test_los_topes_son_configurables_por_periodo():
    periodo = Periodo.objects.create(
        nombre="Trimestre con tope 150",
        inicio=timezone.localdate(),
        termino=timezone.localdate() + timedelta(days=90),
        tope_item=Decimal("1.5"),
    )
    assert calculos.porcentaje(200, 100, periodo.tope_item) == Decimal("1.5")


def test_la_validacion_no_la_puede_hacer_quien_registra(crear_usuario):
    autor = crear_usuario("fun@test.cl", codigo="funcionario")
    verificador = crear_usuario("ver@test.cl", codigo="verificador")
    area = _area()
    indicador = Indicador.objects.create(
        nombre="Con evidencia", grupo="gestor-social", requiere_evidencia=True
    )
    registro = RegistroGestion.objects.create(
        fecha=timezone.localdate(), area=area, indicador=indicador, funcionario=autor
    )
    evidencia = Evidencia.objects.create(
        registro=registro, vinculo="https://ejemplo.cl/foto", autor=autor
    )
    propia = Validacion(evidencia=evidencia, verificador=autor, decision="aprobada")
    with pytest.raises(ValidationError):
        propia.clean()

    Validacion.objects.create(evidencia=evidencia, verificador=verificador, decision="aprobada")
    registro.refresh_from_db()
    evidencia.refresh_from_db()
    assert evidencia.estado_revision == "aprobada"
    assert registro.estado == "aprobada"


def test_la_ausencia_descuenta_la_meta_al_dia():
    area = _area()
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    hoy = timezone.localdate()
    periodo = Periodo.objects.create(
        nombre="Período con ausencia",
        inicio=hoy - timedelta(days=30),
        termino=hoy + timedelta(days=30),
    )
    MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=indicador, ponderador=Decimal("1"), meta=100
    )
    sin_ausencia = servicios.resumen_area(periodo, area)
    Ausencia.objects.create(
        area=area,
        periodo=periodo,
        tipo="licencia",
        desde=hoy - timedelta(days=5),
        hasta=hoy,
    )
    con_ausencia = servicios.resumen_area(periodo, area)
    assert con_ausencia["esperado"] < sin_ausencia["esperado"]


def test_el_reclamo_toma_el_valor_del_cargo():
    from apps.organizacion.models import Cargo

    cargo = Cargo.objects.create(
        nombre="Apoyo Administrativo", valor_reclamo=Decimal("-0.30")
    )
    area = Area.objects.create(nombre="AP 1", grupo="apoyo-administrativo", cargo=cargo)
    reclamo = AjusteConducta.objects.create(area=area, tipo="reclamo")
    assert reclamo.valor == Decimal("-0.30")
    assert valor_conducta("reclamo") == Decimal("-0.20")


def test_la_felicitacion_exige_respaldo():
    area = _area()
    sin_respaldo = AjusteConducta(area=area, tipo="felicitacion")
    with pytest.raises(ValidationError):
        sin_respaldo.clean()
    con_respaldo = AjusteConducta(area=area, tipo="felicitacion", respaldo="Oficio 12")
    con_respaldo.clean()


def test_el_resumen_marca_los_items_bajo_umbral():
    area = _area()
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    hoy = timezone.localdate()
    periodo = Periodo.objects.create(
        nombre="Período en curso",
        inicio=hoy - timedelta(days=10),
        termino=hoy + timedelta(days=10),
    )
    MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=indicador, ponderador=Decimal("1"), meta=100
    )
    resumen = servicios.resumen_area(periodo, area)
    assert resumen["filas"][0]["bajo_umbral"] is True
    assert resumen["filas"][0]["en_tope"] is False


def test_el_generador_crea_alertas_de_tareas_vencidas(centro):
    from apps.sgr import alertas
    from apps.sgr.models import Alerta
    from apps.tubo.models import TareaTubo

    ayer = timezone.localdate() - timedelta(days=1)
    TareaTubo.objects.create(
        titulo="Atrasada", delegacion=centro, estado="pendiente", fecha_compromiso=ayer
    )
    assert alertas.generar_alertas() >= 1
    assert Alerta.todos.filter(tipo="tarea-vencida", resuelta=False).exists()
    assert alertas.generar_alertas() == 0


def test_la_edicion_rechaza_una_version_antigua(crear_usuario):
    from apps.sgr.forms import RegistroGestionForm

    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    registro = RegistroGestion.objects.create(
        fecha=timezone.localdate(), area=area, indicador=indicador, funcionario=usuario
    )
    registro.refresh_from_db()
    version_vieja = registro.version
    registro.cantidad = 2
    registro.save()
    registro.refresh_from_db()
    assert registro.version == version_vieja + 1

    formulario = RegistroGestionForm(data={"version": version_vieja}, instance=registro)
    assert formulario.is_valid() is False
    assert "Otro usuario modificó" in str(formulario.errors)


def test_el_generador_marca_ingresos_sospechosos(crear_usuario):
    from apps.sgr import alertas
    from apps.sgr.models import Alerta

    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(nombre="Atención", grupo="gestor-social")
    hoy = timezone.localdate()
    periodo = Periodo.objects.create(
        nombre="Período teléfono",
        inicio=hoy - timedelta(days=5),
        termino=hoy + timedelta(days=5),
    )
    for _ in range(5):
        RegistroGestion.objects.create(
            fecha=hoy,
            area=area,
            indicador=indicador,
            funcionario=usuario,
            contacto_nombre="Ana",
            contacto_telefono="+56900000000",
        )
    assert alertas.generar_alertas(periodo) >= 1
    assert Alerta.todos.filter(tipo="ingreso-sospechoso").exists()


# -------------------------------- Cierre de compromiso y verificación
def _datos_registro(usuario, area, indicador, **extra):
    datos = {
        "fecha": timezone.localdate().isoformat(),
        "area": area.pk,
        "indicador": indicador.pk,
        "funcionario": usuario.pk,
        "cantidad": 1,
        "etapa": "ejecutada",
        "tipo_solicitante": "externo",
        "estado": "registrada",
        "actividad": "visita",
    }
    datos.update(extra)
    return datos


def _compromiso(centro, responsable):
    from apps.tubo.models import TareaTubo

    return TareaTubo.objects.create(
        titulo="Poda de la plaza",
        delegacion=centro,
        responsable=responsable,
        fecha_compromiso=timezone.localdate(),
        estado="en_proceso",
    )


def test_la_actividad_ya_no_exige_evidencia_al_crearse(cliente, crear_usuario):
    """La evidencia se pide al cerrar el compromiso, no al registrar la gestión."""
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(
        nombre="Con evidencia", grupo="gestor-social", requiere_evidencia=True
    )
    cliente.force_login(usuario)
    respuesta = cliente.post(
        reverse("sgr:registros_nueva"),
        _datos_registro(
            usuario, area, indicador, contacto_nombre="Ana", contacto_telefono="912345678"
        ),
    )
    assert respuesta.status_code == 302
    assert RegistroGestion.objects.count() == 1
    assert Evidencia.objects.count() == 0


def test_la_api_crea_el_registro_sin_evidencia(cliente, crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    area = _area()
    indicador = Indicador.objects.create(
        nombre="Con evidencia", grupo="gestor-social", requiere_evidencia=True
    )
    cliente.force_login(usuario)
    respuesta = cliente.post(
        "/api/v1/sgr-records/",
        {
            "date": timezone.localdate().isoformat(),
            "area": area.pk,
            "indicator": indicador.pk,
            "staff": usuario.pk,
            "quantity": 1,
            "stage": "ejecutada",
            "requester_type": "externo",
            "status": "registrada",
            "activity": "visita",
        },
    )
    assert respuesta.status_code == 201


def test_cerrar_el_compromiso_exige_evidencia(cliente, crear_usuario, centro):
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    tarea = _compromiso(centro, funcionario)
    cliente.force_login(funcionario)

    sin_evidencia = cliente.post(reverse("tubo:tareas_cerrar", args=[tarea.pk]), {})
    assert sin_evidencia.status_code == 400
    tarea.refresh_from_db()
    assert tarea.estado == "en_proceso"

    respuesta = cliente.post(
        reverse("tubo:tareas_cerrar", args=[tarea.pk]),
        {"vinculo": "https://ejemplo.cl/respaldo", "tipo": "informe"},
    )
    assert respuesta.status_code == 302
    tarea.refresh_from_db()
    assert tarea.estado == "por_verificar"
    evidencia = Evidencia.objects.get()
    assert evidencia.compromiso == tarea
    assert evidencia.autor == funcionario


def test_solo_el_verificador_da_el_compromiso_por_realizado(cliente, crear_usuario, centro):
    from apps.tubo.models import TareaTubo

    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = _compromiso(centro, funcionario)
    Evidencia.objects.create(compromiso=tarea, autor=funcionario, vinculo="https://ejemplo.cl/foto")
    TareaTubo.objects.filter(pk=tarea.pk).update(estado="por_verificar")
    tarea.refresh_from_db()

    cliente.force_login(funcionario)
    propio = cliente.post(
        reverse("tubo:tareas_mover", args=[tarea.pk]),
        {"estado": "realizada"},
        HTTP_X_REQUESTED_WITH="XMLHttpRequest",
    )
    # Quien no verifica no «realiza»: su arrastre se normaliza a por_verificar,
    # pero el compromiso ya estaba así, de modo que no cambia de estado.
    assert propio.status_code == 200
    tarea.refresh_from_db()
    assert tarea.estado == "por_verificar"

    cliente.force_login(verificador)
    aprobada = cliente.post(
        reverse("tubo:tareas_verificar", args=[tarea.pk]),
        {"decision": "aprobada", "observacion": "Todo bien"},
    )
    assert aprobada.status_code == 302
    tarea.refresh_from_db()
    assert tarea.estado == "realizada"


def test_el_verificador_devuelve_el_compromiso_a_proceso(cliente, crear_usuario, centro):
    from apps.tubo.models import TareaTubo

    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = _compromiso(centro, funcionario)
    Evidencia.objects.create(compromiso=tarea, autor=funcionario, vinculo="https://ejemplo.cl/foto")
    TareaTubo.objects.filter(pk=tarea.pk).update(estado="por_verificar")

    cliente.force_login(verificador)
    respuesta = cliente.post(
        reverse("tubo:tareas_verificar", args=[tarea.pk]),
        {"decision": "correccion", "observacion": "Falta la firma"},
    )
    assert respuesta.status_code == 302
    tarea.refresh_from_db()
    assert tarea.estado == "en_proceso"
    assert Evidencia.objects.get().estado_revision == "correccion"


def test_la_cola_de_verificacion_lista_lo_cerrado(cliente, crear_usuario, centro):
    from apps.tubo.models import TareaTubo

    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = _compromiso(centro, funcionario)
    TareaTubo.objects.filter(pk=tarea.pk).update(estado="por_verificar")

    cliente.force_login(verificador)
    respuesta = cliente.get(reverse("tubo:por_verificar"))
    assert respuesta.status_code == 200
    assert tarea.referencia in respuesta.content.decode()


def test_el_verificador_abre_el_archivo_de_la_evidencia(
    cliente, crear_usuario, centro, mar, tmp_path, settings
):
    from django.core.files.uploadedfile import SimpleUploadedFile

    from apps.tubo.models import TareaTubo

    settings.MEDIA_ROOT = tmp_path
    funcionario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    verificador = crear_usuario("ver@test.cl", codigo="verificador", delegacion=centro)
    tarea = TareaTubo.objects.create(
        titulo="Cierre con archivo",
        delegacion=centro,
        estado="por_verificar",
        responsable=funcionario,
    )
    evidencia = Evidencia.objects.create(
        compromiso=tarea,
        autor=funcionario,
        archivo=SimpleUploadedFile("respaldo.png", b"PNG", content_type="image/png"),
    )
    url = reverse("sgr:evidencias_archivo", args=[evidencia.pk])
    cliente.force_login(verificador)

    pagina = cliente.get(reverse("tubo:tareas_verificar", args=[tarea.pk]))
    assert pagina.status_code == 200
    assert url in pagina.content.decode()
    assert "media/" not in pagina.content.decode()

    archivo = cliente.get(url)
    assert archivo.status_code == 200
    assert b"".join(archivo.streaming_content) == b"PNG"

    ajeno = crear_usuario("ver2@test.cl", codigo="verificador", delegacion=mar)
    cliente.force_login(ajeno)
    assert cliente.get(url).status_code == 404


def test_la_meta_se_puede_asignar_a_un_funcionario(crear_usuario, centro):
    from apps.organizacion.models import Delegacion

    usuario = crear_usuario("fun@test.cl", codigo="funcionario", delegacion=centro)
    area = Area.objects.create(nombre="Gestor 1", grupo="gestor-social", delegacion=centro)
    indicador = Indicador.objects.create(nombre="Visitas", grupo="gestor-social")
    hoy = timezone.localdate()
    periodo = Periodo.objects.create(
        nombre="Período de asignación",
        inicio=hoy - timedelta(days=5),
        termino=hoy + timedelta(days=5),
    )
    general = MetaIndicador.objects.create(
        periodo=periodo, area=area, indicador=indicador, ponderador=1, meta=10
    )
    propia = MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        funcionario=usuario,
        ponderador=1,
        meta=5,
    )
    assert general.pk != propia.pk
    # Un segundo funcionario también recibe su meta del mismo ítem.
    otro = crear_usuario("otro@test.cl", codigo="funcionario", delegacion=centro)
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        funcionario=otro,
        ponderador=1,
        meta=5,
    )
    assert MetaIndicador.objects.filter(periodo=periodo).count() == 3
    assert Delegacion.objects.count() == 1


def test_el_ajuste_de_conductas_respeta_los_topes_del_periodo():
    from apps.sgr.validaciones import ajuste_conductas

    hoy = timezone.localdate()
    periodo = Periodo.objects.create(
        nombre="Período con topes",
        inicio=hoy - timedelta(days=5),
        termino=hoy + timedelta(days=5),
        tope_felicitaciones=1,
        tope_reclamos=1,
        tope_ajuste=Decimal("0.30"),
    )
    area = _area()
    AjusteConducta.objects.create(
        area=area, tipo="felicitacion", periodo=periodo, respaldo="Oficio 1"
    )
    AjusteConducta.objects.create(
        area=area, tipo="felicitacion", periodo=periodo, respaldo="Oficio 2"
    )
    AjusteConducta.objects.create(area=area, tipo="reclamo", periodo=periodo)
    resultado = ajuste_conductas(
        list(AjusteConducta.objects.filter(area=area, periodo=periodo)), periodo
    )
    # Solo cuenta 1 felicitación y 1 reclamo: 0,10 − 0,20 = −0,10.
    assert resultado == Decimal("-0.10")


def test_el_formulario_bloquea_reclamos_sobre_el_tope(crear_usuario):
    from apps.sgr.forms import AjusteConductaForm

    crear_usuario("del@test.cl", codigo="delegado")
    area = _area()
    hoy = timezone.localdate()
    periodo = Periodo.objects.create(
        nombre="Período de reclamos",
        inicio=hoy - timedelta(days=5),
        termino=hoy + timedelta(days=5),
        tope_reclamos=1,
    )
    AjusteConducta.objects.create(area=area, tipo="reclamo", periodo=periodo)
    formulario = AjusteConductaForm(
        data={"area": area.pk, "tipo": "reclamo", "fecha": hoy, "periodo": periodo.pk}
    )
    assert formulario.is_valid() is False
    assert "máximo" in str(formulario.errors)


def _periodo_basico(nombre):
    hoy = timezone.localdate()
    return Periodo.objects.create(
        nombre=nombre, inicio=hoy - timedelta(days=5), termino=hoy + timedelta(days=5)
    )


def test_la_ponderacion_no_supera_el_100():
    from apps.sgr.forms import MetaIndicadorForm

    periodo = _periodo_basico("Período ponderación")
    area = _area()
    uno = Indicador.objects.create(nombre="Indicador uno", grupo="gestor-social")
    dos = Indicador.objects.create(nombre="Indicador dos", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=uno,
        ponderador=Decimal("0.500"),
        meta=10,
    )
    formulario = MetaIndicadorForm(
        data={
            "periodo": periodo.pk,
            "area": area.pk,
            "indicador": dos.pk,
            "ponderador": "60",
            "meta": "10",
        }
    )
    assert formulario.is_valid() is False
    assert "ponderador" in formulario.errors


def test_no_cierra_un_periodo_con_ponderacion_incompleta():
    periodo = _periodo_basico("Período incompleto")
    area = _area()
    indicador = Indicador.objects.create(nombre="Indicador incompleto", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("0.500"),
        meta=10,
    )
    periodo.situacion = "cerrado"
    with pytest.raises(ValidationError):
        periodo.full_clean()


def test_cierra_un_periodo_con_ponderacion_completa():
    periodo = _periodo_basico("Período completo")
    area = _area()
    indicador = Indicador.objects.create(nombre="Indicador completo", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1.000"),
        meta=10,
    )
    periodo.situacion = "cerrado"
    periodo.full_clean()


def test_la_actividad_reciente_calcula_ultimo_ingreso_y_promedio(crear_usuario):
    usuario = crear_usuario("fun@test.cl", codigo="funcionario")
    periodo = _periodo_basico("Período actividad")
    area = Area.objects.create(nombre="Gestor actividad", grupo="gestor-social")
    indicador = Indicador.objects.create(nombre="Atención actividad", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1.000"),
        meta=10,
    )
    hoy = timezone.localdate()
    RegistroGestion.objects.create(
        area=area,
        indicador=indicador,
        funcionario=usuario,
        fecha=hoy,
        cantidad=2,
        contacto_nombre="Ana",
        contacto_telefono="912345678",
    )
    resumen = servicios.resumen_area(periodo, area)
    assert resumen["ingresos"] == 1
    assert resumen["ultimo_ingreso"] == hoy
    assert resumen["dias_sin_ingreso"] == 0
    assert resumen["promedio_diario"] > 0


def test_el_comentario_conserva_autor_fecha_y_registro(cliente, crear_usuario, centro):
    usuario = crear_usuario("coord@test.cl", codigo="coordinador", delegacion=centro)
    periodo = _periodo_basico("Período comentario")
    area = Area.objects.create(nombre="Área comentario", grupo="gestor-social", delegacion=centro)
    indicador = Indicador.objects.create(nombre="Atención comentario", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1.000"),
        meta=10,
    )
    registro = RegistroGestion.objects.create(
        area=area,
        indicador=indicador,
        funcionario=usuario,
        fecha=timezone.localdate(),
        cantidad=1,
        contacto_nombre="Ana",
        contacto_telefono="912345678",
    )
    cliente.force_login(usuario)
    respuesta = cliente.post(
        reverse("sgr:comentarios_nueva"),
        {"registro": registro.pk, "texto": "Consulta de coordinación"},
    )
    assert respuesta.status_code == 302
    comentario = Comentario.objects.get(registro=registro)
    assert comentario.autor == usuario
    assert comentario.texto == "Consulta de coordinación"
    assert comentario.fecha is not None


def test_el_tablero_responde_en_menos_de_cinco_segundos(cliente, crear_usuario):
    from time import perf_counter

    admin = crear_usuario("admin-rendimiento@test.cl", codigo="admin")
    periodo = _periodo_basico("Período rendimiento")
    area = Area.objects.create(nombre="Área rendimiento", grupo="gestor-social")
    indicador = Indicador.objects.create(nombre="Atención rendimiento", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1.000"),
        meta=10,
    )
    cliente.force_login(admin)
    inicio = perf_counter()
    respuesta = cliente.get(reverse("sgr:tablero"))
    transcurrido = perf_counter() - inicio
    assert respuesta.status_code == 200
    assert transcurrido < 5


def test_el_login_responde_en_menos_de_dos_segundos(cliente):
    from time import perf_counter

    inicio = perf_counter()
    respuesta = cliente.get(reverse("cuentas:login"))
    transcurrido = perf_counter() - inicio
    assert respuesta.status_code == 200
    assert transcurrido < 2


def test_la_evidencia_puede_adjuntarse_a_un_registro(cliente, crear_usuario, centro):
    admin = crear_usuario("admin-ev@test.cl", codigo="admin")
    periodo = _periodo_basico("Período evidencia")
    area = Area.objects.create(nombre="Área evidencia", grupo="gestor-social", delegacion=centro)
    indicador = Indicador.objects.create(nombre="Atención evidencia", grupo="gestor-social")
    MetaIndicador.objects.create(
        periodo=periodo,
        area=area,
        indicador=indicador,
        ponderador=Decimal("1.000"),
        meta=10,
    )
    registro = RegistroGestion.objects.create(
        area=area,
        indicador=indicador,
        funcionario=admin,
        fecha=timezone.localdate(),
        cantidad=1,
        contacto_nombre="Ana",
        contacto_telefono="912345678",
    )
    cliente.force_login(admin)
    respuesta = cliente.get(reverse("sgr:registros_consultar", args=[registro.pk]))
    assert respuesta.status_code == 200
    assert "Adjuntar evidencia" in respuesta.content.decode()

    respuesta = cliente.post(
        reverse("sgr:evidencias_nueva"),
        {
            "registro": registro.pk,
            "vinculo": "https://example.com/evidencia.pdf",
            "tipo": "informe",
        },
    )
    assert respuesta.status_code == 302
    evidencia = Evidencia.objects.get(registro=registro)
    assert evidencia.autor == admin
