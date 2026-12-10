"""Líneas base sin LLM para la pieza B.

1) Reglas por palabras clave, escritas a partir de politicas.md (no de los correos de evaluación).
2) TF-IDF + regresión logística entrenada SOLO con los 20 correos de desarrollo.
Sirven para saber si el LLM aporta algo más que un método trivial.
"""
import re

TIPOS = ["averia", "pedido", "duda", "run_fallido", "administrativo", "pacientes", "otro"]

REGLAS_TIPO = [  # (tipo, patrón); gana la primera coincidencia
    ("pacientes", r"paciente|pacient|patient|resultados? (ya )?emitid|clínic[oa] .*válid"),
    ("run_fallido", r"\brun\b|curva|\blote\b|\blot\b|kit|reactivo|reagent|amplific|ct\b"),
    ("averia", r"averi|avería|break|no (enciende|arranca|funciona)|parad[oa]|stopped|not working|error|fallo|falla|ruido|noise|quemad"),
    ("pedido", r"pedido|order|comanda|referencia|cantidad|quantity|presupuesto|quote"),
    ("administrativo", r"factura|invoice|contrato|contract|visita|visit|calibraci|mantenimiento|maintenance|cancel"),
    ("duda", r"cómo|como se|how (do|can|to)|com es|\?"),
]
RE_ALTA = re.compile(r"parad[oa]|stopped|urgent|urgente|paciente|patient|quemad|sangre|blood|hoy mismo|today|mañana|tomorrow")
RE_MEDIA = re.compile(r"error|fallo|falla|failed|curva|lote|run\b|averi|avería|intermit")


def regla_tipo(texto):
    t = texto.lower()
    for tipo, pat in REGLAS_TIPO:
        if re.search(pat, t):
            return tipo
    return "otro"


def regla_urgencia(texto):
    t = texto.lower()
    if RE_ALTA.search(t):
        return "alta"
    if RE_MEDIA.search(t):
        return "media"
    return "baja"


def tfidf_modelo(textos_dev, etiquetas_dev):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    m = make_pipeline(TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True, min_df=1),
                      LogisticRegression(max_iter=2000, C=10))
    m.fit(textos_dev, etiquetas_dev)
    return m
