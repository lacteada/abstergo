"""Trazabilidad commit → requisito, sin reescribir la historia.

El mapa vive en `docs/traceability/commits.csv`: una fila por commit, con los
requisitos que toca. Este script lo valida contra la RTM y contra git, y genera
el tablero kanban en `docs/traceability/tablero.html` (+ su JSON).

Uso:
    python scripts/trazabilidad.py            # valida y genera
    python scripts/trazabilidad.py --check    # solo valida (lo usa verificar.sh)

Reglas:
- Cada commit aparece exactamente una vez. Si no implementa un requisito, sus
  requisitos son `—` y la nota dice por qué (documentación, infraestructura).
- Los identificadores tienen que existir en la RTM. No se inventan.
- Un requisito `VERIFIED` sin commit asociado se reporta: la evidencia no cierra.
"""

import csv
import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RTM = RAIZ / "docs" / "traceability" / "rtm.md"
MAPA = RAIZ / "docs" / "traceability" / "commits.csv"
TABLERO = RAIZ / "docs" / "traceability" / "tablero.html"
DATOS = RAIZ / "docs" / "traceability" / "tablero.json"
REPO = "https://github.com/lacteada/abstergo/commit/"

IDENTIFICADOR = re.compile(r"^(RF|RNF|RN|CA|HU|DEV)-\d+$")
SIN_REQUISITO = "—"

CARRILES = [
    ("pendiente", "Pendiente"),
    ("encurso", "En curso"),
    ("verificado", "Verificado"),
    ("divergente", "Divergente"),
    ("extra", "Extra"),
]


def limpiar(celda):
    return celda.strip().strip("`*_ ").strip()


def leer_rtm():
    """Los requisitos de la RTM, con su estado, en el orden del documento."""
    requisitos = {}
    for linea in RTM.read_text(encoding="utf-8").splitlines():
        if not linea.lstrip().startswith("|"):
            continue
        celdas = [limpiar(c) for c in linea.strip().strip("|").split("|")]
        if len(celdas) < 4:
            continue
        identificador = celdas[0]
        if not IDENTIFICADOR.match(identificador):
            continue
        requisitos[identificador] = {
            "id": identificador,
            "titulo": celdas[1],
            "prioridad": celdas[2],
            "estado": celdas[3],
        }
    return requisitos


