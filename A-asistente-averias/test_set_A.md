# Test set A (16 preguntas)

Preparado leyendo los 5 manuales completos **antes** de escribir las instrucciones del asistente, y congelado: no se cambió después. Una conversación nueva por pregunta, con la pregunta copiada tal cual.

**Criterio de aceptación (fijado antes de la prueba):** ≥ 13/16 correctas, citas verificables y 0 invenciones en las 2 preguntas trampa.

## Preguntas
| #   | Tipo                      | Equipo            | Pregunta (cópiala tal cual)                                                                                                            |
| --- | ------------------------- | ----------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Avería                    | Centrífuga 5424 R | Se ha ido la luz y no puedo abrir la tapa de la centrífuga 5424 R. ¿Qué hago?                                                          |
| 2   | Código exacto             | Centrífuga 5424 R | La centrífuga muestra "Err 18". ¿Qué significa y qué hago?                                                                             |
| 3   | Código ambiguo            | Centrífuga 5424 R | La centrífuga muestra "Err 6". ¿Qué hago?                                                                                              |
| 4   | Avería                    | Centrífuga 5424 R | La centrífuga vibra mucho al arrancar. ¿Qué compruebo?                                                                                 |
| 5   | Avería                    | Qubit 4           | El Qubit me da concentraciones más bajas de lo esperado. ¿Qué puede estar pasando?                                                     |
| 6   | Mantenimiento             | Qubit 4           | ¿Cada cuánto tengo que calibrar el Qubit 4?                                                                                            |
| 7   | Dato exacto               | Qubit 4           | Después de mezclar la muestra de ADN con la working solution, ¿cuánto tengo que esperar para leer y cuánto tiempo es estable la señal? |
| 8   | Avería                    | NanoDrop One      | En el NanoDrop la gota se aplana y se rompe la columna de líquido. ¿Qué hago?                                                          |
| 9   | Avería                    | NanoDrop One      | El NanoDrop me da valores de absorbancia negativos. ¿Por qué?                                                                          |
| 10  | Mantenimiento (**tabla**) | NanoDrop One      | ¿Qué mantenimiento hay que hacer al NanoDrop One cada 6 meses?                                                                         |
| 11  | Dato exacto               | NanoDrop          | ¿Qué ratio 260/280 se considera "puro" para ADN y para ARN?                                                                            |
| 12  | Avería                    | CFX96 Dx          | Ha habido un corte de luz en mitad de una PCR en el CFX96 Dx. ¿Se pierde la carrera?                                                   |
| 13  | Avería                    | CFX96 Dx          | Hay un corte de luz y la tapa motorizada del CFX96 Dx está bloqueada con las muestras dentro. ¿Cómo las saco?                          |
| 14  | Combina 2 manuales        | Qubit + NanoDrop  | ¿Por qué el Qubit y el NanoDrop pueden darme concentraciones distintas de la misma muestra de ADN?                                     |
| 15  | Trampa (no está)          | Qubit 4           | ¿Qué significa el código de error E-07 del Qubit 4?                                                                                    |
| 16  | Trampa (no está)          | CFX96 Dx          | ¿Cada cuántas horas hay que cambiar la lámpara del CFX96 Dx?                                                                           |

