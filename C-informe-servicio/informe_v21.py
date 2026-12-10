#!/usr/bin/env python3
"""
informe.py (v2.1) - Convierte notas de visita informales en informes de servicio JSON.

Qué hace, paso a paso:
  1. Lee la clave de la API de Groq desde el archivo .env
  2. Usa el modelo openai/gpt-oss-20b en Groq
  3. Lee todos los .txt de la carpeta notas/
  4. Para cada nota pide a Groq un informe en JSON
  5. Comprueba que el JSON es válido y tiene todos los campos
  6. Guarda el resultado en <salida>/<nombre_de_la_nota>.json (--salida, por defecto informes_v21)
  7. Genera un informe legible en <salida>/informes_md/<nota>.md
  8. Imprime una tabla resumen al final

Solo usa la biblioteca estándar de Python (no hay que instalar nada).
"""

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

# ----------------------------------------------------------------------
# Configuración
# ----------------------------------------------------------------------
URL_BASE = "https://api.groq.com/openai/v1"
MODELO = "openai/gpt-oss-120b"
TEMPERATURA = 0.2

# Los modelos de "razonamiento" gastan tokens pensando antes de responder.
# Si el límite es bajo, la respuesta se corta. Por eso damos un margen grande.
MAX_TOKENS = 4000

CARPETA_NOTAS = Path("notas")
CARPETA_INFORMES = Path("informes_v21")

# Campos exactos que debe tener cada informe.
CAMPOS = [
    "equipo", "numero_serie", "sintoma", "causa", "accion_realizada",
    "piezas_usadas", "piezas_a_pedir", "horas_trabajo", "horas_desplazamiento", "codigo_error",
    "estado", "seguimiento", "campos_dudosos",
]

