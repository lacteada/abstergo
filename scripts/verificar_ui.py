"""Puerta de la interfaz: impide que el diseño se degrade sin que nadie lo note.

Comprobaciones, todas binarias:
- Hex fuera de los tokens: solo puede bajar, nunca subir.
- Archivos nuevos sin ningún color literal fuera de `:root`.
- Presupuesto de líneas por archivo de CSS: solo baja.
- Colores literales en `style=`: prohibidos (las medidas dinámicas sí se admiten).
- La galería tiene que renderizar cada componente declarado.

Se ejecuta desde `scripts/verificar.sh`, igual que ruff o pytest.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Deuda visual aceptada al crear los tokens. Solo puede bajar.
TOPE_HEX_LEGADO = 170

# Presupuesto de líneas por archivo. Solo baja: si una pantalla pide más,
# se reutiliza un componente antes que hacer crecer el CSS.
PRESUPUESTO_LINEAS = {
    "static/css/institucional.css": 956,
    "static/css/tokens.css": 60,
    "static/css/componentes.css": 190,
}

# Los archivos nuevos no admiten ningún color literal fuera de `:root`.
CSS_NUEVO = [
    RAIZ / "static/css/tokens.css",
    RAIZ / "static/css/componentes.css",
]

CSS_LEGADO = [
    RAIZ / "static/css/frameworkV1.css",
    RAIZ / "static/css/institucional.css",
]

GALERIA = RAIZ / "templates/ui/galeria.html"
COMPONENTES = [
    "campo",
    "boton",
    "chip",
    "vacio",
    "aviso",
    "resumen-error",
    "pista",
    "copiable",
    "guardado",
    "tokens",
    "checklist",
]

HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
ROOT = re.compile(r":root\s*\{[^}]*\}")
COLOR_EN_ESTILO = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\(")
ESTILO = re.compile(r'style="([^"]*)"')

errores = []


def hex_fuera_de_tokens(ruta):
    texto = ruta.read_text(encoding="utf-8")
    return len(HEX.findall(ROOT.sub("", texto)))


total_legado = sum(hex_fuera_de_tokens(ruta) for ruta in CSS_LEGADO)
if total_legado > TOPE_HEX_LEGADO:
    errores.append(
        f"colores literales fuera de tokens: {total_legado} (tope {TOPE_HEX_LEGADO}). "
        "Usa una variable de tokens.css en vez de un hex nuevo."
    )

for ruta in CSS_NUEVO:
    if not ruta.exists():
        errores.append(f"falta {ruta.relative_to(RAIZ)}: es parte del sistema de diseño.")
    elif hex_fuera_de_tokens(ruta) > 0:
        errores.append(
            f"{ruta.relative_to(RAIZ)} tiene hex fuera de :root: usa una variable de tokens.css."
        )

for nombre, tope in PRESUPUESTO_LINEAS.items():
    ruta = RAIZ / nombre
    if not ruta.exists():
        continue
    lineas = len(ruta.read_text(encoding="utf-8").splitlines())
    if lineas > tope:
        errores.append(
            f"{nombre}: {lineas} líneas, presupuesto {tope}. "
            "Reutiliza un componente en vez de hacer crecer el archivo."
        )

for plantilla in (RAIZ / "templates").rglob("*.html"):
    # El HTML de correo no soporta variables CSS: ahí el color va literal.
    if "correo" in plantilla.parts:
        continue
    for encontrado in ESTILO.finditer(plantilla.read_text(encoding="utf-8")):
        if COLOR_EN_ESTILO.search(encontrado.group(1)):
            relativa = plantilla.relative_to(RAIZ)
            errores.append(f"{relativa}: color literal en style=. Usa var(--token).")

if not GALERIA.exists():
    errores.append("falta templates/ui/galeria.html: sin galería no hay contrato visual.")
else:
    contenido = GALERIA.read_text(encoding="utf-8")
    for componente in COMPONENTES:
        if f'data-componente="{componente}"' not in contenido:
            errores.append(f"la galería no muestra el componente «{componente}».")

if errores:
    print("INTERFAZ CON HALLAZGOS")
    for error in errores:
        print(f" - {error}")
    sys.exit(1)

print(f"INTERFAZ OK · hex fuera de tokens: {total_legado}/{TOPE_HEX_LEGADO}")