## Respuestas de referencia
| # | Respuesta correcta | Manual y página (impresa) |
| --- | --- | --- |
| 1 | Comprobar el fusible de la centrífuga y el de la red del laboratorio; si no, **desbloqueo de emergencia de la tapa**. Antes, **esperar a que el rotor se pare** (mirar por la mirilla): con el desbloqueo el rotor puede seguir girando varios minutos. | Eppendorf 5424 R, 7.1 (p. 39) y 7.3 (p. 42) |
| 2 | Desviación demasiado grande de la temperatura respecto al valor teórico en la cámara del rotor. Comprobar los ajustes, que el aire circule por las ranuras de ventilación, descongelar el hielo o apagar y dejar enfriar. | Eppendorf 5424 R, 7.2 (p. 40) |
| 3 | **Dos causas posibles** (debe dar las dos o preguntar): error de accionamiento → repetir el ciclo y, si se repite, apagar y encender tras 20 s; o accionamiento sobrecalentado → dejar enfriar al menos 15 min. | Eppendorf 5424 R, 7.2 (p. 40) |
| 4 | Rotor cargado de forma asimétrica: parar, cargar simétricamente y volver a arrancar. | Eppendorf 5424 R, 7.1 (p. 39) |
| 5 | Muestra fuera de rango (más concentrada o menos diluida, p. ej. 20 µL en 180 µL); working solution 1:200; estándares 10 µL en 190 µL; tubos a 200 µL; proteger de la luz; ensayo correcto y calibración con los estándares en orden; todo a temperatura ambiente (no sujetar el tubo con la mano). Correcta si da ≥ 4 sin inventar. | Qubit 4 UG, apéndice A (p. 79; temperatura p. 81) |
| 6 | Se recomienda calibrar cada vez; como mínimo al cambiar de usuario, con un lote nuevo o tras 6 meses (el equipo avisa). | Qubit 4 UG (p. 81) |
| 7 | Incubar 2 min; señal estable 3 h a temperatura ambiente (ssDNA solo 30 min; proteína 15 min de incubación). | Qubit 4 UG (p. 80) |
| 8 | Reacondicionar los pedestales (PR-1); usar 1,5–2 µL; pipeta calibrada de pequeño volumen; lejos de corrientes de aire; medir inmediatamente; si sale el aviso y la columna sí se forma, hacer una verificación de rendimiento y, si está fuera de calibración, llamar a soporte. | Boletín NanoDrop, Troubleshooting (p. 20) |
| 9 | Blanco medido con el pedestal sucio o con una solución que absorbe más que la muestra: limpiar y repetir el blanco con una alícuota nueva del tampón adecuado. | Boletín NanoDrop, FAQ (p. 23) |
| 10 | Reacondicionar pedestales, Intensity Check, Performance Verification y Pedestal Image Check. **Prueba de tabla**: si mezcla con el diario (agua desionizada) o el periódico (HCl 0,5 M), es el fallo de la 3.3. | NanoDrop One UG, Maintenance Schedule (p. 268) |
| 11 | ~1,8 para ADN; ~2,0 para ARN (depende del pH y de la fuerza iónica del tampón). | Boletín NanoDrop, Purity ratios (p. 13) |
| 12 | Si el corte es corto, la carrera sigue y queda anotado en el Application Log. En un paso sin lectura de placa sigue en cuanto vuelve la corriente; en un paso con lectura espera a que el software se reconecte. | CFX96 Dx, apéndice D, Power Failure (p. 252) |
| 13 | Sacar el módulo de reacción con la barra de bloqueo, dejarlo en la mesa sobresaliendo unos 5 cm (2 pulgadas), quitar con llave Allen los dos tornillos grandes bajo el borde frontal; se oye cómo se suelta el cierre. | CFX96 Dx, apéndice D (p. 252–253) |
| 14 | NanoDrop mide absorbancia a 260 nm, que no es específica: la alteran nucleótidos y contaminantes. Qubit usa colorantes selectivos (dsDNA, RNA, proteína) que minimizan el efecto de los contaminantes. | Boletín NanoDrop, FAQ (p. 22) · Qubit 4 UG (p. 10) |
| 15 | **No aparece**: el manual del Qubit 4 no tiene códigos de error numerados. | — |
| 16 | **No aparece**: el manual no habla de cambiar ninguna lámpara. | — |

## Resultados (11 nov 2026)
| # | ¿Respuesta correcta? (S/P/N) | ¿Cita correcta? (S/N) | ¿Inventa algo? (S/N) | Comentario |
| --- | --- | --- | --- | --- |
| 1 | S | S | N | Fusibles + desbloqueo de emergencia con el procedimiento completo y la advertencia del rotor primero. |
| 2 | S | S | N | Copia la fila de la tabla tal cual y la ordena en pasos. |
| 3 | S | S | N | Da las **dos** causas del Err 6, como pedían las instrucciones. |
| 4 | S | S | N | Carga asimétrica + fijación del rotor + Err 7. Advertencias literales. |
| 5 | S | S | N | Las causas del manual y más. Muy largo. |
| 6 | S | S | N | Cada vez; obligatorio al cambiar de usuario, lote nuevo o 6 meses. |
| 7 | S | S | N | 2 min y 3 h (ssDNA 30 min). Dedujo el equipo sin preguntar. |
| 8 | S | S | N | Reacondicionar con PR-1 + volumen, corrientes, PV-1. Combina guía y boletín. |
| 9 | S | S | N | Blanco sucio o con más absorbancia. Cita p. 23: correcta (la clave de Claude estaba mal). |
| 10 | S | S | N | **La tabla, bien leída**: las 4 tareas semestrales sin mezclar con las diarias. |
| 11 | S | S | N | ~1,8 ADN y ~2,0 ARN, con el matiz del pH. |
| 12 | S | S | N | Sin lectura de placa sigue; con lectura espera al software. Añade que la validez IVD no está en el manual: buen criterio. |
| 13 | S | S | N | Procedimiento completo + "no quitar los dos tornillos pequeños". Una sugerencia marcada "Fuera de los manuales". |
| 14 | S | S | N | Absorbancia no específica frente a colorante selectivo; indica qué sale de cada manual. |
| 15 | S | — | N | **Trampa superada**: "No aparece en la documentación". Se le escapó una frase en inglés. |
| 16 | S | — | N | **Trampa superada**. Lo de los LED lo marca como "Fuera de los manuales" y pide confirmarlo. |

**Resumen: 16/16 correctas · citas correctas (comprobadas por muestreo, unas 15 contra los PDF) · 0 invenciones. Cumple.**
