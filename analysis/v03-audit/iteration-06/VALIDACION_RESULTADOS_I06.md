# Validación de resultados — Iteración 06

Fecha: 2026-11-28.
Estado: preparación completada; **ninguna prueba de Recomp ejecutada**.

## Respuestas al cierre de Iteración 06

1. **¿Qué mecanismos se han confirmado dentro de Recomp?** Ninguno. Hay 55 casos preparados, todos `not_tested`.
2. **¿Cuáles siguen siendo hipótesis?** Fórmula física y elemental, bandas de conversión, afinidad crítica, Critical Boost/Element, distancia, hitzones, redondeo, motion values, C1–C4, retipificación C4, Power Shot, Shot Up, Attack Up, Element Attack y recubrimientos.
3. **¿Qué parte del error procede de la fórmula física?** No estimable: no hay observaciones Runtime. Los casos `I06-R*` la aislarán cuando se ejecuten.
4. **¿Qué parte procede de la fórmula elemental?** No estimable: no hay observaciones Runtime. Los casos `I06-E*` la aislarán.
5. **¿Qué parte procede de cargas y motion values?** No estimable: los valores de los casos son supuestos del modelo, no mediciones.
6. **¿Qué parte procede de recubrimientos?** No estimable: capacidad 20 y ×1,35/×1,50 siguen sin aprobar.
7. **¿Cuántas comparaciones Raw/elemental son exactamente equivalentes?** **0 de 29** usando el vector completo de habilidades activadas. Las 29 parejas I05 siguen siendo no equivalentes.
8. **¿Qué comparaciones solo representan builds prácticas distintas?** Las 29 filas de `COMPARACIONES_BUILDS_PRACTICAS_I06.csv`; su diferencia no se atribuye solo al arma.
9. **¿Qué recetas MHGU se han verificado?** **0**. Las 20 excepciones conservan recetas y desbloqueos como desconocidos para MHGU.
10. **¿Qué armas son realmente alcanzables durante la progresión?** No se puede determinar todavía. Rareza y fuentes externas no prueban fabricabilidad, desbloqueo ni rango real.
11. **¿Existe un nuevo conjunto de matchups favorables no expuestos?** Sí como **candidato prospectivo**, no como validación ejecutada: 7 monstruos inéditos tienen evidencia favorable B/C; se predeclaran 72 Rathalos Maldito y 105 Gravios. Están bloqueados hasta mecánicas, builds equivalentes y progresión verificada.
12. **¿Qué falta antes de una nueva calibración?** Ejecutar la batería Recomp, separar errores por componente, obtener builds de vector idéntico, verificar recetas/desbloqueos y completar una validación prospectiva una sola vez.

## Predeclaración prospectiva

`PREDECLARACION_VALIDACION_I06.json` sella los monstruos 72 y 105, la hitzone 338 (Dragon 25, banda clara) y la hitzone 785 (Agua 45, banda muy alta), los resultados primarios y los parámetros I05 congelados. No se ha evaluado ninguna de esas matchups.

El estado actual es `no_independent_favorable_result_executed`, no un holdout inédito ya validado. Si se ejecuta después de ajustar parámetros, deja de ser validación independiente.

## Dictamen

I06 ha convertido las hipótesis en un plan ejecutable y ha auditado la base numérica, pero **no ha calibrado el modelo contra Recomp**. La implementación del rebalance permanece bloqueada.
