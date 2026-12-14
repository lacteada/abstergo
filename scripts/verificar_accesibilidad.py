#!/usr/bin/env python3
"""Auditoría automática de accesibilidad de las plantillas (RNF-012).

Reglas binarias, sin navegador:

- El documento declara `lang`.
- Toda imagen tiene `alt`.
- Todo enlace que solo lleva un icono declara `aria-label` o `title`.
- Todo botón que abre un modal declara `aria-label` o `title`.
- Ningún `outline: none` queda sin un `:focus-visible` en la misma hoja.

Uso: `python scripts/verificar_accesibilidad.py`
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / "templates"
CSS = RAIZ / "static" / "css"

fallos = []


def linea_de(texto, posicion):
    return texto.count("\n", 0, posicion) + 1


def solo_icono(contenido):
    """¿El contenido es únicamente un icono, sin texto visible?"""
    sin_iconos = re.sub(r"{%\s*include\s+'iconos/[^']+'\s*%}", "", contenido)
    sin_etiquetas = re.sub(r"<[^>]+>", "", sin_iconos)
    return not sin_etiquetas.strip()


def revisar_plantillas():
    for ruta in sorted(PLANTILLAS.rglob("*.html")):
        texto = ruta.read_text(encoding="utf-8")
        relativa = ruta.relative_to(RAIZ)
        if "<html" in texto and not re.search(r"<html[^>]*\blang=", texto):
            fallos.append(f"{relativa}: <html> sin lang")
        for hallazgo in re.finditer(r"<img\b[^>]*>", texto, flags=re.S):
            if "alt=" not in hallazgo.group(0):
                fallos.append(
                    f"{relativa}:{linea_de(texto, hallazgo.start())}: <img> sin alt"
                )
        for hallazgo in re.finditer(
            r"<a\b[^>]*>(.*?)</a>", texto, flags=re.S
        ):
            etiqueta = re.match(r"<a\b[^>]*>", hallazgo.group(0), flags=re.S).group(0)
            if "include 'iconos/" not in hallazgo.group(1):
                continue
            sin_etiqueta = "aria-label" not in etiqueta and "title=" not in etiqueta
            if solo_icono(hallazgo.group(1)) and sin_etiqueta:
                fallos.append(
                    f"{relativa}:{linea_de(texto, hallazgo.start())}: "
                    "enlace de icono sin aria-label"
                )
        for hallazgo in re.finditer(
            r"<button\b[^>]*data-modal[^>]*>(.*?)</button>", texto, flags=re.S
        ):
            etiqueta = re.match(r"<button\b[^>]*>", hallazgo.group(0), flags=re.S).group(0)
            sin_etiqueta = "aria-label" not in etiqueta and "title=" not in etiqueta
            if solo_icono(hallazgo.group(1)) and sin_etiqueta:
                fallos.append(
                    f"{relativa}:{linea_de(texto, hallazgo.start())}: "
                    "botón modal sin aria-label"
                )


def revisar_css():
    for ruta in sorted(CSS.rglob("*.css")):
        texto = ruta.read_text(encoding="utf-8")
        relativa = ruta.relative_to(RAIZ)
        sin_foco = re.findall(r"outline\s*:\s*(?:none|0)", texto, flags=re.IGNORECASE)
        if sin_foco and ":focus-visible" not in texto:
            fallos.append(f"{relativa}: outline anulado sin :focus-visible")


def main():
    revisar_plantillas()
    revisar_css()
    if fallos:
        print("ACCESIBILIDAD: hallazgos")
        for fallo in fallos:
            print(f"- {fallo}")
        return 1
    print("ACCESIBILIDAD OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
