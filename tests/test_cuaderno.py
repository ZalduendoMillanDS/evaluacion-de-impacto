"""Comprueba que el cuaderno se ejecuta de arriba abajo y reproduce exactamente sus salidas.

Se ejecuta una copia del cuaderno en limpio y se compara, celda a celda, cada número que
aparece en las salidas con los que hay guardados en el repositorio. Además se comprueban
explícitamente las cifras principales del análisis.
"""
import copy
import json
import re
from pathlib import Path

import nbformat
import pytest
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parents[1]
CUADERNO = RAIZ / "notebooks" / "ab_testing_vs_diferencias_en_diferencias.ipynb"
NUMERO = re.compile(r"[-+]?\d[\d,]*\.?\d*(?:e[-+]?\d+)?")

# Cifras principales tal como aparecen en las salidas del cuaderno
CIFRAS_CLAVE = [
    "Panel  : 407,785 sesiones · 59,669 usuarios",             # datos simulados
    "Adopción de la v7.0    : 82.3%",
    "Lift absoluto                +2.93 pp",                   # A/B test
    "IC 95% del lift     [2.03 pp , 3.83 pp]",
    "Estimador DiD        : +0.955 pp",                        # DiD 2x2
    "IC 95% del efecto: [0.53 pp , 1.38 pp]",
    "-2.9993",                                                  # DiD con la web
    "b7 · diferencial de España      2.2245",                  # triple diferencia
    "Wald = ITT / adopción  +1.16 pp",                         # Wald
    "Matching (vecino + caliper)      4.7500",                 # matching
    "Desviación típica placebo : 0.2088 pp",                   # placebo recalculado
    "0 de 500 placebos igualan o superan el efecto real",
]


def texto_salidas(celda):
    partes = []
    for o in celda.get("outputs", []):
        if o.get("output_type") == "stream":
            partes.append("".join(o["text"]) if isinstance(o["text"], list) else o["text"])
        elif "text/plain" in o.get("data", {}) and "image/png" not in o["data"]:
            t = o["data"]["text/plain"]
            partes.append("".join(t) if isinstance(t, list) else t)
    return "\n".join(partes)


@pytest.fixture(scope="module")
def ejecutado():
    nb = nbformat.read(CUADERNO, as_version=4)
    nuevo = copy.deepcopy(nb)
    NotebookClient(nuevo, timeout=900, kernel_name="python3",
                   resources={"metadata": {"path": str(CUADERNO.parent)}}).execute()
    return nb, nuevo


def test_se_ejecuta_sin_errores(ejecutado):
    _, nuevo = ejecutado
    errores = [o for c in nuevo.cells if c.cell_type == "code" for o in c.outputs
               if o.output_type == "error"]
    assert not errores, f"El cuaderno da errores: {[e.ename for e in errores]}"


def test_reproduce_todas_las_salidas_guardadas(ejecutado):
    guardado, nuevo = ejecutado
    distintas = []
    for i, (a, b) in enumerate(zip(guardado.cells, nuevo.cells)):
        if a.cell_type != "code":
            continue
        if NUMERO.findall(texto_salidas(a)) != NUMERO.findall(texto_salidas(b)):
            distintas.append(i)
    assert not distintas, f"Celdas cuyas cifras no se reproducen: {distintas}"


def test_salidas_guardadas_de_una_ejecucion_limpia():
    nb = json.loads(CUADERNO.read_text(encoding="utf-8"))
    contadores = [c["execution_count"] for c in nb["cells"] if c["cell_type"] == "code"]
    assert contadores == list(range(1, len(contadores) + 1)), \
        "Las salidas guardadas no proceden de una ejecución en orden de arriba abajo"


@pytest.mark.parametrize("cifra", CIFRAS_CLAVE)
def test_cifras_principales(ejecutado, cifra):
    _, nuevo = ejecutado
    todo = "\n".join(texto_salidas(c) for c in nuevo.cells if c.cell_type == "code")
    assert cifra in todo, f"No aparece en las salidas: {cifra!r}"
