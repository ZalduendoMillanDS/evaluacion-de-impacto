"""Genera las figuras de la portada (docs/figuras) a partir del cuaderno.

1. Copia, tal cual, algunas figuras ya guardadas en el cuaderno ejecutado.
2. Ejecuta el código del cuaderno y dibuja el panel resumen de la portada.

Uso, desde la raíz del repositorio:
    python scripts/generar_figuras.py
"""
import base64
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parents[1]
CUADERNO = RAIZ / "notebooks" / "ab_testing_vs_diferencias_en_diferencias.ipynb"
DESTINO = RAIZ / "docs" / "figuras"

# Figuras del cuaderno que se copian: texto que identifica la celda -> nombre del archivo
FIGURAS_CUADERNO = {
    "5.9 CONTRASTE 2 — EVENT STUDY": "event_study.png",
    "7.5 EMPAREJAMIENTO 1:1 CON CALIPER": "balance_matching.png",
}


def copiar_figuras(nb):
    for marca, nombre in FIGURAS_CUADERNO.items():
        celdas = [c for c in nb["cells"] if c["cell_type"] == "code" and marca in "".join(c["source"])]
        assert len(celdas) == 1, f"No se encuentra una única celda con «{marca}»"
        pngs = [o["data"]["image/png"] for o in celdas[0]["outputs"] if "image/png" in o.get("data", {})]
        assert len(pngs) == 1, f"La celda «{marca}» no tiene exactamente una figura"
        (DESTINO / nombre).write_bytes(base64.b64decode(pngs[0]))
        print(f"  copiada  docs/figuras/{nombre}")


def ejecutar_codigo(nb):
    """Ejecuta las celdas de código del cuaderno y devuelve sus variables."""
    ns = {"display": lambda *a, **k: None}
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            exec("".join(c["source"]), ns)
            plt.close("all")
    return ns


# ------------------------------------------------------------------------- panel
TINTA, TINTA2, REJILLA, EJE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
AZUL, GRIS = "#2E5EAA", "#7F8C8D"
BIEN, MAL = "#0aac23", "#dc3c3d"
coma = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))


def pp(v):
    return f"{v:+.2f}".replace(".", ",") + " pp"


