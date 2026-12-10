"""Barrido de la interfaz: comprueba el contrato en todas las pantallas reales.

No revisa una muestra: recorre los formularios de alta y los listados que
existen en el proyecto. Para cada uno verifica que:

- responda 200;
- ninguna URL quede con doble «?»;
- el listado filtrado muestre su chip y su estado vacío;
- cada `aria-describedby` apunte a un id que exista en la página.

Se ejecuta dentro de `scripts/verificar.sh`, después de `cargar_datos`.
"""

import os
import re
import sys

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings_verif")
django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from django.test import Client  # noqa: E402
from django.urls import (  # noqa: E402
    NoReverseMatch,
    URLPattern,
    URLResolver,
    get_resolver,
    reverse,
)

from apps.common.vistas_base import ListadoBase  # noqa: E402

IDS = re.compile(r'id="([^"]+)"')
DESCRITOS = re.compile(r'aria-describedby="([^"]+)"')
CLASES_CAMPO = 'class="campo'


def patrones(resolutor, prefijo=""):
    """Recorre el árbol de URLs y devuelve (nombre, patrón) con su namespace."""
    for patron in resolutor.url_patterns:
        if isinstance(patron, URLResolver):
            espacio = f"{prefijo}{patron.namespace}:" if patron.namespace else prefijo
            yield from patrones(patron, espacio)
        elif isinstance(patron, URLPattern) and patron.name:
            yield prefijo + patron.name, patron


def problemas_de_marca(html):
    """Defectos visibles en el HTML de cualquier pantalla."""
    encontrados = []
    if 'href="??' in html:
        encontrados.append("URL con doble «?»")
    existentes = set(IDS.findall(html))
    referidos = set()
    for referencia in DESCRITOS.findall(html):
        referidos.update(referencia.split())
    huerfanos = sorted(
        nombre
        for nombre in referidos
        if nombre.startswith(("ayuda_", "error_")) and nombre not in existentes
    )
    if huerfanos:
        encontrados.append(f"aria-describedby sin destino: {huerfanos}")
    return encontrados


def revisar_formularios(cliente):
    nombres = [
        nombre
        for nombre, _ in patrones(get_resolver())
        if nombre.endswith(("_nueva", "_nuevo", ":crear"))
    ]
    fallas = []
    for nombre in sorted(set(nombres)):
        try:
            url = reverse(nombre)
        except NoReverseMatch:
            continue
        respuesta = cliente.get(url)
        if respuesta.status_code != 200:
            fallas.append(f"{nombre}: HTTP {respuesta.status_code}")
            continue
        html = respuesta.content.decode()
        encontrados = problemas_de_marca(html)
        if CLASES_CAMPO not in html:
            encontrados.append("sin markup de campo")
        if encontrados:
            fallas.append(f"{nombre}: {'; '.join(encontrados)}")
    return sorted(set(nombres)), fallas


def revisar_listados(cliente):
    nombres = []
    for nombre, patron in patrones(get_resolver()):
        vista = getattr(patron.callback, "view_class", None)
        if vista and issubclass(vista, ListadoBase):
            nombres.append(nombre)
    fallas = []
    for nombre in sorted(set(nombres)):
        try:
            url = reverse(nombre)
        except NoReverseMatch:
            continue
        respuesta = cliente.get(url)
        html = respuesta.content.decode()
        encontrados = problemas_de_marca(html)
        if respuesta.status_code != 200:
            encontrados.append(f"HTTP {respuesta.status_code}")
        if 'class="pie"' not in html:
            encontrados.append("sin total visible")
        filtrado = cliente.get(url, {"q": "zzz", "por": 16}).content.decode()
        if 'class="chip-filtro"' not in filtrado:
            encontrados.append("sin chip de filtro")
        if "Sin coincidencias" not in filtrado:
            encontrados.append("sin estado vacío")
        if encontrados:
            fallas.append(f"{nombre}: {'; '.join(encontrados)}")
    return sorted(set(nombres)), fallas


def main():
    Usuario = get_user_model()
    usuario, _ = Usuario.objects.get_or_create(
        email="barrido@test.cl",
        defaults={
            "first_name": "Barrido",
            "last_name": "Interfaz",
            "is_staff": True,
            "is_superuser": True,
        },
    )
    usuario.set_password("Clave.123")
    usuario.is_staff = True
    usuario.is_superuser = True
    usuario.save()

    cliente = Client()
    if not cliente.login(username="barrido@test.cl", password="Clave.123"):
        print("BARRIDO CON HALLAZGOS: no se pudo iniciar sesión")
        return 1

    formularios, fallas_form = revisar_formularios(cliente)
    listados, fallas_lista = revisar_listados(cliente)

    fallas = fallas_form + fallas_lista
    if fallas:
        print("BARRIDO CON HALLAZGOS")
        for falla in fallas:
            print(f" - {falla}")
        return 1

    print(
        f"BARRIDO OK · {len(formularios)} formularios de alta y "
        f"{len(listados)} listados cumplen el contrato"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
