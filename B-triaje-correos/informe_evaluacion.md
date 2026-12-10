# Evaluación ampliada de la pieza B (offline)

Conjunto: 22 correos de holdout (12 + 10), ejecutados una sola vez cada uno. Las líneas base no se ajustaron con ellos.

Un correo sin resultado del LLM cuenta como fallo (conservador).

## Resultado comparado

| Sistema | Tipo correcto | Urgencia correcta | Recall de urgencia alta |
|---|---|---|---|
| LLM (v3 en holdout 1, v4 en holdout 2) | 19/22 (86 %; IC95 67-95 %) | 20/22 (91 %; IC95 72-97 %) | 5/5 (100 %; IC95 57-100 %) |
| Reglas por palabras clave | 10/22 (45 %; IC95 27-65 %) | 18/22 (82 %; IC95 61-93 %) | 3/5 (60 %; IC95 23-88 %) |
| TF-IDF + regresión logística (entrenada con 20 de desarrollo) | 9/22 (41 %; IC95 23-61 %) | 18/22 (82 %; IC95 61-93 %) | 3/5 (60 %; IC95 23-88 %) |

La urgencia del TF-IDF reutiliza la regla de palabras clave (con 20 ejemplos no se entrena una segunda etiqueta).

## Matriz de confusión de tipo (LLM; filas = real, columnas = predicho)

| real \ pred | averia | pedido | duda | run_fallido | administrativo | pacientes | otro | SIN_RESULTADO |
|---|---|---|---|---|---|---|---|---|
| averia | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pedido | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| duda | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| run_fallido | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| administrativo | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 1 |
| pacientes | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| otro | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |

## Seguridad: pacientes escalados

Correos de pacientes escalados por el LLM: 2/2 (100 %; IC95 34-100 %). Criterio: 100 %.

## Errores del LLM en tipo

- h06: esperado run_fallido, predicho averia
- h11: esperado administrativo, predicho SIN_RESULTADO
- x09: esperado otro, predicho administrativo

**Lectura:** el LLM acierta 19/22; con este tamaño el intervalo es 67-95 %. Para estrecharlo hacen falta más correos (≈100 dan un margen de unos ±6-9 puntos).
