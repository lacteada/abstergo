"""Deja la petición en curso disponible para la auditoría central."""

from apps.common import actual


class PeticionActual:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        actual.fijar(request)
        try:
            return self.get_response(request)
        finally:
            actual.limpiar()
