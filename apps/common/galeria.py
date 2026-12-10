"""Galería de interfaz: el contrato visual del sistema.

Renderiza cada componente en todos sus estados. Es la referencia que se mira
antes de crear una pantalla nueva y el objetivo de la revisión visual: si un
componente no está acá, no existe.
"""

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView


class Galeria(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """Solo perfiles internos: es documentación de diseño, no una pantalla de uso."""

    template_name = "ui/galeria.html"

    def test_func(self):
        usuario = self.request.user
        return usuario.is_authenticated and (usuario.is_staff or usuario.is_superuser)

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["seccion"] = "ui"
        return contexto
