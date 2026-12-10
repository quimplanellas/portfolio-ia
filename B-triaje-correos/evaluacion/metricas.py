"""Métricas sin dependencias: intervalo de Wilson, matriz de confusión, recall por clase."""
from math import sqrt


def wilson(k, n, z=1.96):
    """Intervalo de Wilson al 95 % para k aciertos de n. Devuelve (bajo, alto) en [0,1]."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    a = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - a) / d, (c + a) / d)


def fmt(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.0f} %; IC95 {100*lo:.0f}-{100*hi:.0f} %)" if n else "n/d"


def matriz(reales, predichos, clases):
    m = {r: {p: 0 for p in clases + ["SIN_RESULTADO"]} for r in clases}
    for r, p in zip(reales, predichos):
        m[r][p if p in clases else "SIN_RESULTADO"] += 1
    return m


def recall_clase(reales, predichos, clase):
    idx = [i for i, r in enumerate(reales) if r == clase]
    return sum(1 for i in idx if predichos[i] == clase), len(idx)
