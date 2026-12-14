#!/usr/bin/env python
"""Foto del menú por rol, antes y después de un cambio de interfaz.

No usa base de datos: arma usuarios mínimos, igual que `apps/common/tests.py`.
La comparación es por (url, sección); los títulos se informan aparte porque la
caja puede cambiar sin perder destinos.

Uso:
    python scripts/snapshot_menu.py --guardar var/snapshot-menu-antes.json
    python scripts/snapshot_menu.py --comparar var/snapshot-menu-antes.json

Sale con 1 si algún perfil pierde o gana un destino.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings_test")

import django  # noqa: E402

django.setup()

from apps.common.lenguaje import HOJAS_POR_CARGO  # noqa: E402
from apps.common.menu import menu_de  # noqa: E402
from apps.common.permisos import CARGOS, ROLES  # noqa: E402


class UsuarioFalso:
    """Lo mínimo que la matriz y el menú necesitan de un usuario."""

    def __init__(self, codigo=None, cargo=None):
        self.is_authenticated = True
        self.is_superuser = False
        self.rol_id = 1 if codigo else None
        self.rol = type("Rol", (), {"codigo": codigo})()
        self.cargo_id = 1 if cargo else None
        self.cargo = type("Cargo", (), {"codigo": cargo})()


def perfiles():
    """Un perfil por rol y uno por cargo dentro de funcionario."""
    for codigo in ROLES:
        yield codigo, UsuarioFalso(codigo)
    for cargo in dict.fromkeys([*CARGOS, *HOJAS_POR_CARGO]):
        yield f"funcionario:{cargo}", UsuarioFalso("funcionario", cargo=cargo)


def foto():
    """El menú resuelto de cada perfil, listo para guardar."""
    datos = {}
    for clave, usuario in perfiles():
        filas = []
        for grupo in menu_de(usuario):
            for item in grupo["items"]:
                filas.append(
                    {
                        "grupo": grupo["clave"],
                        "grupo_titulo": grupo["titulo"],
                        "titulo": item["titulo"],
                        "url": item["url"],
                        "seccion": item["seccion"],
                    }
                )
        datos[clave] = filas
    return {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "perfiles": datos,
    }


def destinos(filas):
    return {(fila["url"], fila["seccion"]) for fila in filas}


def titulos(filas):
    return {(fila["url"], fila["seccion"]): fila["titulo"] for fila in filas}


def comparar(antes, ahora):
    """Diferencia por perfil: destinos perdidos, ganados y títulos cambiados."""
    fallos = 0
    cambiados = 0
    perfiles = sorted(set(antes["perfiles"]) | set(ahora["perfiles"]))
    for clave in perfiles:
        previas = antes["perfiles"].get(clave, [])
        actuales = ahora["perfiles"].get(clave, [])
        perdidas = sorted(destinos(previas) - destinos(actuales))
        nuevas = sorted(destinos(actuales) - destinos(previas))
        titulos_antes = titulos(previas)
        titulos_ahora = titulos(actuales)
        cambiados += sum(
            1
            for destino, titulo in titulos_ahora.items()
            if destino in titulos_antes and titulos_antes[destino] != titulo
        )
        if not perdidas and not nuevas:
            print(f"OK  {clave:44} {len(destinos(actuales))} destinos")
            continue
        fallos += 1
        print(f"FALLA  {clave}")
        for url, seccion in perdidas:
            print(f"        perdió  {seccion:28} {url}")
        for url, seccion in nuevas:
            print(f"        agregó  {seccion:28} {url}")

    print()
    print(f"títulos cambiados: {cambiados} (esperado si se ajustó la caja)")
    if fallos:
        print(f"SNAPSHOT FALLÓ · {fallos} perfil(es) con destinos distintos")
        return 1
    print(f"SNAPSHOT OK · {len(perfiles)} perfiles sin destinos perdidos")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--guardar", type=Path, help="ruta del JSON a escribir")
    grupo.add_argument("--comparar", type=Path, help="JSON previo con el que comparar")
    args = parser.parse_args()

    ahora = foto()
    if args.guardar:
        args.guardar.parent.mkdir(parents=True, exist_ok=True)
        args.guardar.write_text(
            json.dumps(ahora, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        total = sum(len(filas) for filas in ahora["perfiles"].values())
        print(
            f"SNAPSHOT GUARDADO · {len(ahora['perfiles'])} perfiles · "
            f"{total} ítems · {args.guardar}"
        )
        return 0

    antes = json.loads(args.comparar.read_text(encoding="utf-8"))
    return comparar(antes, ahora)


if __name__ == "__main__":
    sys.exit(main())
