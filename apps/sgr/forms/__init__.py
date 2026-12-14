"""API pública de formularios SGR; conserva los imports históricos."""

from .configuracion import AreaForm, IndicadorForm, MetaIndicadorForm, PeriodoForm
from .operacion import (
    AjusteConductaForm,
    AusenciaForm,
    EvidenciaCierreForm,
    EvidenciaForm,
    RegistroGestionForm,
    ValidacionForm,
)
from .social import AlertaForm, ComentarioForm

__all__ = [
    "AjusteConductaForm",
    "AlertaForm",
    "AreaForm",
    "AusenciaForm",
    "ComentarioForm",
    "EvidenciaCierreForm",
    "EvidenciaForm",
    "IndicadorForm",
    "MetaIndicadorForm",
    "PeriodoForm",
    "RegistroGestionForm",
    "ValidacionForm",
]
