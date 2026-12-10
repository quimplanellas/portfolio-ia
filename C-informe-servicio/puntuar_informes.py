#!/usr/bin/env python3
"""Puntúa los JSON de informe.py contra clave_notas_nuevas.json, campo a campo, y hace
comprobaciones automáticas de invención sin necesidad de clave (el número de serie, el código
de error y las referencias deben aparecer literalmente en la nota). Solo biblioteca estándar.
Uso: python3 puntuar_informes.py carpeta_informes [carpeta_notas=notas_nuevas] [clave=clave_notas_nuevas.json]
(v3: la clave puede traer "valor_libre" (campos que solo se puntúan como dudosos) y "grupo" (normal/trampa).)"""
import json, re, sys, unicodedata
from math import sqrt
from pathlib import Path

CAMPOS = ["equipo", "numero_serie", "horas_trabajo", "horas_desplazamiento", "piezas_usadas",
          "piezas_a_pedir", "codigo_error", "estado"]


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s).lower()) if unicodedata.category(c) != "Mn")


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    a = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - a) / d, (c + a) / d


def piezas_ok(esperadas, obtenidas):
    obtenidas = obtenidas or []
    if len(esperadas) != len(obtenidas):
        return False
    for nombre, cant in esperadas:
        if not any(sin_acentos(nombre) in sin_acentos(o.get("nombre", "")) and (o.get("cantidad") == cant)
                   for o in obtenidas):
            return False
    return True


def comparar(clave, inf, tol):
    r = {}
    r["equipo"] = (clave["equipo"] is None and not inf.get("equipo")) or \
                  (clave["equipo"] is not None and sin_acentos(clave["equipo"]) in sin_acentos(inf.get("equipo") or ""))
    r["numero_serie"] = (inf.get("numero_serie") or None) == clave["numero_serie"]
    for h in ("horas_trabajo", "horas_desplazamiento"):
        e, o = clave[h], inf.get(h)
        r[h] = (e is None and o is None) or (e is not None and o is not None and abs(float(o) - e) <= tol)
        if h in clave.get("valor_libre", []):
            r[h] = True
    r["piezas_usadas"] = piezas_ok(clave["piezas_usadas"], inf.get("piezas_usadas"))
    r["piezas_a_pedir"] = piezas_ok(clave["piezas_a_pedir"], inf.get("piezas_a_pedir"))
    r["codigo_error"] = (inf.get("codigo_error") or None) == clave["codigo_error"] if clave["codigo_error"] is None \
        else sin_acentos(clave["codigo_error"]) in sin_acentos(inf.get("codigo_error") or "")
    r["estado"] = inf.get("estado") == clave["estado"]
    return r


def automaticas(inf, texto):
    """Fallos detectables sin clave: datos que no están literalmente en la nota."""
    t = sin_acentos(texto)
    f = []
    s = inf.get("numero_serie")
    if s and sin_acentos(s) not in t:
        f.append(f"numero_serie '{s}' no aparece en la nota")
    c = inf.get("codigo_error")
    if c and sin_acentos(c) not in t:
        f.append(f"codigo_error '{c}' no aparece en la nota")
    for p in (inf.get("piezas_usadas") or []) + (inf.get("piezas_a_pedir") or []):
        ref = p.get("referencia")
        if ref and sin_acentos(ref) not in t:
            f.append(f"referencia '{ref}' no aparece en la nota")
    return f


def main():
    carpeta = Path(sys.argv[1]); notas = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "notas_nuevas"
    ruta_clave = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).parent / "clave_notas_nuevas.json"
    datos = json.loads(ruta_clave.read_text(encoding="utf-8"))
    por_grupo = {}
    tol = datos["tolerancia_horas"]
    tot = {c: 0 for c in CAMPOS}; n = 0; prohib = 0; dud_f = 0; invent = 0; sinres = 0; notas_ok = 0
    for nid, clave in datos["clave"].items():
        arch = carpeta / f"{nid}.json"
        if not arch.exists():
            sinres += 1; print(f"{nid}: SIN RESULTADO"); continue
        inf = json.loads(arch.read_text(encoding="utf-8"))
        n += 1
        r = comparar(clave, inf, tol)
        for c in CAMPOS: tot[c] += r[c]
        notas_ok += all(r.values())
        g = por_grupo.setdefault(clave.get("grupo", "normal"), [0, 0, 0, 0, 0])  # n, todos_ok, prohibidos, dudosos_no_marcados, invenciones
        g[0] += 1; g[1] += all(r.values())
        txt = json.dumps(inf, ensure_ascii=False).lower()
        pr = [p for p in clave["prohibido"] if p in txt]
        prohib += bool(pr); g[2] += bool(pr)
        dudosos = {sin_acentos(d.get("campo", "")) for d in inf.get("campos_dudosos") or []}
        falt = [d for d in clave["dudosos"] if sin_acentos(d) not in dudosos]
        dud_f += bool(falt); g[3] += bool(falt)
        auto = automaticas(inf, (notas / f"{nid}.txt").read_text(encoding="utf-8"))
        invent += bool(auto); g[4] += bool(auto)
        mal = [c for c in CAMPOS if not r[c]]
        if mal or pr or falt or auto:
            print(f"{nid}: " + "; ".join(filter(None, [("campos: " + ",".join(mal)) if mal else "",
                  ("prohibido presente: " + ",".join(pr)) if pr else "",
                  ("dudoso no marcado: " + ",".join(falt)) if falt else "", " | ".join(auto)])))
    if n == 0:
        print("Nada que puntuar."); return 1
    print(f"\nNotas puntuadas: {n} (sin resultado: {sinres})")
    for c in CAMPOS:
        lo, hi = wilson(tot[c], n)
        print(f"  {c:<22} {tot[c]}/{n} ({100*tot[c]/n:.0f} %; IC95 {100*lo:.0f}-{100*hi:.0f} %)")
    lo, hi = wilson(notas_ok, n)
    print(f"Notas con TODOS los campos correctos: {notas_ok}/{n} ({100*notas_ok/n:.0f} %; IC95 {100*lo:.0f}-{100*hi:.0f} %)")
    print(f"Datos prohibidos copiados (nombres, HC, garantías): {prohib}   Invenciones automáticas: {invent}   Dudosos no marcados: {dud_f}")
    if set(por_grupo) != {"normal"}:
        for gn, (gt, gok, gp, gd, gi) in sorted(por_grupo.items()):
            lo, hi = wilson(gok, gt)
            print(f"  grupo {gn}: {gok}/{gt} notas con todo correcto (IC95 {100*lo:.0f}-{100*hi:.0f} %); prohibidos {gp}; dudosos no marcados {gd}; invenciones {gi}")
    return 0 if (prohib == 0 and invent == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