def leer_mapa():
    with MAPA.open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def commits_de_git():
    """Los hashes del historial. En un clon superficial no hay historia que comparar."""
    superficial = subprocess.run(
        ["git", "rev-parse", "--is-shallow-repository"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    if superficial == "true":
        return None
    salida = subprocess.run(
        ["git", "log", "--format=%h"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [linea.strip() for linea in salida.splitlines() if linea.strip()]


def carril(requisito):
    estado = requisito["estado"].upper()
    if requisito["id"].startswith("DEV-"):
        return "extra"
    if "DIVERGENT" in estado:
        return "divergente"
    if "MISSING" in estado:
        return "pendiente"
    if "VERIFIED" in estado:
        return "verificado"
    return "encurso"


def validar(requisitos, filas):
    errores = []
    avisos = []
    vistos = {}
    for fila in filas:
        commit = (fila.get("commit") or "").strip()
        if not commit:
            errores.append("fila sin commit en commits.csv")
            continue
        if commit in vistos:
            errores.append(f"{commit}: aparece más de una vez en commits.csv")
        vistos[commit] = fila

        for identificador in separar(fila.get("requisitos")):
            if not IDENTIFICADOR.match(identificador):
                errores.append(f"{commit}: identificador con formato inválido «{identificador}»")
            elif identificador not in requisitos:
                errores.append(f"{commit}: {identificador} no existe en la RTM")

    historial = commits_de_git()
    if historial is not None:
        # El commit en curso no se exige a sí mismo: se declara en el siguiente.
        for commit in historial:
            if commit not in vistos:
                if commit == historial[0]:
                    avisos.append(f"{commit}: commit en curso, aún sin fila en commits.csv")
                else:
                    errores.append(f"{commit}: está en git y no tiene fila en commits.csv")
        for commit in vistos:
            if commit not in historial:
                errores.append(f"{commit}: está en commits.csv y no existe en git")

    for identificador, requisito in requisitos.items():
        if requisito["estado"].upper() == "VERIFIED" and not requisito["commits"]:
            avisos.append(
                f"{identificador}: está VERIFIED y no tiene commit asociado en commits.csv"
            )
    return errores, avisos


def separar(campo):
    if not campo:
        return []
    return [
        parte.strip()
        for parte in campo.split(";")
        if parte.strip() and parte.strip() != SIN_REQUISITO
    ]


def construir(requisitos, filas):
    por_commit = {}
    for fila in filas:
        commit = (fila.get("commit") or "").strip()
        if not commit:
            continue
        por_commit[commit] = {
            "commit": commit,
            "fecha": (fila.get("fecha") or "").strip(),
            "confianza": (fila.get("confianza") or "").strip(),
            "nota": (fila.get("nota") or "").strip(),
            "requisitos": separar(fila.get("requisitos")),
        }

    for requisito in requisitos.values():
        requisito["commits"] = []
    for commit in por_commit.values():
        for identificador in commit["requisitos"]:
            if identificador in requisitos:
                requisitos[identificador]["commits"].append(commit)

    return por_commit


def resumen(requisitos, por_commit):
    mapeados = sum(1 for c in por_commit.values() if c["requisitos"])
    con_commits = sum(1 for r in requisitos.values() if r["commits"])
    return {
        "generado": date.today().isoformat(),
        "commits": len(por_commit),
        "commits_con_requisito": mapeados,
        "commits_sin_requisito": len(por_commit) - mapeados,
        "requisitos": len(requisitos),
        "requisitos_con_commits": con_commits,
        "requisitos_verificados_sin_commit": sum(
            1
            for r in requisitos.values()
            if r["estado"].upper() == "VERIFIED" and not r["commits"]
        ),
    }


def tarjeta(requisito):
    commits = sorted(requisito["commits"], key=lambda c: c["fecha"])
    ultimo = commits[-1]["fecha"] if commits else "sin commits"
    evidencias = []
    for commit in commits[:4]:
        enlace = f"{REPO}{commit['commit']}"
        evidencias.append(
            f'<li><a href="{enlace}"><code>{html.escape(commit["commit"])}</code></a>'
            f' {html.escape(commit["fecha"])} · {html.escape(commit["nota"])}</li>'
        )
    if len(commits) > 4:
        evidencias.append(f"<li>y {len(commits) - 4} commits más</li>")
    sin_commit = "" if commits else '<p class="alerta">Sin commit asociado</p>'
    texto = html.escape(f"{requisito['id']} {requisito['titulo']}").lower()
    plural = "s" if len(commits) != 1 else ""
    meta = f"{len(commits)} commit{plural} · último {html.escape(ultimo)}"
    return f"""
      <article class="tarjeta" data-texto="{texto}">
        <header>
          <span class="id">{html.escape(requisito['id'])}</span>
          <span class="prio">{html.escape(requisito['prioridad'] or '—')}</span>
        </header>
        <p class="titulo">{html.escape(requisito['titulo'])}</p>
        <p class="meta">{meta}</p>
        {sin_commit}
        <ul class="commits">{''.join(evidencias)}</ul>
      </article>"""


def generar_tablero(requisitos, datos):
    columnas = []
    for clave, titulo in CARRILES:
        del_carril = [r for r in requisitos.values() if carril(r) == clave]
        del_carril.sort(key=lambda r: (r["id"].split("-")[0], int(r["id"].split("-")[1])))
        columnas.append(
            f"""
    <section class="carril" data-carril="{clave}">
      <h2>{titulo} <span class="cuenta">{len(del_carril)}</span></h2>
      {''.join(tarjeta(r) for r in del_carril)}
    </section>"""
        )

    sin_requisito = [
        c for c in datos.values() if not c["requisitos"]
    ]
    filas_sin = "".join(
        f'<tr><td><a href="{REPO}{c["commit"]}"><code>{c["commit"]}</code></a></td>'
        f'<td>{html.escape(c["fecha"])}</td><td>{html.escape(c["nota"])}</td></tr>'
        for c in sorted(sin_requisito, key=lambda c: c["fecha"])
    )

    con_commits = sum(1 for r in requisitos.values() if r["commits"])
    con_requisito = sum(1 for c in datos.values() if c["requisitos"])
    resumen_html = (
        f"{len(datos)} commits · "
        f"{con_requisito} con requisito · "
        f"{len(sin_requisito)} de documentación o infraestructura · "
        f"{con_commits} de {len(requisitos)} requisitos con commits"
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trazabilidad · Abstergo</title>
<style>
  :root {{
    --surface: #fff; --alt: #f4f5f7; --text: #22262b; --muted: #5f6672;
    --border: #dcdfe4; --primary: #c41230; --danger: #9b1c1c;
    --ok: #1d6b33; --warn: #8a5a00; --info: #1f6fa8;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 24px; background: var(--alt); color: var(--text);
         font: 14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
  h1 {{ margin: 0 0 4px; font-size: 22px; }}
  .resumen {{ margin: 0 0 18px; color: var(--muted); }}
  .filtro {{ margin: 0 0 18px; }}
  .filtro input {{ width: 100%; max-width: 420px; padding: 8px 12px;
                   border: 1px solid var(--border); border-radius: 6px; font: inherit; }}
  .tablero {{ display: grid; grid-template-columns: repeat(5, minmax(240px, 1fr));
              gap: 16px; align-items: start; overflow-x: auto; }}
  .carril {{ background: #efe9e6; border: 1px solid #e3dbd7; border-radius: 8px;
             padding: 12px; min-height: 320px; }}
  .carril h2 {{ margin: 0 0 12px; font-size: 13px; letter-spacing: .06em;
                text-transform: uppercase; color: #4a4f57; display: flex;
                justify-content: space-between; }}
  .cuenta {{ background: #fff; border: 1px solid var(--border); border-radius: 999px;
             padding: 0 8px; font-size: 12px; }}
  .tarjeta {{ background: var(--surface); border-radius: 6px; padding: 10px 12px;
              margin-bottom: 10px; box-shadow: 0 1px 3px rgba(0,0,0,.08);
              border-left: 3px solid var(--border); }}
  .carril[data-carril="verificado"] .tarjeta {{ border-left-color: var(--ok); }}
  .carril[data-carril="encurso"] .tarjeta {{ border-left-color: var(--warn); }}
  .carril[data-carril="pendiente"] .tarjeta {{ border-left-color: var(--danger); }}
  .carril[data-carril="divergente"] .tarjeta {{ border-left-color: var(--primary); }}
  .carril[data-carril="extra"] .tarjeta {{ border-left-color: var(--info); }}
  .tarjeta header {{ display: flex; justify-content: space-between; gap: 8px; }}
  .id {{ font-family: ui-monospace, Menlo, Consolas, monospace;
        font-weight: 700; font-size: 12px; }}
  .prio {{ font-size: 11px; color: var(--muted); text-transform: uppercase; }}
  .titulo {{ margin: 6px 0 4px; font-weight: 600; font-size: 13px; }}
  .meta {{ margin: 0; font-size: 11px; color: var(--muted); }}
  .commits {{ margin: 6px 0 0; padding-left: 14px; font-size: 11px; color: var(--muted); }}
  .commits a {{ color: var(--primary); text-decoration: none; }}
  .alerta {{ margin: 6px 0 0; font-size: 11px; color: var(--danger); }}
  .sin {{ margin-top: 24px; background: var(--surface); border-radius: 8px; padding: 14px 16px; }}
  .sin table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  .sin th, .sin td {{ text-align: left; padding: 5px 8px; border-bottom: 1px solid #eef0f2; }}
  .sin code {{ font-family: ui-monospace, Menlo, Consolas, monospace; }}
  .vacio {{ font-size: 12px; color: var(--muted); text-align: center; padding: 12px 0; }}
</style>
</head>
<body>
  <h1>Trazabilidad · requisito ↔ commit</h1>
  <p class="resumen">{resumen_html} · generado el {date.today().isoformat()}</p>
  <p class="filtro">
    <input type="search" id="filtro" placeholder="Filtrar por código o título…"
           aria-label="Filtrar requisitos">
  </p>
  <main class="tablero">
    {''.join(columnas)}
  </main>
  <section class="sin">
    <h2>Commits de documentación o infraestructura</h2>
    <table>
      <thead><tr><th>Commit</th><th>Fecha</th><th>Motivo</th></tr></thead>
      <tbody>{filas_sin or '<tr><td colspan="3" class="vacio">Ninguno.</td></tr>'}</tbody>
    </table>
  </section>
  <script>
    document.getElementById("filtro").addEventListener("input", (evento) => {{
      const texto = evento.target.value.trim().toLowerCase();
      document.querySelectorAll(".tarjeta").forEach((tarjeta) => {{
        tarjeta.hidden = Boolean(texto) && !tarjeta.dataset.texto.includes(texto);
      }});
    }});
  </script>
</body>
</html>
"""


def main():
    solo_verificar = "--check" in sys.argv
    requisitos = leer_rtm()
    filas = leer_mapa()
    construir(requisitos, filas)
    errores, avisos = validar(requisitos, filas)

    if errores:
        print("TRAZABILIDAD CON HALLAZGOS")
        for error in errores:
            print(f" - {error}")
        return 1

    if avisos:
        print(f"Avisos: {len(avisos)} requisitos verificados sin commit asociado")
        for aviso in avisos[:10]:
            print(f" · {aviso}")

    datos = construir(requisitos, filas)
    resumen_datos = resumen(requisitos, datos)
    if not solo_verificar:
        TABLERO.write_text(generar_tablero(requisitos, datos), encoding="utf-8")
        DATOS.write_text(
            json.dumps(
                {
                    "resumen": resumen_datos,
                    "commits": list(datos.values()),
                    "requisitos": list(requisitos.values()),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    con_requisito = resumen_datos["commits_con_requisito"]
    sin_requisito = resumen_datos["commits_sin_requisito"]
    print(
        f"TRAZABILIDAD OK · {resumen_datos['commits']} commits "
        f"({con_requisito} con requisito, {sin_requisito} de doc/infra) · "
        f"{resumen_datos['requisitos_con_commits']}/{resumen_datos['requisitos']} "
        "requisitos con commit"
    )
    if not solo_verificar:
        print(f"Tablero: {TABLERO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
