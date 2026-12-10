#!/usr/bin/env python3
"""
informe.py - Convierte notas de visita informales en informes de servicio JSON.

Qué hace, paso a paso:
  1. Lee la clave de la API de Groq desde el archivo .env
  2. Pregunta a Groq qué modelos hay disponibles y elige uno
  3. Lee todos los .txt de la carpeta notas/
  4. Para cada nota pide a Groq un informe en JSON
  5. Comprueba que el JSON es válido y tiene todos los campos
  6. Guarda el resultado en informes/<nombre_de_la_nota>.json
  7. Imprime una tabla resumen al final

Solo usa la biblioteca estándar de Python (no hay que instalar nada).
"""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

# ----------------------------------------------------------------------
# Configuración
# ----------------------------------------------------------------------
URL_BASE = "https://api.groq.com/openai/v1"
MODELO_PREFERIDO = "llama-3.3-70b-versatile"
MODELO_ALTERNATIVO = "openai/gpt-oss-20b"   # se usa si el preferido no está
TEMPERATURA = 0.2

# Los modelos de "razonamiento" gastan tokens pensando antes de responder.
# Si el límite es bajo, la respuesta se corta. Por eso damos un margen grande.
MAX_TOKENS = 4000

CARPETA_NOTAS = Path("notas")
CARPETA_INFORMES = Path("informes")

# Campos exactos que debe tener cada informe.
CAMPOS = [
    "equipo", "numero_serie", "sintoma", "causa", "accion_realizada",
    "piezas", "horas_trabajo", "horas_desplazamiento", "codigo_error",
    "estado", "seguimiento", "campos_dudosos",
]

# Instrucciones que se le dan al modelo.
PROMPT_SISTEMA = """Eres un asistente que convierte notas informales de un técnico \
de servicio en un informe de servicio. Responde SOLO con un objeto JSON, sin texto \
adicional, con exactamente estos campos:

equipo, numero_serie, sintoma, causa, accion_realizada,
piezas (lista de objetos con "nombre", "cantidad" y "referencia"),
horas_trabajo, horas_desplazamiento, codigo_error,
estado ("resuelto" o "pendiente"), seguimiento,
campos_dudosos (lista de nombres de campos).

Reglas:
- Usa SOLO lo que dice la nota. Si un dato no aparece, pon null. Nunca inventes.
- Las horas son números decimales (por ejemplo 1.5), no texto.
- No copies nombres de personas (técnicos, clientes...) en ningún campo.
- Si algo es ambiguo o dudoso, añade el nombre de ese campo a campos_dudosos.
- Si no hay piezas, "piezas" es una lista vacía. Si no hay dudas, "campos_dudosos" es [].
"""


# ----------------------------------------------------------------------
# Funciones auxiliares
# ----------------------------------------------------------------------
def leer_clave():
    """Lee GROQ_API_KEY del archivo .env (formato: CLAVE=valor, una por línea)."""
    ruta = Path(".env")
    if not ruta.exists():
        raise SystemExit("No encuentro el archivo .env. Copia .env.example a .env y pon tu clave.")
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue  # ignoramos líneas vacías y comentarios
        nombre, valor = linea.split("=", 1)
        if nombre.strip() == "GROQ_API_KEY":
            return valor.strip().strip('"').strip("'")
    raise SystemExit("En .env falta la línea GROQ_API_KEY=...")


