import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "evaluacion"))
from metricas import wilson, recall_clase, matriz
from baselines import regla_tipo, regla_urgencia


def test_wilson_coincide_con_readme():
    lo, hi = wilson(10, 12)
    assert round(lo * 100) == 55 and round(hi * 100) == 95
    lo, hi = wilson(9, 10)
    assert round(lo * 100) == 60 and round(hi * 100) == 98


def test_wilson_cero_fabricadas_26():
    lo, hi = wilson(0, 26)
    assert lo == 0 and round(hi * 100, 1) == 12.9


def test_recall_y_matriz():
    r = ["alta", "alta", "baja"]
    p = ["alta", "media", "baja"]
    assert recall_clase(r, p, "alta") == (1, 2)
    assert matriz(["a"], ["x"], ["a"])["a"]["SIN_RESULTADO"] == 1


def test_reglas_basicas():
    assert regla_tipo("Los resultados de un paciente podrían estar afectados") == "pacientes"
    assert regla_urgencia("El equipo está parado") == "alta"
