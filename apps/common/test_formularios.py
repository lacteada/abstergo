"""Accesibilidad de los formularios: ayuda, error y marca de obligatorio.

No necesitan base de datos: son reglas del formulario y de la plantilla.
"""

from django.template.loader import render_to_string

from apps.tubo.forms import CierreForm


def test_la_ayuda_queda_asociada_al_campo():
    formulario = CierreForm()

    assert formulario.fields["archivo"].widget.attrs["aria-describedby"] == "ayuda_archivo"
    assert formulario.fields["tipo"].widget.attrs.get("aria-describedby") is None


def test_un_error_de_clean_marca_el_campo():
    """El dict que lanza clean() también deja el campo marcado (RNF-010)."""
    formulario = CierreForm(data={})
    assert not formulario.is_valid()

    attrs = formulario.fields["archivo"].widget.attrs
    assert attrs["aria-invalid"] == "true"
    assert "error_archivo" in attrs["aria-describedby"].split()
    assert "ayuda_archivo" in attrs["aria-describedby"].split()


def test_el_campo_renderiza_etiqueta_ayuda_y_error():
    formulario = CierreForm(data={})
    assert not formulario.is_valid()

    html = render_to_string("componentes/campo.html", {"campo": formulario["archivo"]})

    assert 'for="id_archivo"' in html
    assert 'id="ayuda_archivo"' in html
    assert 'id="error_archivo"' in html