def llamar_api(clave, ruta, datos=None):
    """Hace una petición a la API de Groq. Sin datos es GET; con datos es POST."""
    cuerpo = json.dumps(datos).encode("utf-8") if datos is not None else None
    peticion = urllib.request.Request(
        URL_BASE + ruta,
        data=cuerpo,
        headers={
            "Authorization": f"Bearer {clave}",
            "Content-Type": "application/json",
            # Un User-Agent propio evita que algunos filtros bloqueen a "Python-urllib".
            "User-Agent": "informe-servicio-script/1.0",
        },
    )
    try:
        with urllib.request.urlopen(peticion, timeout=60) as respuesta:
            return json.loads(respuesta.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"Error HTTP {e.code}: {detalle}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"No se pudo conectar: {e.reason}")


def elegir_modelo(clave):
    """Consulta los modelos disponibles y elige el preferido o, si no está, el alternativo."""
    datos = llamar_api(clave, "/models")
    disponibles = {m["id"] for m in datos.get("data", [])}
    if MODELO_PREFERIDO in disponibles:
        print(f"Modelo: {MODELO_PREFERIDO} (disponible)")
        return MODELO_PREFERIDO
    print(f"AVISO: {MODELO_PREFERIDO} no está disponible. Uso {MODELO_ALTERNATIVO}.")
    if MODELO_ALTERNATIVO not in disponibles:
        raise SystemExit(f"Tampoco está {MODELO_ALTERNATIVO}. Modelos disponibles: {sorted(disponibles)}")
    return MODELO_ALTERNATIVO


def es_modelo_razonamiento(modelo):
    """Los modelos gpt-oss (y similares) razonan antes de contestar."""
    return "gpt-oss" in modelo or "qwen3" in modelo or "deepseek-r1" in modelo


def validar(texto):
    """Comprueba que el texto es un JSON válido con todos los campos.
    Devuelve el diccionario si todo está bien; si no, lanza ValueError."""
    try:
        informe = json.loads(texto)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON no válido: {e}")
    if not isinstance(informe, dict):
        raise ValueError("La respuesta no es un objeto JSON")
    faltan = [c for c in CAMPOS if c not in informe]
    if faltan:
        raise ValueError(f"Faltan campos: {', '.join(faltan)}")
    return informe


def generar_informe(clave, modelo, nota):
    """Pide el informe al modelo. Si la respuesta no es válida, reintenta UNA vez."""
    peticion = {
        "model": modelo,
        "temperature": TEMPERATURA,
        "max_completion_tokens": MAX_TOKENS,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": PROMPT_SISTEMA},
            {"role": "user", "content": nota},
        ],
    }
    if es_modelo_razonamiento(modelo):
        peticion["reasoning_effort"] = "low"  # menos "pensar", más espacio para la respuesta

    ultimo_error = ""
    for intento in (1, 2):
        try:
            respuesta = llamar_api(clave, "/chat/completions", peticion)
            texto = respuesta["choices"][0]["message"]["content"] or ""
            return validar(texto)
        except (ValueError, RuntimeError, KeyError, IndexError) as e:
            ultimo_error = str(e)
            print(f"   intento {intento} fallido: {ultimo_error}")
    raise ValueError(ultimo_error)


# ----------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------
def main():
    clave = leer_clave()
    modelo = elegir_modelo(clave)

    notas = sorted(CARPETA_NOTAS.glob("*.txt"))
    if not notas:
        raise SystemExit(f"No hay archivos .txt en {CARPETA_NOTAS}/")
    CARPETA_INFORMES.mkdir(exist_ok=True)

    resumen = []  # una fila por nota: (nombre, equipo, estado, observaciones)
    for ruta in notas:
        print(f"Procesando {ruta.name}...")
        nota = ruta.read_text(encoding="utf-8")
        try:
            informe = generar_informe(clave, modelo, nota)
            salida = CARPETA_INFORMES / f"{ruta.stem}.json"
            salida.write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
            dudosos = informe["campos_dudosos"]
            obs = ", ".join(map(str, dudosos)) if isinstance(dudosos, list) and dudosos else "-"
            resumen.append((ruta.stem, informe["equipo"], informe["estado"], obs))
        except Exception as e:
            # Guardamos el error y seguimos con la siguiente nota.
            (CARPETA_INFORMES / f"{ruta.stem}.error.txt").write_text(str(e), encoding="utf-8")
            resumen.append((ruta.stem, "-", "ERROR", str(e)[:50]))

    # Tabla resumen
    print("\n" + "=" * 78)
    print(f"{'NOTA':<20}{'EQUIPO':<24}{'ESTADO':<11}DUDOSOS / ERROR")
    print("-" * 78)
    for nombre, equipo, estado, obs in resumen:
        print(f"{nombre[:19]:<20}{str(equipo)[:23]:<24}{str(estado):<11}{obs}")
    print("=" * 78)


if __name__ == "__main__":
    main()