# Instrucciones que se le dan al modelo.
PROMPT_SISTEMA = """Eres un asistente que convierte notas informales de un técnico \
de servicio (escritas en castellano o en catalán) en un informe de servicio. Responde \
SOLO con un objeto JSON, sin texto adicional, con exactamente estos campos:

equipo, numero_serie, sintoma, causa, accion_realizada,
piezas_usadas (lista de objetos con "nombre", "cantidad" y "referencia"),
piezas_a_pedir (lista de objetos con "nombre", "cantidad" y "referencia"),
horas_trabajo, horas_desplazamiento, codigo_error,
estado ("resuelto" o "pendiente"), seguimiento,
campos_dudosos (lista de objetos con "campo" y "motivo").

Reglas generales:
- Usa SOLO lo que dice la nota. Si un dato no aparece, pon null. Nunca inventes.
- Escribe SIEMPRE el informe en castellano, aunque la nota esté en catalán.
- No copies nombres de personas (técnicos, clientes...) en ningún campo.
- Las expresiones coloquiales (en castellano o en catalán) interprétalas por su \
significado, no al pie de la letra (por ejemplo, "cada dos por tres" = con mucha \
frecuencia). Si no estás seguro de la interpretación, marca el campo como dudoso.

Piezas:
- piezas_usadas: piezas o consumibles que el técnico ha puesto o gastado en esta visita.
- piezas_a_pedir: piezas que el técnico tiene que pedir para una intervención futura.
- Cada pieza tiene "nombre", "cantidad" y "referencia" (null si no aparece).
- Lo que tenga que comprar el cliente NO va en ninguna lista: va en seguimiento.
- Si no hay piezas, la lista correspondiente es [].

Campos:
- accion_realizada: texto (no una lista) con todo lo que el técnico probó e hizo, en \
orden y en frases cortas separadas por "; "; no solo el resultado final.
- horas_trabajo y horas_desplazamiento: números decimales (por ejemplo 1.5), no texto. \
Si la nota da hora de inicio y de fin exactas, calcula la diferencia. Si son \
aproximadas ("y pico", "sobre las"...), da tu mejor estimación y márcala como dudosa.
- codigo_error: solo códigos de error del equipo de esta visita (tipo "Err 18"). Los \
mensajes de texto van en sintoma. Si la nota menciona un código de otro equipo, no lo \
pongas aquí. Si no hay código, null.
- estado: "pendiente" si el equipo no funciona o queda una intervención técnica por \
hacer. Si solo falta una llamada o una decisión del cliente, es "resuelto" y lo \
explicas en seguimiento.

campos_dudosos:
- Cada elemento es {"campo": "<nombre del campo>", "motivo": "<por qué es dudoso>"}.
- Es dudoso un valor que has estimado o deducido, o cuando la nota admite dos lecturas.
- Un cálculo exacto NO es dudoso.
- Un dato que no aparece va a null y NO se marca como dudoso.
- Si no hay dudas, campos_dudosos es [].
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


def llamar_api_con_espera(clave, ruta, datos=None):
    """Como llamar_api, pero ante un error 429 espera y reintenta hasta 3 veces.
    Espera lo que diga el mensaje ("try again in X s"); si no lo dice, 20 s."""
    for reintento in range(4):  # 1 intento inicial + 3 reintentos
        try:
            return llamar_api(clave, ruta, datos)
        except RuntimeError as e:
            mensaje = str(e)
            if "429" not in mensaje or reintento == 3:
                raise
            m = re.search(r"try again in ([\d.]+)\s*s", mensaje)
            espera = float(m.group(1)) if m else 20
            print(f"   429: espero {espera:.1f} s (reintento {reintento + 1}/3)")
            time.sleep(espera)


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
    if isinstance(informe["accion_realizada"], list):
        informe["accion_realizada"] = "; ".join(str(x) for x in informe["accion_realizada"])
    for lista in ("piezas_usadas", "piezas_a_pedir"):
        if not isinstance(informe[lista], list):
            raise ValueError(f"{lista} debe ser una lista")
        for pieza in informe[lista]:
            if not isinstance(pieza, dict) or not {"nombre", "cantidad", "referencia"} <= pieza.keys():
                raise ValueError(f"{lista}: cada pieza necesita nombre, cantidad y referencia")
    if not isinstance(informe["campos_dudosos"], list):
        raise ValueError("campos_dudosos debe ser una lista")
    for d in informe["campos_dudosos"]:
        if not isinstance(d, dict) or not {"campo", "motivo"} <= d.keys():
            raise ValueError('campos_dudosos: cada elemento necesita "campo" y "motivo"')
    return informe


def _celda(valor):
    """Valor para una celda de tabla Markdown: null -> '—' y sin barras verticales."""
    return "—" if valor is None else str(valor).replace("|", "/").replace("\n", " ")


def _tabla_piezas(piezas):
    if not piezas:
        return "_Ninguna._"
    filas = ["| Pieza | Cantidad | Referencia |", "|---|---|---|"]
    for pz in piezas:
        filas.append(f"| {_celda(pz.get('nombre'))} | {_celda(pz.get('cantidad'))} | {_celda(pz.get('referencia'))} |")
    return "\n".join(filas)


def generar_md(ruta_json, carpeta_md):
    """Lee un informe JSON ya guardado y escribe su versión legible en .md.
    No llama al modelo."""
    informe = json.loads(Path(ruta_json).read_text(encoding="utf-8"))
    dudosos = informe.get("campos_dudosos") or []
    if dudosos:
        revisar = "\n".join(f"- **{_celda(d.get('campo'))}**: {_celda(d.get('motivo'))}" for d in dudosos)
    else:
        revisar = "Nada que revisar."
    texto = f"""# Informe de servicio: {Path(ruta_json).stem}

- **Equipo:** {_celda(informe.get('equipo'))}
- **Nº de serie:** {_celda(informe.get('numero_serie'))}
- **Código de error:** {_celda(informe.get('codigo_error'))}
- **Estado:** {_celda(informe.get('estado'))}

## Síntoma
{_celda(informe.get('sintoma'))}

## Causa
{_celda(informe.get('causa'))}

## Acción realizada
{_celda(informe.get('accion_realizada'))}

