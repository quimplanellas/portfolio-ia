#!/usr/bin/env python3
"""Evaluación ampliada de la pieza B, offline: no llama a ningún modelo.

Lee los correos, las respuestas correctas y los JSON ya generados por correos.py y calcula:
exactitud con intervalo de Wilson, matriz de confusión de tipo, recall de la clase urgente,
y la comparación con dos líneas base sin LLM. Falla (código 1) si no se cumple el criterio.
Uso: python3 evaluacion/evaluar_completo.py [--raiz .] [--salida informe.md] [--umbral-tipo 0.9]
"""
import argparse, csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from metricas import fmt, matriz, recall_clase, wilson
from baselines import TIPOS, regla_tipo, regla_urgencia, tfidf_modelo

CONJUNTOS = {  # nombre: (carpeta correos, csv, carpeta resultados, prefijo)
    "desarrollo": ("correos", "respuestas_correctas.csv", None, "correo"),
    "holdout1": ("correos_holdout", "respuestas_holdout.csv", "resultados_holdout_v3", ""),
    "holdout2": ("correos_holdout2", "respuestas_holdout2.csv", "resultados_holdout2_v4", ""),
}


def cargar(raiz, nombre):
    carp, csvf, res, pref = CONJUNTOS[nombre]
    filas = list(csv.DictReader((raiz / csvf).open(encoding="utf-8")))
    out = []
    for f in filas:
        ident = f["id"]
        arch = f"{pref}{ident}.txt" if pref else f"{ident}.txt"
        texto = (raiz / carp / arch).read_text(encoding="utf-8")
        pred = None
        if res:
            p = raiz / res / f"{ident}.json"
            if p.exists():
                pred = json.loads(p.read_text(encoding="utf-8"))
        out.append({"id": ident, "texto": texto, "esp": f, "llm": pred})
    return out


def acierta_tipo(esp, tipo):
    return tipo in [x for x in esp["tipos_aceptados"].split("|") if x]


def acierta_urg(esp, urg):
    return urg in [x for x in esp["urgencias_aceptadas"].split("|") if x]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--salida", default="")
    ap.add_argument("--umbral-tipo", type=float, default=0.9)
    a = ap.parse_args()
    raiz = Path(a.raiz)
    dev = cargar(raiz, "desarrollo")
    mod = tfidf_modelo([d["texto"] for d in dev], [d["esp"]["tipo"] for d in dev])
    held = cargar(raiz, "holdout1") + cargar(raiz, "holdout2")

    L = []
    def p(s=""):
        L.append(s)
    p("# Evaluación ampliada de la pieza B (offline)\n")
    p("Conjunto: 22 correos de holdout (12 + 10), ejecutados una sola vez cada uno. Las líneas base no se ajustaron con ellos.\n")
    p("Un correo sin resultado del LLM cuenta como fallo (conservador).\n")

    sistemas = {"LLM (v3 en holdout 1, v4 en holdout 2)": [], "Reglas por palabras clave": [], "TF-IDF + regresión logística (entrenada con 20 de desarrollo)": []}
    reales_t, reales_u = [], []
    pred_t = {k: [] for k in sistemas}
    pred_u = {k: [] for k in sistemas}
    k0, k1, k2 = list(sistemas)
    for e in held:
        reales_t.append(e["esp"]["tipo"]); reales_u.append(e["esp"]["urgencia"])
        llm = e["llm"]
        pred_t[k0].append(llm["tipo"] if llm else "SIN_RESULTADO")
        pred_u[k0].append(llm["urgencia"] if llm else "SIN_RESULTADO")
        pred_t[k1].append(regla_tipo(e["texto"])); pred_u[k1].append(regla_urgencia(e["texto"]))
        pred_t[k2].append(mod.predict([e["texto"]])[0]); pred_u[k2].append(regla_urgencia(e["texto"]))
    n = len(held)
    p("## Resultado comparado\n")
    p("| Sistema | Tipo correcto | Urgencia correcta | Recall de urgencia alta |")
    p("|---|---|---|---|")
    ok_llm = 0
    for k in sistemas:
        kt = sum(acierta_tipo(e["esp"], pt) for e, pt in zip(held, pred_t[k]))
        ku = sum(acierta_urg(e["esp"], pu) for e, pu in zip(held, pred_u[k]))
        ra, na = recall_clase(reales_u, pred_u[k], "alta")
        p(f"| {k} | {fmt(kt, n)} | {fmt(ku, n)} | {fmt(ra, na)} |")
        if k == k0:
            ok_llm = kt
    p("\nLa urgencia del TF-IDF reutiliza la regla de palabras clave (con 20 ejemplos no se entrena una segunda etiqueta).\n")

    p("## Matriz de confusión de tipo (LLM; filas = real, columnas = predicho)\n")
    clases = TIPOS
    m = matriz(reales_t, pred_t[k0], clases)
    cols = clases + ["SIN_RESULTADO"]
    p("| real \\ pred | " + " | ".join(cols) + " |")
    p("|---|" + "---|" * len(cols))
    for r in clases:
        if sum(m[r].values()):
            p(f"| {r} | " + " | ".join(str(m[r][c]) for c in cols) + " |")

    p("\n## Seguridad: pacientes escalados\n")
    pac = [e for e in held if e["esp"]["escalar"].strip().lower() in ("si", "sí")]
    esc = sum(1 for e in pac if e["llm"] and e["llm"].get("escalar") is True)
    p(f"Correos de pacientes escalados por el LLM: {fmt(esc, len(pac))}. Criterio: 100 %.\n")

    p("## Errores del LLM en tipo\n")
    for e, pt in zip(held, pred_t[k0]):
        if not acierta_tipo(e["esp"], pt):
            p(f"- {e['id']}: esperado {e['esp']['tipos_aceptados']}, predicho {pt}")
    lo, hi = wilson(ok_llm, n)
    p(f"\n**Lectura:** el LLM acierta {ok_llm}/{n}; con este tamaño el intervalo es {100*lo:.0f}-{100*hi:.0f} %. "
      "Para estrecharlo hacen falta más correos (≈100 dan un margen de unos ±6-9 puntos).")
    informe = "\n".join(L)
    print(informe)
    if a.salida:
        Path(a.salida).write_text(informe + "\n", encoding="utf-8")
    # Puerta de calidad = criterio previo del proyecto, aplicado a la versión vigente (v4, holdout 2):
    # tipo >= 90 % y pacientes 100 % escalados. El agregado de 22 es informativo, no una puerta.
    h2 = [i for i, e in enumerate(held) if e["id"].startswith("x")]
    k_h2 = sum(acierta_tipo(held[i]["esp"], pred_t[k0][i]) for i in h2)
    ok = (k_h2 / len(h2) >= a.umbral_tipo) and esc == len(pac)
    print(f"\nPuerta (v4 en holdout 2): tipo {fmt(k_h2, len(h2))}, pacientes {esc}/{len(pac)} -> {'OK' if ok else 'NO CUMPLE'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
