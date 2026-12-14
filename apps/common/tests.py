"""Pruebas de la matriz de permisos."""

import pytest

from apps.common.menu import menu_de
from apps.common.permisos import CARGOS, MATRIZ, modulos_de, puede
from apps.common.shells import shell_de


class UsuarioFalso:
    """Lo mínimo que la matriz necesita de un usuario."""

    def __init__(self, codigo=None, superuser=False, cargo=None):
        self.is_authenticated = True
        self.is_superuser = superuser
        self.rol_id = 1 if codigo else None
        self.rol = type("Rol", (), {"codigo": codigo})()
        self.cargo_id = 1 if cargo else None
        self.cargo = type("Cargo", (), {"codigo": cargo})()


@pytest.mark.parametrize(
    "codigo, esperado",
    [
        ("admin", True),
        ("coordinador", False),
        ("funcionario", False),
        ("consulta", False),
    ],
)
def test_escritura_de_vecinos_segun_rol(codigo, esperado):
    assert puede(UsuarioFalso(codigo), "neighbors", escritura=True) is esperado


def test_los_cargos_de_atencion_escriben_vecinos():
    for cargo in (
        "gestor-social",
        "apoyo-administrativo",
        "coordinador-de-servicios-comunitarios",
    ):
        assert puede(UsuarioFalso("funcionario", cargo=cargo), "neighbors", escritura=True) is True


def test_el_funcionario_raso_no_crea_atenciones_ni_casos():
    usuario = UsuarioFalso("funcionario")
    assert puede(usuario, "cases", escritura=True) is False
    assert puede(usuario, "social_cases", escritura=True) is False


def test_el_coordinador_lee_la_cola_pero_no_verifica():
    usuario = UsuarioFalso("coordinador")
    assert puede(usuario, "validation") is True
    assert puede(usuario, "validation", escritura=True) is False


def test_el_verificador_lee_el_contexto_de_la_actividad():
    usuario = UsuarioFalso("verificador")
    assert puede(usuario, "sgr_records") is True
    assert puede(usuario, "validation", escritura=True) is True
    assert puede(usuario, "tasks", escritura=True) is False


def test_la_shell_del_funcionario_cambia_con_el_cargo():
    social = UsuarioFalso("funcionario", cargo="gestor-social")
    apoyo = UsuarioFalso("funcionario", cargo="apoyo-administrativo")
    assert shell_de(social).hoja == "G. SOCIAL"
    assert shell_de(apoyo).hoja == "AP ADM."
    assert shell_de(UsuarioFalso("delegado")).hoja == "RESUMEN"
    assert shell_de(UsuarioFalso("verificador")).hoja == "TUBO DE TRABAJO"


def test_el_menu_del_funcionario_usa_la_hoja_del_cargo():
    usuario = UsuarioFalso("funcionario", cargo="gestor-social")
    grupos = menu_de(usuario)
    trabajo = next(grupo for grupo in grupos if grupo["clave"] == "trabajo")
    metas = next(item for item in trabajo["items"] if item["seccion"] == "sgr_metas_cargo")
    assert trabajo["titulo"] == "G. SOCIAL"
    assert metas["titulo"] == "G. SOCIAL"


def test_anonimo_no_puede_nada():
    assert not puede(None, "neighbors")


def test_el_superusuario_cuenta_como_admin():
    usuario = UsuarioFalso(superuser=True)
    assert modulos_de(usuario) == set(MATRIZ)
    assert modulos_de(usuario, escritura=True) == set(MATRIZ)


def test_consulta_solo_lee_tableros_e_informes():
    assert modulos_de(UsuarioFalso("consulta")) == {
        "alerts",
        "community",
        "sgr",
        "sgr_records",
    }
    assert modulos_de(UsuarioFalso("consulta"), escritura=True) == set()


# --------------------------------------------------------------------- Cargo
def test_el_cargo_suma_permisos_al_rol():
    # Un rol sin permisos operativos (consulta) más un cargo de delegación.
    usuario = UsuarioFalso("consulta", cargo="gestor-social")
    assert puede(usuario, "cases", escritura=True) is True
    assert puede(usuario, "neighbors", escritura=True) is True
    assert puede(usuario, "goals", escritura=True) is False


def test_el_cargo_no_abre_modulos_de_administracion():
    usuario = UsuarioFalso("consulta", cargo="gestor-social")
    assert puede(usuario, "positions") is False
    assert puede(usuario, "roles") is False


def test_los_modulos_unen_rol_y_cargo():
    usuario = UsuarioFalso("funcionario", cargo="gestor-social")
    modulos = modulos_de(usuario, escritura=True)
    assert "cases" in modulos  # por el cargo (gestor social)
    assert "neighbors" in modulos  # por el cargo (gestor social)
    assert "goals" not in modulos


def test_sin_cargo_no_cambia_nada():
    assert modulos_de(UsuarioFalso("funcionario")) == modulos_de(
        UsuarioFalso("funcionario", cargo=None)
    )


def test_el_supervisor_lee_todo_y_escribe_metas_y_sgr():
    usuario = UsuarioFalso("coordinador")
    assert modulos_de(usuario) == set(MATRIZ)
    assert modulos_de(usuario, escritura=True) == {"alerts", "comments", "goals", "sgr"}
    assert puede(usuario, "users") is True
    assert puede(usuario, "goals", escritura=True) is True
    assert puede(usuario, "cases", escritura=True) is False
    assert puede(usuario, "roles", escritura=True) is False


def test_el_delegado_gestiona_atenciones_y_vecinos():
    usuario = UsuarioFalso("delegado")
    assert puede(usuario, "cases", escritura=True) is True
    assert puede(usuario, "neighbors", escritura=True) is True
    assert puede(usuario, "users") is False
    assert puede(usuario, "roles") is False


def test_el_cargo_delegado_ya_no_existe():
    assert "delegado" not in CARGOS


def test_el_rol_delegado_conserva_las_escrituras_del_cargo_eliminado():
    usuario = UsuarioFalso("delegado")
    for modulo in ("cases", "neighbors", "social_cases", "tasks"):
        assert puede(usuario, modulo, escritura=True) is True


def test_un_funcionario_con_cargo_delegado_no_recibe_sus_permisos():
    usuario = UsuarioFalso("funcionario", cargo="delegado")
    assert puede(usuario, "cases", escritura=True) is False
    assert puede(usuario, "social_cases", escritura=True) is False
