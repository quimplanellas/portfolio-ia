#!/usr/bin/env python3
"""Comprueba que cada pregunta con 'ancla' tiene esa frase en la página citada del manual.
Uso: python3 verificar_clave.py carpeta_con_txt   (txt generados con: pdftotext -layout manual.pdf manual.txt)
Los manuales no están en el repositorio (copyright)."""
import json, re, sys
from pathlib import Path
MANUAL = {"eppendorf": "Centrifugation_Operating-manual_Centrifuge-5424-R.txt",
          "qubit": "MAN0017209-Qubit4Fluorometer-UG.txt",
          "nanodrop": "nanodrop-one-user-guide-EN-309102.txt",
          "cfx96": "10000070438.txt"}
base = Path(sys.argv[1])
ts = json.loads((Path(__file__).parent / "test_set_C.json").read_text(encoding="utf-8"))
norm = lambda s: re.sub(r"\s+", " ", s.lower().replace("–", "-").replace("-", "-"))
fallos = 0
for q in ts["preguntas"]:
    if not q["ancla"]:
        continue
    pag = q["pagina"] + ts["desfase_pagina_pdf_menos_impresa"][q["equipo"]]
    paginas = (base / MANUAL[q["equipo"]]).read_text(errors="ignore").split("\f")
    ok = norm(q["ancla"]) in norm(paginas[pag - 1])
    print(f"{q['id']} {q['equipo']} p{q['pagina']}: {'OK' if ok else 'NO ENCONTRADA'}")
    fallos += not ok
sys.exit(1 if fallos else 0)
