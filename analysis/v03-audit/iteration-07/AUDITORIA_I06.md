# Auditoría rápida de I06 — Iteración 07

## Alcance

I07 parte de `iteration-06-recomp-validation` en `5a98c39cb41c08980317a3d54589da1ad7b83ebd` y trabaja en `iteration-07-simulacion-balance`. El árbol de entrada estaba limpio. No se modifican `main`, I03–I06, MHGU Recomp ni las bases locales.

## Comprobaciones

- `audit_iteration_05_i06.py --check`: auditoría I05 conforme.
- `generate_i06_templates.py --check`: 18 artefactos I06 reproducibles.
- Pruebas I06: 10/10; regresión I05: 22/22.
- I06 conserva 55 casos Recomp `not_tested`, 29 comparaciones por categoría sin ejecutar, 0/29 builds equivalentes y 0 recetas MHGU verificadas.
- La rama publicada I06 y el HEAD local coincidían en `5a98c39`.

## Reutilización

Se reutilizan las 29 parejas guardadas, las 735 curvas, la matriz de 60 celdas, los parámetros etapa/familia, el split I05, la población I04, las hitzones canónicas y el modelo v5. No se repite la reconstrucción ni la calibración exhaustiva I05.

## Discrepancias registradas

1. `CONTINUIDAD_EJECUCION.md` de I06 dice que no se había hecho commit/push de I06. Ese texto es histórico: la publicación autorizada posteriormente produjo el commit `5a98c39`.
2. I06 recomienda no abrir otra ronda de balance hasta obtener evidencia Recomp. La orden explícita de I07 autoriza una simulación exploratoria, no revierte ese bloqueo de implementación ni valida el modelo.
3. El modelo v5 vigente tiene SHA-256 `1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66`, coincidente con la predeclaración I06. El hash histórico `375df83f...` incrustado en I05 no coincide con el archivo vigente.
4. `PARAMETROS_ETAPA_FAMILIA.json` tiene SHA-256 actual `83d1d40554ce967cdc8efa868e46f61ba433871da1c0eeddd7430aae7ec9f20c`. I07 registra este valor real en lugar de asumir el hash histórico del documento.

## Decisión de alcance

La ausencia de mediciones Recomp, builds equivalentes demostradas y progresión verificada impide aprobar o implementar el balance. I07 solo compara candidatos dentro del mismo modelo y conserva esa limitación en todos los resultados.
