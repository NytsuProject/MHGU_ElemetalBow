# Validación de builds v2

## Método y alcance

Cada perfil usa cinco piezas de rango G fabricables según las filas de receta de la base local, compatibles con ambos géneros y filtradas para excluir piezas de evento, arena y exclusivas JP. Solo se aceptan joyas con receta local. Cada joya se asigna a una pieza concreta y se valida contra las ranuras que queden libres en esa pieza y en el arma.

La base de equipo no tiene tabla suficiente de talismanes. Todas las builds se etiquetan sin talismán; no se inventan talismanes ni se presentan estos resultados como el máximo absoluto de MHGU G Rank.

La búsqueda retiene variedad en lugar de quedarse con una solución greedy:

- Beam de armaduras: 600 estados.
- Frontera de armaduras: hasta 8 candidatas por perfil.
- Búsqueda acotada de joyas: 32 estados por coste de ranuras.
- Frontera retenida por perfil y coste: hasta 16 candidatas.

Los límites se guardan junto a cada resultado. No se demuestra optimalidad global, por lo que “mejor build” significa “mejor encontrada en la búsqueda acotada”.

## Resultados de habilidades

| Perfil | Objetivos alcanzados | Cobertura parcial | Ranuras usadas/disponibles |
|---|---:|---:|---:|
| Rapid/Fuego | 4/7 | 0,571 | 10/12 |
| Rapid/Agua | 4/7 | 0,643 | 11/11 |
| Rapid/Hielo | 4/7 | 0,643 | 11/12 |
| Rapid/Trueno | 4/7 | 0,643 | 11/12 |
| Rapid/Dragon | 4/7 | 0,629 | 10/10 |
| Spread/Fuego | 4/7 | 0,586 | 8/8 |
| Spread/Agua | 3/7 | 0,543 | 10/10 |
| Spread/Hielo | 3/7 | 0,529 | 9/9 |
| Spread/Trueno | 3/7 | 0,514 | 8/8 |
| Spread/Dragon | 3/7 | 0,538 | 7/7 |
| Pierce/Fuego | 4/7 | 0,586 | 6/6 |
| Pierce/Agua | 4/7 | 0,614 | 8/8 |
| Pierce/Hielo | 4/7 | 0,586 | 6/6 |
| Pierce/Trueno | 4/7 | 0,643 | 9/9 |
| Pierce/Dragon | 4/7 | 0,586 | 6/6 |
| Raw/Rapid | 4/7 | 0,571 | 5/5 |
| Raw/Spread | 4/7 | 0,571 | 5/5 |
| Raw/Pierce | 3/7 | 0,543 | 4/4 |
| Raw/Heavy | 3/7 | 0,543 | 4/4 |

Ningún perfil completó los siete objetivos dentro de la frontera guardada. Los seis perfiles con 3/7 son Spread/Agua, Spread/Hielo, Spread/Trueno, Spread/Dragon, Raw/Pierce y Raw/Heavy. El resto llegó a 4/7. Esto identifica una limitación de la búsqueda/espacio legal observado; no prueba que ningún talismán o combinación omitida pueda completar las metas.

## Presupuesto y comparación

Cada pareja calcula la capacidad compartida como el mínimo de ranuras disponibles en ambos builds elegidos. El emparejador exige la misma cantidad de ranuras de joyas usadas en cada lado y guarda ranuras disponibles, ranuras usadas, diferencia y presupuesto sin gastar.

**Modalidad A — objetivos equivalentes.** Se intenta coincidir en los siete roles al nivel solicitado. Una pareja solo es equivalente si ambos lados activan todos esos niveles. Resultado: 0 de 15 parejas completamente equivalentes. Hay 41 de 105 coincidencias de rol/nivel en las parejas emparejadas; no se deben sumar sus daños como si las builds tuvieran habilidades idénticas.

**Modalidad B — mejor encontrada.** Se optimiza el resultado legal de cada perfil bajo igual gasto de ranuras de joyas. Los niveles y habilidades pueden diferir. Las 15 parejas gastan la misma cantidad de ranuras, pero ninguna se etiqueta como equivalente.

La igualdad de ranuras controla una parte de la inversión; no iguala habilidades, afinidad, raw, elemento, coating, ranuras libres ni potencia del arma. Los objetos completos se guardan con piezas, joyas, habilidades activadas y ambos presupuestos en **audit_v03_v2/equal_slot_builds_v2.json**.

