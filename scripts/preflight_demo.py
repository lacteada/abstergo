#!/usr/bin/env python
"""Preflight binario de la demo.

Comprueba, sin navegador ni servidor, exactamente lo que el guion muestra:
los cinco usuarios, los datos y las pantallas de cada rol. No crea ni
modifica registros: solo lee la base y pide páginas.

Uso:
    make preflight

Sale con 1 si algo falta, para que la demo no se empiece a ciegas.
"""

# ruff: noqa: E402
import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings_test")

import django

django.setup()

from django.conf import settings
from django.test import Client
from django.urls import reverse

from apps.atenciones.models import Atencion
from apps.casos.models import CasoSocial
from apps.ciudadanos.models import Vecino
from apps.cuentas.models import Usuario
from apps.sgr.models import Evidencia, Periodo, RegistroGestion
from apps.tubo.models import TareaTubo

CLAVE = settings.USUARIOS_PASSWORD_INICIAL
FALLOS = []

USUARIOS = [
    "admin@demo.cl",
    "paula.munoz@demo.cl",
    "camila.rojas@demo.cl",
    "rodrigo.salinas@demo.cl",
    "ignacio.herrera@demo.cl",
]

# Pantallas que el guion abre, en el orden en que las abre.
PANTALLAS = {
    "admin@demo.cl": [
        "panel:inicio",
        "panel:delegacion",
        "panel:periodo",
        "panel:funcionario",
        "tubo:tablero",
        "tubo:por_verificar",
        "atenciones:listado",
        "atenciones:crear",
        "casos:casos",
        "sgr:tablero",
        "sgr:metas_por_cargo",
        "cuentas:usuarios",
    ],
    "paula.munoz@demo.cl": [
        "panel:inicio",
        "panel:delegacion",
        "tubo:tablero",
        "atenciones:listado",
        "ciudadanos:vecinos",
        "comunidad:organizaciones",
        "sgr:metas_por_cargo",
    ],
    "camila.rojas@demo.cl": [
        "panel:inicio",
        "panel:funcionario",
        "tubo:tablero",
        "atenciones:listado",
        "atenciones:crear",
        "sgr:metas_por_cargo",
        "ciudadanos:vecinos",
    ],
    "rodrigo.salinas@demo.cl": [
        "panel:inicio",
        "tubo:por_verificar",
        "sgr:registros",
        "sgr:evidencias",
    ],
    "ignacio.herrera@demo.cl": [
        "panel:inicio",
        "sgr:tablero",
        "comunidad:organizaciones",
    ],
}

# Lo que el guion afirma que cada perfil no puede ver.
CERRADAS = {
    "paula.munoz@demo.cl": [
        "cuentas:usuarios",
        "cuentas:roles",
        "organizacion:delegaciones",
    ],
    "camila.rojas@demo.cl": [
        "cuentas:usuarios",
        "organizacion:delegaciones",
    ],
    "ignacio.herrera@demo.cl": [
        "ciudadanos:vecinos",
        "cuentas:usuarios",
    ],
}


def revisar(descripcion, ok, detalle=""):
    if ok:
        print(f"  ✓ {descripcion}")
    else:
        print(f"  ✗ {descripcion}" + (f" — {detalle}" if detalle else ""))
        FALLOS.append(descripcion)


def seccion(titulo):
    print(f"\n{titulo}")


def entrar(email):
    """Devuelve el cliente con sesión iniciada, o None si el login falla."""
    cliente = Client()
    respuesta = cliente.post(
        reverse("cuentas:login"),
        {"username": email, "password": CLAVE},
        follow=True,
    )
    if respuesta.status_code != 200 or not cliente.session.get("_auth_user_id"):
        return None
    return cliente


def main():
    if not CLAVE:
        print("✗ USUARIOS_PASSWORD_INICIAL no está definida en el entorno.")
        print("  Exporta la misma clave con la que corriste `make seed`.")
        return 1

    seccion("Usuarios del guion")
    for email in USUARIOS:
        usuario = Usuario.objects.filter(email=email, is_active=True).first()
        revisar(
            f"{email} existe y está activo",
            usuario is not None,
            "corre `make seed`",
        )
        if usuario:
            revisar(
                f"{email} autentica con la clave inicial",
                usuario.check_password(CLAVE),
                "la semilla se cargó con otra clave",
            )

    seccion("Datos que muestra la demo")
    abierto = Periodo.objects.filter(situacion="abierto").first()
    revisar("hay un período abierto", abierto is not None)
    revisar("hay vecinos", Vecino.objects.exists())
    revisar("hay atenciones", Atencion.objects.exists())
    revisar("hay casos sociales", CasoSocial.objects.exists())
    revisar("hay actividades SGR", RegistroGestion.objects.exists())
    revisar("hay evidencias", Evidencia.objects.exists())
    cola = TareaTubo.objects.filter(estado="por_verificar", evidencias__isnull=False)
    revisar(
        "la cola «Por verificar» tiene evidencia que abrir",
        cola.distinct().exists(),
    )
    revisar(
        "Camila tiene compromisos asignados",
        TareaTubo.objects.filter(
            responsable__email="camila.rojas@demo.cl"
        ).exists(),
    )

    seccion("Pantallas por rol")
    for email, rutas in PANTALLAS.items():
        cliente = entrar(email)
        revisar(f"{email} inicia sesión", cliente is not None)
        if cliente is None:
            continue
        for nombre in rutas:
            url = reverse(nombre)
            estado = cliente.get(url).status_code
            revisar(f"{email} · {url}", estado == 200, f"respondió {estado}")

    seccion("Pantallas que deben quedar cerradas")
    for email, rutas in CERRADAS.items():
        cliente = entrar(email)
        if cliente is None:
            continue
        for nombre in rutas:
            url = reverse(nombre)
            estado = cliente.get(url).status_code
            revisar(
                f"{email} · {url} cerrada",
                estado in (403, 404),
                f"respondió {estado}",
            )

    seccion("Recursos de la demo")
    logo = os.path.join(settings.BASE_DIR, "static", "img", "logolaserena.png")
    revisar("el logo de la cabecera existe", os.path.exists(logo))

    print()
    if FALLOS:
        print(f"PREFLIGHT FALLÓ · {len(FALLOS)} problema(s)")
        return 1
    print("PREFLIGHT OK · la demo tiene usuarios, datos y pantallas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
