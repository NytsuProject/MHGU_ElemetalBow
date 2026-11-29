# Sensibilidad v2 — ambos arcos con la misma configuración

## Corrección de simetría

La sensibilidad anterior de C4 desactivaba el re-tipado en el elemental, pero reutilizaba un Raw calculado con el re-tipado activado. v2 reconstruye ambos builds para cada configuración con el mismo objeto de configuración: tipo y nivel de C4, secuencia, daño, coating y agotamiento se recalculan por los dos lados. El código no reemplaza funciones globales durante las configuraciones.

Cada configuración contiene 75 matchups por modalidad (15 perfiles × cinco pares monstruo/zona). El conjunto completo tiene 11 configuraciones × 75 × 2 modalidades = **1.650 comparaciones**. Los valores individuales, daños físicos/elementales/totales, resultado porcentual, coating, C3/C4 y ruta están en **audit_v03_v2/sensitivity_v2.json**.

## Barrido de un factor

Los promedios son el cambio porcentual de elemental frente a Raw, no el daño absoluto. Δ muestra el cambio respecto a v0.3 base, en puntos porcentuales. W/P/E son victorias/derrotas/empates del elemental en 75 matchups.

| Configuración | Modo A: media; Δ; W/P/E | Modo B: media; Δ; W/P/E |
|---|---:|---:|
| v0.3 base | −21,82%; 0; 18/57/0 | −28,84%; 0; 13/62/0 |
| Reducción Raw ×0,65 | −25,44%; −3,62; 15/60/0 | −31,91%; −3,07; 12/63/0 |
| Reducción Raw ×0,75 | −18,41%; +3,41; 21/54/0 | −25,67%; +3,17; 16/59/0 |
| Bandas elementales −0,10 | −24,03%; −2,21; 16/59/0 | −30,86%; −2,02; 12/63/0 |
| Bandas elementales +0,10 | −20,11%; +1,71; 20/54/1 | −27,20%; +1,64; 16/59/0 |
| Power Shot elemental ×1,00 | −23,50%; −1,68; 17/58/0 | −30,42%; −1,57; 12/63/0 |
| Power Shot elemental ×1,10 | −21,82%; 0; 18/57/0 | −28,84%; 0; 13/62/0 |
| Shot Up elemental ×1,00 | −22,69%; −0,87; 17/58/0 | −29,73%; −0,88; 12/63/0 |
| Shot Up elemental ×1,05 | −21,82%; 0; 18/57/0 | −28,84%; 0; 13/62/0 |
| Re-tipado C4 desactivado | −20,84%; +0,98; 18/57/0 | −27,18%; +1,66; 14/61/0 |
| Re-tipado C4 activado | −21,82%; 0; 18/57/0 | −28,84%; 0; 13/62/0 |

Las bonificaciones elementales de Power Shot y Shot Up son factores propuestos por el proyecto, no mecánicas originales confirmadas de MHGU. El ×0,70 Raw y los otros multiplicadores de v0.3 se mantuvieron; el análisis no instala un balance nuevo.

## Fixture numérica de la asimetría anterior

La auditoría reconstruyó para los mismos builds la comparación defectuosa (elemental C4 re-tipado OFF frente a Raw con C4 ON) y la contrastó con OFF/OFF:

| Modalidad | Media asimétrica anterior | Media simétrica OFF/OFF | Corrección | Matchups modificados |
|---|---:|---:|---:|---:|
| A | −25,59% | −20,84% | +4,75 puntos | 40/75 |
| B | −32,56% | −27,18% | +5,38 puntos | 25/75 |

Así, la asimetría hacía que la comparación pareciera más desfavorable al elemental. Con ambos lados bajo OFF, C4 por sí sola no cierra la brecha media. El fixture completo se incluye en fourthChargeAsymmetryAudit.matchups.

## Interpretación

Entre los factores de un paso, aumentar la reducción Raw a ×0,75 mueve más la media hacia elemental; reducirla a ×0,65 la mueve en sentido contrario. Los otros cambios de un paso tienen efectos menores en estas condiciones. Ningún cambio hace que todos los perfiles elementales superen Raw y esta prueba no está diseñada para buscar un porcentaje de victorias deseado.

Las medias de modo A/B se mantienen separadas porque la modalidad A tiene 0 parejas completas equivalentes y la modalidad B permite habilidades distintas. La corrección de simetría ya no reutiliza un Raw de otra configuración. Sigue habiendo incertidumbre de modelo sobre el consumo real de coating, multiplicadores exactos de Power Coating 1, truncamiento de Recomp y reglas reales de C4; ver **AUDITORIA_FINAL_V03.md**.

