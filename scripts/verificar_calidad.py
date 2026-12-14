"""Puerta de calidad portable: pruebas reales, salida JSON firmada y log por comprobación.

No ejecuta comandos desde la web. Requiere SECRET_KEY del entorno que mostrará
el reporte. --motor sqlite usa una base temporal; --motor mariadb usa una base
de verificación dedicada (`<DB_NAME>_verificacion`) que debe existir antes y que
crea el administrador. En ningún caso escribe en la base de producción.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]

MOTORES = {
    "sqlite": "SQLite temporal de verificación",
    "mariadb": "MariaDB",
}

SUFIJO_VERIFICACION = "_verificacion"


def nombre_verificacion(nombre_produccion):
    nombre = f"{nombre_produccion}{SUFIJO_VERIFICACION}"
    if nombre == nombre_produccion:
        raise SystemExit("La base de verificación no puede ser la de producción.")
    return nombre


def comprobar_base_verificacion(nombre):
    """Exige que la base exista y nunca sea la de producción."""
    import MySQLdb

    conexion = MySQLdb.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        passwd=os.environ["DB_PASSWORD"],
        charset="utf8mb4",
    )
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SHOW DATABASES LIKE %s", (nombre,))
            if not cursor.fetchone():
                raise SystemExit(
                    f"Falta la base {nombre}. Créala como administrador antes de "
                    "verificar:\n"
                    f"  CREATE DATABASE `{nombre}` CHARACTER SET utf8mb4 "
                    "COLLATE utf8mb4_unicode_ci;\n"
                    f"  GRANT ALL PRIVILEGES ON `{nombre}`.* TO '<usuario>'@'localhost';\n"
                    f"  GRANT ALL PRIVILEGES ON `test_{nombre}`.* TO '<usuario>'@'localhost';"
                )
    finally:
        conexion.close()


def settings_sqlite(destino):
    return (
        "from config.settings import *\n"
        "from pathlib import Path\n"
        "ALLOWED_HOSTS=['testserver','localhost','127.0.0.1']\n"
        "DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3',"
        f"'NAME':{str(Path(destino) / 'verif.sqlite3')!r}}}}}\n"
        f"MEDIA_ROOT={str(Path(destino) / 'media')!r}\n"
    )


def settings_mariadb(nombre_base):
    # migrate y cargar_datos escriben en NAME: apuntarlo a producción la contamina.
    return (
        "from config.settings import *\n"
        "ALLOWED_HOSTS=['testserver','localhost','127.0.0.1']\n"
        f"DATABASES['default']['NAME'] = {nombre_base!r}\n"
        f"DATABASES['default'].setdefault('TEST', {{}})['NAME'] = 'test_{nombre_base}'\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=RAIZ / "var/calidad.json")
    parser.add_argument(
        "--motor",
        choices=sorted(MOTORES),
        default="sqlite",
        help="Base donde corren las pruebas. Por defecto sqlite (temporal).",
    )
    args = parser.parse_args()
    load_dotenv(RAIZ / ".env")
    if not os.environ.get("SECRET_KEY"):
        parser.error("Configura SECRET_KEY para firmar el reporte del entorno.")
    if args.motor == "mariadb" and not os.environ.get("DB_NAME"):
        parser.error("Configura DB_NAME (y credenciales) para usar --motor mariadb.")
    base_verificacion = (
        nombre_verificacion(os.environ["DB_NAME"]) if args.motor == "mariadb" else None
    )
    destino = args.salida.resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)
    logs = destino.parent / "comprobaciones"
    logs.mkdir(exist_ok=True)
    (logs / "pytest.xml").unlink(missing_ok=True)
    resultados = []
    if base_verificacion:
        comprobar_base_verificacion(base_verificacion)
    temporal = tempfile.TemporaryDirectory(prefix="abstergo-calidad-")
    try:
        carpeta = Path(temporal.name)
        fuente_settings = (
            settings_mariadb(base_verificacion)
            if args.motor == "mariadb"
            else settings_sqlite(carpeta)
        )
        (carpeta / "settings_verif.py").write_text(fuente_settings, encoding="utf-8")
        entorno = dict(os.environ)
        entorno.update(
            DJANGO_SETTINGS_MODULE="settings_verif",
            PYTHONUTF8="1",
            PYTHONPATH=os.pathsep.join([temporal.name, str(RAIZ)]),
            MAILER_BACKEND="django.core.mail.backends.console.EmailBackend",
            USUARIOS_PASSWORD_INICIAL="Clave.Verificacion1",
            DEBUG="True",
            # La verificación corre sobre el cliente de pruebas (http interno).
            # El redirect HTTPS de producción rompería cada petición con 301.
            PRODUCCION_SEGURA="0",
        )
        pasos = [
            ("Configuración Django", ["manage.py", "check"]),
            ("Migraciones completas", ["manage.py", "makemigrations", "--check", "--dry-run"]),
            ("Aplicación de migraciones", ["manage.py", "migrate", "--noinput"]),
            ("Carga de catálogos", ["manage.py", "cargar_datos"]),
            ("Análisis estático Ruff", ["-m", "ruff", "check", "."]),
            ("Pruebas automatizadas", ["-m", "pytest", "-q", f"--junitxml={logs / 'pytest.xml'}"]),
            (
                "Dependencias conocidas",
                [
                    "-m",
                    "pip_audit",
                    "-r",
                    "requirements.txt",
                    "--progress-spinner",
                    "off",
                    "--format",
                    "json",
                ],
            ),
        ]
        # Mismo bloque smoke que utiliza la verificación Linux oficial.
        fuente = (RAIZ / "scripts/verificar.sh").read_text(encoding="utf-8")
        smoke = fuente.split("\"$PY\" - <<'PY'\n", 1)[1].split("\nPY", 1)[0]
        pasos.append(("Rutas y API con permisos", ["-c", smoke]))
        for numero, (nombre, comando) in enumerate(pasos, 1):
            print(f"[{numero}/{len(pasos)}] {nombre}", flush=True)
            inicio = time.monotonic()
            try:
                proceso = subprocess.run(
                    [sys.executable, *comando],
                    cwd=RAIZ,
                    env=entorno,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=600,
                )
                codigo = proceso.returncode
                salida = proceso.stdout + proceso.stderr
            except subprocess.TimeoutExpired:
                codigo, salida = 124, "Tiempo máximo excedido."
            (logs / f"{numero:02d}.txt").write_text(salida, encoding="utf-8")
            resultados.append(
                {
                    "nombre": nombre,
                    "correcto": codigo == 0,
                    "codigo": codigo,
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            )
        conteo = {"total": 0, "fallos": 0, "errores": 0, "omitidas": 0}
        if (logs / "pytest.xml").exists():
            suites = ET.parse(logs / "pytest.xml").getroot().iter("testsuite")
            for suite in suites:
                for clave, atributo in [
                    ("total", "tests"),
                    ("fallos", "failures"),
                    ("errores", "errors"),
                    ("omitidas", "skipped"),
                ]:
                    conteo[clave] += int(suite.get(atributo, 0))
        sys.path[:0] = [temporal.name, str(RAIZ)]
        os.environ.update({k: entorno[k] for k in ["DJANGO_SETTINGS_MODULE", "MAILER_BACKEND"]})
        import django

        django.setup()
        from django.core import signing

        from apps.panel.calidad import SALT, huella_fuentes

        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=RAIZ, text=True
        ).strip()
        reporte = {
            "fecha": datetime.now(UTC).isoformat(),
            "revision": revision,
            "huella": huella_fuentes(RAIZ),
            "arbol_modificado": bool(
                subprocess.check_output(
                    ["git", "status", "--porcelain"],
                    cwd=RAIZ,
                ).strip()
            ),
            "entorno": MOTORES[args.motor],
            "correcto": all(r["correcto"] for r in resultados),
            "pruebas": conteo,
            "comprobaciones": resultados,
        }
        sobre = {"reporte": reporte, "firma": signing.dumps(reporte, salt=SALT)}
        provisional = destino.with_suffix(".tmp")
        provisional.write_text(json.dumps(sobre, ensure_ascii=False, indent=2), encoding="utf-8")
        provisional.replace(destino)
        print(json.dumps(reporte, ensure_ascii=False, indent=2))
        return 0 if reporte["correcto"] else 1
    finally:
        temporal.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
