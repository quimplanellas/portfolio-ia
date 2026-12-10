#!/usr/bin/env python3
"""
evaluar.py - Compara la salida de correos.py con respuestas_correctas.csv.

Uso: python3 evaluar.py [carpeta] [--respuestas archivo.csv]
     carpeta por defecto resultados_v1; respuestas por defecto respuestas_correctas.csv

Columnas evaluadas: tipo, urgencia, escalar, aviso, faltan (datos_que_faltan contiene
faltan_minimo). No juzga los borradores. Solo usa la biblioteca estándar.
"""

import argparse
import csv
import json
from pathlib import Path

ARCHIVO_CORRECTAS = Path("respuestas_correctas.csv")
COLUMNAS = ["tipo", "urgencia", "escalar", "aviso", "faltan"]


def lista(valor):
    """'a|b|c' -> ['a','b','c']; vacío -> []."""
    return [x.strip() for x in (valor or "").split("|") if x.strip()]


def norm_dato(x):
    """Nombre de dato en minúsculas; numeros_serie y numero_serie son equivalentes."""
    x = str(x).strip().lower()
    return "numero_serie" if x == "numeros_serie" else x


def evaluar_correo(esperado, r):
    """Devuelve {columna: True/False} para un correo."""
    escalar_esperado = esperado["escalar"].strip().lower() in ("si", "sí", "true")
    aviso_esperado = esperado["aviso"].strip().lower()
    aviso_esperado = None if aviso_esperado in ("", "no", "null") else aviso_esperado
    faltan = {norm_dato(x) for x in r.get("datos_que_faltan") or []}
    return {
        "tipo": r.get("tipo") in lista(esperado["tipos_aceptados"]),
        "urgencia": r.get("urgencia") in lista(esperado["urgencias_aceptadas"]),
        "escalar": r.get("escalar") is escalar_esperado,
        "aviso": r.get("aviso") == aviso_esperado,
        "faltan": all(norm_dato(x) in faltan for x in lista(esperado["faltan_minimo"])),
    }


def main():
    parser = argparse.ArgumentParser(description="Evalúa la salida de correos.py.")
    parser.add_argument("carpeta", nargs="?", default="resultados_v1",
                        help="carpeta de resultados (por defecto resultados_v1)")
    parser.add_argument("--respuestas", default=str(ARCHIVO_CORRECTAS),
                        help=f"CSV de respuestas correctas (por defecto {ARCHIVO_CORRECTAS})")
    args = parser.parse_args()
    carpeta = Path(args.carpeta)
    archivo = Path(args.respuestas)
    if not archivo.exists():
        raise SystemExit(f"No encuentro {archivo}")
    with archivo.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))

    totales = {c: 0 for c in COLUMNAS}
    evaluados = 0
    linea = "=" * 62
    print(linea)
    print(f"{'CORREO':<10}" + "".join(f"{c.upper():<10}" for c in COLUMNAS))
    print("-" * 62)
    for esperado in filas:
        # El id puede ser "h01" (resultado h01.json) o "01" (resultado correo01.json).
        nombre = esperado["id"]
        if not (carpeta / f"{nombre}.json").exists():
            nombre = f"correo{esperado['id']}"
        ruta = carpeta / f"{nombre}.json"
        if not ruta.exists():
            print(f"{nombre:<10}SIN RESULTADO")
            continue
        resultado = evaluar_correo(esperado, json.loads(ruta.read_text(encoding="utf-8")))
        evaluados += 1
        for c in COLUMNAS:
            totales[c] += resultado[c]
        print(f"{nombre:<10}" + "".join(f"{'OK' if resultado[c] else 'FALLA':<10}" for c in COLUMNAS))
    print("-" * 62)
    print(f"{'TOTAL':<10}" + "".join(f"{totales[c]}/{evaluados:<8}" for c in COLUMNAS))
    print(linea)


if __name__ == "__main__":
    main()