def dibujar_panel(ns):
    panel, VERDAD, resumen = ns["panel"], ns["VERDAD"], ns["resumen"]
    por_pais, brecha, dd = ns["por_pais"], ns["brecha"], ns["dd"]

    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10, "text.color": TINTA,
        "axes.edgecolor": EJE, "axes.labelcolor": TINTA2, "xtick.color": TINTA2,
        "ytick.color": TINTA2, "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.8,
        "grid.alpha": 1, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "figure.dpi": 130,
    })
    fig = plt.figure(figsize=(13, 11.4), facecolor="white")
    fig.text(0.04, 0.977, "¿Cuánto vale de verdad el nuevo checkout?", fontsize=17,
             weight="bold", va="top")
    fig.text(0.04, 0.953, "El mismo caso analizado con cinco métodos y comparado con el efecto "
             "real, que se conoce porque los datos son simulados", fontsize=10.5,
             color=TINTA2, va="top")

    # --- Fila 1: fichas -------------------------------------------------------------
    fichas = [
        ("A/B test · piloto España", resumen.loc[0, "estim_pp"], resumen.loc[0, "real_pp"]),
        ("DiD · despliegue global", resumen.loc[1, "estim_pp"], resumen.loc[1, "real_pp"]),
        ("Wald · sobre quien lo usa", resumen.loc[7, "estim_pp"], resumen.loc[7, "real_pp"]),
        ("Adoptantes vs. no adoptantes", resumen.loc[4, "estim_pp"], resumen.loc[4, "real_pp"]),
    ]
    for j, (titulo, est, real) in enumerate(fichas):
        ax = fig.add_axes([0.04 + j * 0.24, 0.825, 0.215, 0.10]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor="#f9f9f9",
                                   edgecolor="#e2e2e2", lw=1))
        ok = abs(est - real) < 0.5
        ax.text(0.06, 0.78, titulo, fontsize=10, color=TINTA2, transform=ax.transAxes)
        ax.text(0.06, 0.38, pp(est), fontsize=21, weight="bold", transform=ax.transAxes)
        ax.text(0.06, 0.11, f"real: {pp(real)}", fontsize=9.5, color=TINTA2, transform=ax.transAxes)
        ax.text(0.94, 0.11, "✓ cerca del real" if ok else "✗ sesgo grave", fontsize=9.5,
                ha="right", weight="bold", color=BIEN if ok else MAL, transform=ax.transAxes)

    # --- Fila 2 izquierda: así razona un DiD -------------------------------------------
    ax = fig.add_axes([0.06, 0.465, 0.40, 0.27])
    serie = panel.groupby(["plataforma", "semana"])["compra"].mean().unstack(0) * 100
    s_and, s_ios = serie["android"], serie["ios"]
    contraf = s_ios + (s_and[s_and.index < 0] - s_ios[s_ios.index < 0]).mean()
    post = contraf.index >= 0
    ax.plot(s_ios.index, s_ios, color=GRIS, lw=2, marker="o", ms=4, label="iOS (sin cambios)")
    ax.plot(s_and.index, s_and, color=AZUL, lw=2, marker="o", ms=4,
            label="Android (recibe el rediseño)")
    ax.plot(contraf.index[post], contraf[post], color=AZUL, lw=1.6, ls=(0, (4, 3)),
            label="Android sin rediseño (contrafactual)")
    ax.fill_between(contraf.index[post], contraf[post], s_and[post], color=AZUL, alpha=0.12,
                    lw=0, label=f"efecto del rediseño (media {pp(dd * 100)})")
    ax.axvline(-0.5, color=EJE, lw=1)
    ax.set_ylim(8.6, 13.9)
    ax.text(-0.3, 8.7, "despliegue →", color=TINTA2, fontsize=9, va="bottom")
    ax.set_title("Así razona un DiD: lo que cambió Android menos lo que\n"
                 "habría cambiado igualmente (lo que cambió iOS)",
                 loc="left", fontsize=11, weight="bold")
    ax.set_xlabel("Semana respecto al despliegue"); ax.set_ylabel("Conversión (%)")
    ax.yaxis.set_major_formatter(coma)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", ncol=2)

    # --- Fila 2 derecha: cada método frente a la verdad --------------------------------
    ax = fig.add_axes([0.70, 0.465, 0.27, 0.27])
    cortas = {"A/B test, piloto España (ATE)": "A/B test (piloto España)",
              "DiD 2x2 global (ITT)": "DiD 2×2 global",
              "DiD TWFE con controles (ITT)": "DiD con efectos fijos",
              "DiD con control inadecuado (web)": "DiD con la web como control",
              "Comparación directa de adoptantes": "Adoptantes vs. no adoptantes",
              "Matching (vecino + caliper)": "Matching", "IPW": "IPW",
              "Wald / LATE (DiD ÷ adopción)": "Wald (DiD ÷ adopción)"}
    r = resumen.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(r))
    xerr = np.where(np.isnan(r.se), 0, 1.96 * r.se * 100)
    ax.errorbar(r.estim_pp, y, xerr=xerr, fmt="none", ecolor=AZUL, elinewidth=1.4, zorder=2)
    ax.scatter(r.estim_pp, y, s=55, color=AZUL, edgecolor="white", linewidth=1.5, zorder=3,
               label="Estimación (IC 95 %)")
    ax.scatter(r.real_pp, y, s=60, marker="D", facecolor="none", edgecolor=TINTA,
               linewidth=1.6, zorder=4, label="Efecto real")
    ax.axvline(0, color=EJE, lw=1)
    ax.set_yticks(y); ax.set_yticklabels([cortas[m] for m in r.metodo], fontsize=9)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(coma); ax.set_xlabel("Efecto sobre la conversión (pp)")
    ax.set_title("Cada método frente al efecto real", loc="left", fontsize=11, weight="bold")
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")

    # --- Fila 3 izquierda: por mercado --------------------------------------------------
    ax = fig.add_axes([0.06, 0.075, 0.36, 0.25])
    yy = np.arange(len(por_pais))[::-1]
    ax.errorbar(por_pais.DiD_pp, yy, xerr=1.96 * por_pais.SE_pp, fmt="none", ecolor=AZUL,
                elinewidth=1.4, zorder=2)
    ax.scatter(por_pais.DiD_pp, yy, s=55, color=AZUL, edgecolor="white", linewidth=1.5,
               zorder=3, label="Estimación DiD (IC 95 %)")
    ax.scatter(por_pais.ITT_real_pp, yy, s=60, marker="D", facecolor="none", edgecolor=TINTA,
               linewidth=1.6, zorder=4, label="Efecto real")
    ax.axvline(0, color=EJE, lw=1)
    ax.set_yticks(yy); ax.set_yticklabels(por_pais.pais, fontsize=10)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(coma); ax.set_xlabel("Efecto sobre la conversión (pp)")
    ax.set_title("Por mercado: fuera de España el efecto es pequeño,\n"
                 "pero no cero (no significativo no es nulo)",
                 loc="left", fontsize=11, weight="bold")
    ax.set_ylim(-0.6, len(por_pais) - 0.4)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")

    # --- Fila 3 derecha: la brecha paso a paso -----------------------------------------
    ax = fig.add_axes([0.70, 0.075, 0.27, 0.25])
    etiquetas = ["A/B · piloto España", "DiD España · quien adopta", "DiD España · todo Android",
                 "Global · quien adopta", "Global · cifra del negocio"]
    vals = brecha["valor (pp)"].to_numpy()
    yb = np.arange(len(vals))[::-1]
    ax.set_axisbelow(True)
    ax.barh(yb, vals, height=0.42, color=AZUL)
    for yi, v in zip(yb, vals):
        ax.text(v + 0.05, yi, pp(v).replace("+", ""), va="center", fontsize=9, color=TINTA)
    ax.set_yticks(yb); ax.set_yticklabels(etiquetas, fontsize=9)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(vals) * 1.3)
    ax.xaxis.set_major_formatter(coma); ax.set_xlabel("Efecto estimado (pp)")
    ax.set_title(f"De {pp(vals[0]).replace('+', '')} a {pp(vals[-1]).replace('+', '')}: "
                 "cada cifra responde\na una pregunta distinta",
                 loc="left", fontsize=11, weight="bold")

    fig.text(0.04, 0.012, "Datos simulados · todas las cifras salen del cuaderno "
             "notebooks/ab_testing_vs_diferencias_en_diferencias.ipynb",
             fontsize=8.5, color=TINTA2)
    fig.savefig(DESTINO / "panel_resultados.png", facecolor="white")
    plt.close(fig)
    print("  dibujado docs/figuras/panel_resultados.png")


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    nb = json.loads(CUADERNO.read_text(encoding="utf-8"))
    copiar_figuras(nb)
    dibujar_panel(ejecutar_codigo(nb))
