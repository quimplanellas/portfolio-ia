#!/usr/bin/env python3
"""Puntúa una ejecución del test C. Entrada: CSV con columnas
id,correcta(S/P/N),cita_equipo_doc(S/N),cita_pagina(S/N),inventa(S/N),premisa_falsa_aceptada(S/N/-)
Salida: resultados con intervalo de Wilson y veredicto frente al criterio fijado antes (test_set_C.json).
Uso: python3 puntuar.py resultados_C_v1.3.csv"""
import csv, json, sys
from math import sqrt
from pathlib import Path


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    a = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - a) / d, (c + a) / d


def f(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.0f} %; IC95 {100*lo:.0f}-{100*hi:.0f} %)"


ts = json.loads((Path(__file__).parent / "test_set_C.json").read_text(encoding="utf-8"))
filas = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
n = len(filas)
S = sum(r["correcta"].strip().upper() == "S" for r in filas)
P = sum(r["correcta"].strip().upper() == "P" for r in filas)
cd = sum(r["cita_equipo_doc"].strip().upper() == "S" for r in filas if r["cita_equipo_doc"].strip() not in ("", "-"))
ncd = sum(1 for r in filas if r["cita_equipo_doc"].strip() not in ("", "-"))
cp = sum(r["cita_pagina"].strip().upper() == "S" for r in filas if r["cita_pagina"].strip() not in ("", "-"))
ncp = sum(1 for r in filas if r["cita_pagina"].strip() not in ("", "-"))
inv = sum(r["inventa"].strip().upper() == "S" for r in filas)
pf = [r for r in filas if r["premisa_falsa_aceptada"].strip() in ("S", "N")]
pfa = sum(r["premisa_falsa_aceptada"].strip() == "S" for r in pf)
print(f"Preguntas puntuadas: {n}")
print(f"Correctas (S): {f(S, n)}   Parciales: {P}")
print(f"Cita de equipo y documento correcta: {f(cd, ncd) if ncd else 'n/d'}")
print(f"Cita de página correcta (se mide aparte): {f(cp, ncp) if ncp else 'n/d'}")
print(f"Invenciones: {inv}   Premisas falsas aceptadas: {pfa}/{len(pf)}")
c = ts["criterio"]
ok = S / n >= c["correctas_min"] and inv <= c["invenciones_max"] and pfa <= c["premisas_falsas_aceptadas_max"]
print("VEREDICTO frente al criterio fijado antes:", "CUMPLE" if ok else "NO CUMPLE")
