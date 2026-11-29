# Resultados de balance v2

## Qué se simuló

Se regeneraron 15 perfiles elementales (Rapid, Spread y Pierce × cinco elementos) y cuatro Raw (Rapid, Spread, Pierce y Heavy), con builds legales sin talismán. Se compararon modos A y B frente a las armas Raw emparejadas.

Los escenarios guardados son:

- **A:** todos los impactos en una hitzone fija; referencia de exposición alta.
- **B:** ruta anatómica configurable entre zonas seleccionadas de un mismo monstruo; no es una trayectoria observada.
- **C:** cinco pares monstruo/zona generalistas compartidos por ambos builds. Es una colección de casos fijos, no una muestra estadística de cacerías.

Cada prueba de daño acumula 60 liberaciones con una liberación cargada y un Power Shot, distancia ×1,50, multiplicador de misión ×1,0 y consumo de coating base de una unidad por liberación. El daño físico, elemental y total, coating, capacidad, tipo/nivel de carga y armas se encuentran en **sim_results_v2.json.gz** y su índice.

## Modalidad A: objetivos equivalentes intentados

Media elemental frente a Raw en escenario C, promediada por sus cinco matchups:

| Perfil | Elemental vs Raw |
|---|---:|
| Rapid/Fuego | −44,76% |
| Rapid/Agua | −33,22% |
| Rapid/Hielo | −48,03% |
| Rapid/Trueno | −36,93% |
| Rapid/Dragon | −37,92% |
| Spread/Fuego | −18,42% |
| Spread/Agua | −6,14% |
| Spread/Hielo | −4,91% |
| Spread/Trueno | −18,72% |
| Spread/Dragon | −22,63% |
| Pierce/Fuego | −16,79% |
| Pierce/Agua | −6,56% |
| Pierce/Hielo | −2,21% |
| Pierce/Trueno | −15,59% |
| Pierce/Dragon | −14,47% |

Media de las 75 comparaciones: **−21,82%**; gana el elemental en 18 y pierde en 57. Las parejas no son totalmente equivalentes: 0/15 completan los siete roles.

## Modalidad B: mejor build legal encontrada

| Perfil | Elemental vs Raw |
|---|---:|
| Rapid/Fuego | −53,71% |
| Rapid/Agua | −50,77% |
| Rapid/Hielo | −48,03% |
| Rapid/Trueno | −53,47% |
| Rapid/Dragon | −49,89% |
| Spread/Fuego | −26,97% |
| Spread/Agua | −15,44% |
| Spread/Hielo | −17,18% |
| Spread/Trueno | −31,65% |
| Spread/Dragon | −34,62% |
| Pierce/Fuego | −16,79% |
| Pierce/Agua | −6,56% |
| Pierce/Hielo | **+1,12%** |
| Pierce/Trueno | −14,25% |
| Pierce/Dragon | −14,47% |

Media: **−28,84%**; gana en 13 y pierde en 62. Pierce/Hielo es el único perfil con media positiva en esta modalidad. Esto no convierte la modalidad B en equivalencia de skills: continúa siendo comparación de lo mejor encontrado con inversiones de ranuras iguales.

Spread/Agua y Spread/Hielo en modo A, y Pierce/Agua y Pierce/Hielo en modo B, son los resultados elementales relativamente más próximos a Raw. Rapid elemental está claramente por debajo en las condiciones probadas. El signo y magnitud cambian con la hitzone: algunos resultados A/B puntuales son positivos aunque la media C del perfil sea negativa.

## Lectura y límites

La diferencia no se puede atribuir a un único multiplicador. Interactúan patrón y MVs, raw/elemento de las armas elegidas, objetivos de skills que no se alcanzan en igualdad, ranuras, coatings y hitzones físicos/elementales. La sensibilidad indica que el factor Raw es la palanca más grande de las probadas: moverlo de ×0,70 a ×0,75 mejora la media elemental frente a Raw en 3,17–3,41 puntos porcentuales; bajarlo a ×0,65 la empeora en 3,07–3,62 puntos. Cambiar las bandas ±0,10 desplaza aproximadamente 1,6–2,2 puntos. Son resultados de este modelo, no recomendación de cambio.

No se presenta el daño acumulado como DPS. No se modela tiempo de animación, cadencia, stamina, desplazamiento real, fallos, stagger o estados de quest. A/B/C son supuestos controlados, no recorridos medidos en Recomp. Consulta la auditoría final antes de interpretar esto como decisión de balance.

