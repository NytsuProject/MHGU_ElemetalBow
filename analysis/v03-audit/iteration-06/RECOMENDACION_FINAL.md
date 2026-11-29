# Recomendación final — Iteración 06

## Decisión

**No aprobar ni implementar el rebalance.** I06 no contiene mediciones Recomp y conserva 0 comparaciones exactamente equivalentes y 0 recetas MHGU verificadas.

## Qué se ha conseguido

- Auditoría numérica I05 conforme: 29 parejas no equivalentes, 60 celdas, 128 resultados principales, 20 excepciones y 927 sensibilidades.
- Batería Recomp concreta con estados `not_tested` y separación física/elemental.
- Tres escenarios de comparación separados: arma aislada, builds equivalentes y builds prácticas.
- Verificación de equivalencia por vector completo de habilidades, no por ranuras ni siete roles parciales.
- Plantillas de recetas/progresión para las 20 excepciones, sin inventar materiales ni desbloqueos.
- Predeclaración prospectiva para Rathalos Maldito (72) y Gravios (105).
- Importador de observaciones con validación y errores por componente/carga/arco/recubrimiento, sin escritura automática del modelo.

## Siguiente decisión necesaria

Ejecutar primero un piloto pequeño de `I06-R01/R02`, `I06-E05/E06`, `I06-C4A/C4B`, `I06-PS03/PS04` y `I06-EC-none/EC-element2`. Solo con resultados reproducibles se podrá descomponer el error del modelo. Después deben construirse builds de vector idéntico y verificarse recetas/desbloqueos; solo entonces procede una evaluación prospectiva una única vez.
