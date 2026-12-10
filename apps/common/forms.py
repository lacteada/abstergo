"""Base de los formularios del mantenedor.

Todos reciben la petición para acotar los desplegables de delegación a lo que
el perfil tiene autorizado y para precargar la delegación activa al crear. La
restricción se hace sobre el `queryset` del campo, así el servidor rechaza una
delegación no autorizada aunque la petición la altere.
"""

from django import forms
from django.core.exceptions import ValidationError
from django.urls import reverse

from apps.common import autocomplete
from apps.common.delegaciones import activa, autorizadas
from apps.common.widgets import (
    CampoFecha,
    CampoFechaHora,
    SelectBuscable,
    SelectMultipleBuscable,
    SelectorPersona,
)


def _iso_primero(actuales, iso):
    """Pone los formatos ISO al principio, sin repetir los que ya estaban."""
    return list(iso) + [f for f in actuales if f not in iso]


def describir_campos(formulario):
    """Asocia la ayuda de cada campo con su control (aria-describedby).

    El id lo fija `templates/componentes/campo.html`; aquí solo se declara la
    relación para que el lector de pantalla anuncie el porqué del campo.
    """
    for nombre, campo in formulario.fields.items():
        if campo.help_text:
            campo.widget.attrs["aria-describedby"] = f"ayuda_{nombre}"


def marcar_error(formulario, campo):
    """Marca un campo con error y lo asocia a su mensaje (RNF-010)."""
    if not campo or campo not in formulario.fields:
        return
    widget = formulario.fields[campo].widget
    widget.attrs["aria-invalid"] = "true"
    descritos = widget.attrs.get("aria-describedby", "").split()
    if f"error_{campo}" not in descritos:
        descritos.append(f"error_{campo}")
    widget.attrs["aria-describedby"] = " ".join(descritos)


def marcar_errores(formulario, campo, error):
    """Marca todos los campos que quedaron con error.

    `clean()` puede lanzar un dict de errores; Django los reparte dentro de la
    misma llamada a `add_error(None, ...)` sin volver a entrar por campo, así
    que hay que recorrerlos acá.
    """
    if campo is None and isinstance(error, ValidationError) and hasattr(error, "error_dict"):
        for nombre in error.error_dict:
            marcar_error(formulario, nombre)
    else:
        marcar_error(formulario, campo)


class FormularioCRUD(forms.ModelForm):
    # Ruta del campo de delegación a acotar ("delegacion" o "territorio").
    campo_delegacion = None
    # Grupos de campos que se dibujan en una misma fila. Cada grupo es una tupla
    # de nombres; el grupo aparece en la posición de su primer campo. Vacío =
    # un campo por fila.
    filas = ()

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self._acotar_delegacion()
        self._fechas()
        self._buscables()
        self._etiquetas_vacias()
        describir_campos(self)

    def _etiquetas_vacias(self):
        """Opción en blanco en español, no el "- Select an option -" de Django.

        En los campos con buscador la opción vacía es irrelevante (el buscador
        ofrece "ninguno"), así que se deja neutra; en el resto se escribe la
        indicación en español.
        """
        for campo in self.fields.values():
            if isinstance(campo, forms.ModelChoiceField):
                buscable = isinstance(campo.widget, (SelectBuscable, SelectorPersona))
                if hasattr(campo, "empty_label"):
                    campo.empty_label = "—" if buscable else "— Selecciona —"
                continue
            if isinstance(campo, forms.ChoiceField):
                opciones = list(campo.choices)
                if opciones and opciones[0][0] in ("", None):
                    opciones[0] = ("", "— Selecciona —")
                    campo.choices = opciones

    def add_error(self, field, error):
        """Marca los campos con error para lectores de pantalla (RNF-010)."""
        super().add_error(field, error)
        marcar_errores(self, field, error)

    def _fechas(self):
        """Fecha y hora nativas: el navegador ofrece el calendario (RNF-010).

        Solo se tocan los widgets por omisión; un campo con widget propio queda
        como está. El valor va en ISO, que es lo que el navegador espera.
        """
        for campo in self.fields.values():
            if isinstance(campo, forms.DateTimeField) and type(
                campo.widget
            ) is forms.DateTimeInput:
                campo.widget = CampoFechaHora()
                campo.input_formats = _iso_primero(
                    campo.input_formats, ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S")
                )
            elif isinstance(campo, forms.DateField) and type(
                campo.widget
            ) is forms.DateInput:
                campo.widget = CampoFecha()
                campo.input_formats = _iso_primero(campo.input_formats, ("%Y-%m-%d",))

    @property
    def distribucion(self):
        """Las filas del formulario, como listas de campos, para la plantilla.

        Un grupo se dibuja en la posición de su primer campo presente; los
        campos que la vista quitó (p. ej. `is_active` al crear un usuario) se
        ignoran sin romper la fila.
        """
        nombres = list(self.fields)
        if not self.filas:
            return [[self[nombre]] for nombre in nombres]
        grupos = {}
        for fila in self.filas:
            presentes = [n for n in fila if n in self.fields]
            if presentes:
                grupos[presentes[0]] = presentes
        incluidos = {nombre for grupo in grupos.values() for nombre in grupo}
        filas = []
        for nombre in nombres:
            if nombre in grupos:
                filas.append([self[n] for n in grupos[nombre]])
            elif nombre not in incluidos:
                filas.append([self[nombre]])
        return filas

    def _buscables(self):
        """Pone el buscador en los selects de llave foránea registrados.

        Se aplica una sola vez, acá, así todos los formularios del CRUD lo
        heredan sin declararlo campo por campo. Los widgets propios (p. ej. el
        de Sub Atención) quedan intactos.
        """
        for campo in self.fields.values():
            if isinstance(campo, forms.ModelMultipleChoiceField):
                # M2M: select múltiple con buscador (etiquetas).
                if type(campo.widget) is not forms.SelectMultiple:
                    continue
                slug = autocomplete.slug_de(campo.queryset.model)
                if slug:
                    widget = SelectMultipleBuscable(
                        url=reverse("autocompletar", args=[slug])
                    )
                    widget.choices = campo.choices
                    campo.widget = widget
                continue
            if not isinstance(campo, forms.ModelChoiceField):
                continue
            if type(campo.widget) is not forms.Select:
                continue
            slug = autocomplete.slug_de(campo.queryset.model)
            if slug:
                widget = SelectBuscable(url=reverse("autocompletar", args=[slug]))
                # El widget nuevo hereda las opciones del select que reemplaza.
                widget.choices = campo.choices
                campo.widget = widget

    def _acotar_delegacion(self):
        if not self.campo_delegacion or not self.request:
            return
        campo = self.fields.get(self.campo_delegacion)
        if campo is None:
            return
        campo.queryset = autorizadas(self.request.user)
        if not self.instance.pk:
            actual = activa(self.request)
            if actual is not None and campo.queryset.filter(pk=actual.pk).exists():
                campo.initial = actual.pk
