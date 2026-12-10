# Informe de servicio a partir de notas de visita

Prototipo que convierte la nota informal de un técnico de servicio (dictada, con abreviaturas, en castellano o catalán) en un **informe estructurado** listo para revisar y pasar a un CRM de servicio. Es la pieza C del portfolio *"Copiloto del ciclo de servicio"*.

## El problema
Después de cada visita, el técnico rellena a mano el informe del CRM: equipo, síntoma, causa, acción, piezas, horas y seguimiento. Le quita tiempo de campo y la calidad varía. Las piezas que hay que pedir o los seguimientos se pierden en texto libre.

**Valor estimado (hipótesis):** ≈22.000 €/año para un equipo de 8 técnicos, por el tiempo de redacción ahorrado y menos informes incompletos. Pendiente de validar con datos reales.

## Qué hace
1. Lee cada nota de `notas/`.
2. Un modelo de lenguaje (Groq, `openai/gpt-oss-120b`) devuelve un JSON con un campo por apartado del CRM: equipo, nº de serie, síntoma, causa, acción, **piezas usadas** y **piezas a pedir**, horas, código de error, estado, seguimiento y **campos dudosos con su motivo**.
3. El script valida la estructura. Si la respuesta no es válida, reintenta una vez. Ante el límite de uso de la API (error 429), espera y reintenta.
4. Genera un informe legible en Markdown con un bloque final **"Revisar antes de guardar"**: el técnico ve en un segundo qué ha estimado o deducido el modelo.

El modelo **propone un borrador**; el técnico lo revisa y lo firma. No se guarda nada en el CRM sin revisión humana.

## Cómo se ha medido
Antes de ejecutar nada se fijaron las respuestas correctas de 8 notas de prueba y un criterio de aceptación: como mucho 1 fallo en los campos clave, 0 datos inventados, 0 nombres de personas y ninguna regresión entre versiones. Las notas incluyen trampas: horas que hay que calcular, datos que faltan, un nombre de persona, una pieza usada y otra a pedir en la misma visita, una nota en catalán y un código de error de **otro** equipo.

| Versión | Modelo | Resultado | Qué cambió |
| --- | --- | --- | --- |
| v1 | gpt-oss-20b | 4/5 · cumple justo | Primera versión, 5 notas |
| v2 | gpt-oss-20b | **5/8 · no cumple** | Piezas usadas / a pedir, dudosos con motivo, 3 notas más difíciles |
| v2 | gpt-oss-120b | **8/8 · cumple** | Mismo prompt, modelo más grande |
| v2.1 | gpt-oss-120b | **8/8 · cumple** | Acción siempre como texto, informe en Markdown con revisión |

Todas las versiones: 0 datos inventados y 0 nombres de personas copiados.

## Decisiones y aprendizajes
- **Medir antes de cambiar.** Con el modelo pequeño fallaban 3 notas. En lugar de reescribir el prompt, se probó el mismo prompt con un modelo más grande: los 3 fallos desaparecieron. Eran fallos de **capacidad del modelo** (traducir, separar "este equipo" de "otro equipo", convertir "hay que pedir X" en una pieza), no de instrucciones.
- **No enseñar para el examen.** Para que el modelo interpretara bien las expresiones coloquiales habría bastado con poner en el prompt las frases del propio test. No se hizo: el modelo aprobaría sin saber interpretar. Queda como limitación conocida.
- **El modelo no es determinista.** En dos ejecuciones iguales, unas horas estimadas pasaron de 1,5 a 2,0. En las dos salieron marcadas como dudosas. Por eso existe el bloque de revisión: el sistema no necesita que el modelo acierte siempre, sino que avise de lo que no es seguro.
- **Lo que se puede arreglar en código no se le pide al modelo.** Si la acción llega como lista, el script la une; no repite la llamada.

## Limitaciones
- Las 8 notas y sus respuestas correctas son **sintéticas**. El siguiente paso es probar con notas dictadas por técnicos reales.
- Las expresiones coloquiales a veces se copian en lugar de interpretarse, y el campo `equipo` a veces incluye la ubicación.
- La nota completa se envía a un proveedor externo (Groq). Para datos reales haría falta un contrato de encargo del tratamiento con datos en la UE, o un modelo local, y **quitar nombres y datos de pacientes antes de enviar la nota**.
- Tras ejecutar la prueba de trampa se sustituyó un teléfono de ejemplo en `notas_trampa/t01.txt` por uno ficticio (600 000 010); el dato no aparece en ninguna salida ni afecta a ningún resultado.

## Cómo ejecutarlo
Requisitos: Python 3, solo la biblioteca estándar, y una clave gratuita de Groq.

```bash
cp .env.example .env          # y escribe tu GROQ_API_KEY en .env (nunca se sube)
python3 informe.py                                   # 120b → informes_v21/
python3 informe.py --modelo openai/gpt-oss-20b --salida informes_prueba
python3 informe.py --solo-md --salida informes_v21   # regenera los .md sin llamar al modelo
```

## Estructura
- `informe.py`: versión actual (v2.1). `informe_v1.py`: primera versión, como referencia.
- `notas/`: 8 notas de visita sintéticas.
- `informes/` (v1), `informes_v2/` (20b), `informes_v2_120b/`, `informes_v21/` (actual, con `informes_md/`): resultados de cada versión, para poder compararlos.

## Siguientes pasos
1. Notas reales dictadas por técnicos (con su permiso y sin datos personales).
2. Medir con usuarios: tiempo por informe antes y después, y % de campos que corrige el técnico.
3. Integración con la API del CRM para crear el informe como **borrador**, nunca como definitivo.
