"""La petición en curso, disponible para las señales de auditoría.

Las señales de Django no reciben el `request`, pero sí lo necesitan para saber
quién hizo el cambio y desde qué IP. Se guarda en un `ContextVar`: cada
petición tiene el suyo y no se mezcla entre hilos.
"""

from contextvars import ContextVar

_peticion = ContextVar("peticion_actual", default=None)


def fijar(peticion):
    _peticion.set(peticion)


def limpiar():
    _peticion.set(None)


def peticion():
    return _peticion.get()