## Piezas usadas
{_tabla_piezas(informe.get('piezas_usadas'))}

## Piezas a pedir
{_tabla_piezas(informe.get('piezas_a_pedir'))}

## Horas
- **Trabajo:** {_celda(informe.get('horas_trabajo'))}
- **Desplazamiento:** {_celda(informe.get('horas_desplazamiento'))}

## Seguimiento
{_celda(informe.get('seguimiento'))}

## Revisar antes de guardar
{revisar}
"""
    carpeta_md = Path(carpeta_md)
    carpeta_md.mkdir(parents=True, exist_ok=True)
    salida = carpeta_md / f"{Path(ruta_json).stem}.md"
    salida.write_text(texto, encoding="utf-8")
    return salida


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
            respuesta = llamar_api_con_espera(clave, "/chat/completions", peticion)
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
    parser = argparse.ArgumentParser(description="Genera informes de servicio a partir de notas.")
    parser.add_argument("--modelo", default=MODELO, help=f"modelo de Groq (por defecto {MODELO})")
    parser.add_argument("--salida", default=str(CARPETA_INFORMES),
                        help=f"carpeta de salida (por defecto {CARPETA_INFORMES})")
    parser.add_argument("--notas", default=str(CARPETA_NOTAS),
                        help=f"carpeta de entrada con los .txt (por defecto {CARPETA_NOTAS})")
    parser.add_argument("--solo-md", action="store_true",
                        help="no llama al modelo: regenera los .md a partir de los JSON de --salida")
    args = parser.parse_args()
    carpeta_informes = Path(args.salida)
    carpeta_md = carpeta_informes / "informes_md"

    if args.solo_md:
        jsons = sorted(carpeta_informes.glob("*.json"))
        if not jsons:
            raise SystemExit(f"No hay archivos .json en {carpeta_informes}/")
        for ruta in jsons:
            print(f"Escrito {generar_md(ruta, carpeta_md)}")
        return

    clave = leer_clave()
    modelo = args.modelo
    print(f"Modelo: {modelo}")

    carpeta_notas = Path(args.notas)
    notas = sorted(carpeta_notas.glob("*.txt"))
    if not notas:
        raise SystemExit(f"No hay archivos .txt en {carpeta_notas}/")
    carpeta_informes.mkdir(exist_ok=True)

    resumen = []  # una fila por nota
    for n, ruta in enumerate(notas):
        if n > 0:
            time.sleep(3)  # pausa entre notas
        print(f"Procesando {ruta.name}...")
        nota = ruta.read_text(encoding="utf-8")
        try:
            informe = generar_informe(clave, modelo, nota)
            salida = carpeta_informes / f"{ruta.stem}.json"
            salida.write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
            generar_md(salida, carpeta_md)
            resumen.append((
                ruta.stem, informe["equipo"], informe["codigo_error"],
                len(informe["piezas_usadas"]), len(informe["piezas_a_pedir"]),
                informe["horas_trabajo"], informe["estado"], len(informe["campos_dudosos"]),
            ))
        except Exception as e:
            # Guardamos el error y seguimos con la siguiente nota.
            (carpeta_informes / f"{ruta.stem}.error.txt").write_text(str(e), encoding="utf-8")
            resumen.append((ruta.stem, "-", "-", "-", "-", "-", "ERROR", "-"))

    # Tabla resumen
    print("\n" + "=" * 112)
    print(f"{'NOTA':<18}{'EQUIPO':<24}{'COD_ERROR':<12}{'USADAS':<8}{'A PEDIR':<9}"
          f"{'HORAS':<8}{'ESTADO':<11}DUDOSOS")
    print("-" * 112)
    for nombre, equipo, cod, usadas, pedir, horas, estado, dud in resumen:
        print(f"{nombre[:17]:<18}{str(equipo)[:23]:<24}{str(cod)[:11]:<12}{str(usadas):<8}"
              f"{str(pedir):<9}{str(horas):<8}{str(estado):<11}{dud}")
    print("=" * 112)


if __name__ == "__main__":
    main()
