# Simulación preliminar de builds equivalentes — v0.3

## Resultado ejecutivo

En este escenario, 11 de 15 arcos elementales v0.3 superan al arco raw representante del mismo patrón cuando ambos pegan todos los impactos en el mismo punto débil. Cuatro perfiles elementales quedan por debajo: Rapid/Fuego, Spread/Fuego, Spread/Trueno y Pierce/Fuego. Spread/Hielo y Spread/Dragón apenas aventajan al raw (menos de 1%).

El aumento medio de los 15 perfiles elementales fue **+22,7% por secuencia** y **+23,2% en 60 acciones** frente a sus propios valores originales. Los cuatro perfiles físicos/Raw no cambian sus estadísticas; el cambio de su daño estimado proviene de reasignar el tipo de la cuarta carga.

Esta es una proyección de daño, no una medición dentro de Recomp ni un ranking de DPS. La regla y la selección de armas siguen la propuesta v0.3 y el ranking G del repositorio: [Diseño de balance v0.3](https://github.com/NytsuProject/MHGU_ElemetalBow/blob/main/docs/DISENO_BALANCE.md), [Mejores arcos por progreso](https://github.com/NytsuProject/MHGU_ElemetalBow/blob/main/docs/MEJORES_ARCOS_POR_PROGRESO.md).

## Presupuesto de build

Para que la comparación no favorezca a un grupo por recibir más habilidades, cada build usa **80 puntos de umbral** y siete habilidades activadas.

| Habilidades comunes (40 puntos) | Build física/Raw (40 puntos) | Build elemental (40 puntos) |
|---|---|---|
| Shot Up del tipo correspondiente +10 | Ataque +2: 15 | Ataque del elemento correspondiente +2: 15 |
| Carga+ +10 | Potenciador crítico +10 | Crítico elemental +10 |
| Disparo certero +1 +10 | Recubrimiento de potencia (todos) +15 | Recubrimiento elemental (todos) +15 |
| Maza / Weakness Exploit +10 | **Total: 80 puntos** | **Total: 80 puntos** |

Los puntos se introdujeron como aportes de habilidad controlados para igualar el presupuesto. **No representan todavía una combinación de cinco armaduras, joyas y talismán verificada en la herrería**, ni igualan coste de materiales o número de ranuras usado. La base local de armaduras/joyas aún no se ha usado para resolver una build fabricable. El siguiente análisis de factibilidad debe convertir estos mismos objetivos en piezas y joyas reales y conservar el presupuesto de ranuras.

## Condiciones de la simulación

- Arcos finales G recomendados por el documento del proyecto: 15 combinaciones Rapid/Spread/Pierce × cinco elementos, más un arco Raw por cada patrón físico (incluido Heavy). El diseño v0.3 clasifica Heavy como físico y no propone Heavy elemental.
- Carga 3 seguida de Power Shot; Carga+ habilita la cuarta carga. Esto hace visible el cambio de tipo de Carga 4 de la v0.3.
- Los impactos se asignan todos al mismo punto débil para obtener un techo de daño con conexión completa. Se usa la distancia crítica ×1,50 y factor de misión ×1,00.
- El daño por secuencia es el disparo cargado más un Power Shot. El acumulado de 60 acciones consume recubrimiento y continúa sin recubrimiento al agotarlo.
- Cada elemento se prueba en un punto débil del monstruo que favorece ese elemento. El arco Raw del mismo tipo se calcula sobre el mismo objetivo como referencia física.
- Son valores esperados con probabilidad de crítico; no incorporan cadencia, stamina, fallos, trayectorias reales ni DPS.

## Elementales: original frente a v0.3

“Raw v0.3 en el mismo punto” es el arco Raw representante del mismo patrón, con la build física equivalente, en la misma zona. “60 acciones” muestra original → v0.3 con recubrimiento automático.

| Tipo / elemento | Arco G | Objetivo (disparo / elemento) | Secuencia original → v0.3 | Δ secuencia | Raw v0.3 mismo punto | 60 acciones original → v0.3 |
|---|---|---|---:|---:|---:|---:|
| Rapid / Fuego | Ashen Vainglory | Khezu, cabeza (80 / 30) | 443,5 → 501,5 | +13,1% | 525,2 (−4,5%) | 12.667,5 → 14.525,0 |
| Rapid / Agua | Elysian Manna | Glavenus, hoja de cola caliente (55 / 35) | 412,0 → 491,0 | +19,2% | 360,2 (+36,3%) | 11.930,0 → 14.110,0 |
| Rapid / Hielo | Fullpelt Bow | Rajang, cabeza (60 / 30) | 421,0 → 442,0 | +5,0% | 393,0 (+12,5%) | 12.167,5 → 12.730,0 |
| Rapid / Trueno | Ultrasonic | Seltas, torso (80 / 35) | 518,5 → 557,0 | +7,4% | 525,2 (+6,1%) | 15.105,0 → 16.060,0 |
| Rapid / Dragón | Hamal Bow | Rathian, cabeza (70 / 35) | 412,5 → 520,3 | +26,1% | 457,0 (+13,8%) | 11.786,3 → 15.037,5 |
| Spread / Fuego | Great Kut-Ku Stave | Khezu, cabeza (80 / 30) | 522,0 → 598,0 | +14,6% | 726,5 (−17,7%) | 15.007,5 → 17.327,5 |
| Spread / Agua | Kingpincer Warbow | Glavenus, hoja de cola caliente (55 / 35) | 458,0 → 603,0 | +31,7% | 499,0 (+20,8%) | 13.352,5 → 17.315,0 |
| Spread / Hielo | Amber Arc Valanga | Rajang, cabeza (60 / 30) | 428,8 → 544,6 | +27,0% | 543,0 (+0,3%) | 12.342,0 → 15.718,0 |
| Spread / Trueno | Khezu Que C'est | Seltas, torso (80 / 35) | 535,0 → 675,0 | +26,2% | 726,5 (−7,1%) | 15.395,0 → 19.475,0 |
| Spread / Dragón | Heavensfall | Rathian, cabeza (70 / 35) | 464,5 → 639,5 | +37,7% | 635,0 (+0,7%) | 13.535,0 → 18.410,0 |
| Pierce / Fuego | Rubescent Saule | Khezu, cabeza (80 / 30) | 512,5 → 512,5 | +0,0% | 545,0 (−6,0%) | 14.700,0 → 14.787,5 |
| Pierce / Agua | Drothdymion | Glavenus, hoja de cola caliente (55 / 35) | 390,0 → 532,5 | +36,5% | 373,8 (+42,5%) | 11.400,0 → 15.287,5 |
| Pierce / Hielo | Daora's Toxotes | Rajang, cabeza (60 / 30) | 394,4 → 514,5 | +30,5% | 407,5 (+26,3%) | 11.368,5 → 14.787,5 |
| Pierce / Trueno | Arko Du (Y) | Seltas, torso (80 / 35) | 547,0 → 671,0 | +22,7% | 545,0 (+23,1%) | 14.290,0 → 19.255,0 |
| Pierce / Dragón | Altheos Incanonis | Rathian, cabeza (70 / 35) | 420,5 → 600,0 | +42,7% | 477,5 (+25,7%) | 12.117,5 → 17.225,0 |

## Raw y Heavy: original frente a v0.3

Estos cuatro perfiles se comparan en Fatalis, cabeza (hitzone de disparo 65). El Raw puro conserva sus estadísticas; el resultado cambia si el tipo y el nivel de la cuarta carga producen otro número o reparto de impactos.

| Tipo | Arco G | Patrón de Carga 3 | Power Shot original → v0.3 | Secuencia original → v0.3 | Δ secuencia | 60 acciones original → v0.3 |
|---|---|---|---:|---:|---:|---:|
| Rapid | Scylla Webdart | Rapid 5 | Spread 3 → Rapid 3 | 448,8 → 425,8 | −5,1% | 12.718,0 → 12.062,0 |
| Spread | Wildwood Kalifabra | Spread 4 | Pierce 4 → Spread 4 | 466,0 → 588,5 | +26,3% | 13.200,0 → 16.665,0 |
| Pierce | Houyi | Pierce 5 | Pierce 4 → Pierce 4 | 441,3 → 441,3 | +0,0% | 12.493,8 → 12.493,8 |
| Heavy | Harbinger's Battlebow | Heavy 5 | Pierce 4 → Heavy 4 | 395,0 → 406,5 | +2,9% | 11.190,0 → 11.515,0 |

## Lectura de balance

1. **La especialización elemental ya gana en la mayoría de sus enfrentamientos favorables:** supera al Raw correspondiente en 11 de 15 comparaciones, pese a perder raw y Power Coating. Los mejores márgenes aparecen en Pierce/Agua (+42,5%), Rapid/Agua (+36,3%) y Pierce/Dragón (+25,7%).
2. **Fuego es el perfil más débil del grupo elemental.** Rapid/Fuego, Spread/Fuego y Pierce/Fuego quedan por debajo del Raw en esta prueba; Pierce/Fuego casi no cambia frente a su original. Revisaría si los perfiles de elemento bajo deben usar el siguiente multiplicador de banda, o si el corte ×0,70 de raw necesita ser distinto en estas ramas.
3. **Spread/Fuego y Spread/Trueno no alcanzan al Raw de Spread** en su objetivo favorable, y Spread/Hielo/Dragón quedan prácticamente empatados. El raw ×1,30 de Spread pesa mucho cuando todos los impactos conectan un hitzone 80.
4. **El cambio de cuarta carga también mueve el Raw.** Spread/Raw sube +26,3% al cambiar Pierce 4 por Spread 4; Rapid/Raw cae −5,1% al cambiar Spread 3 por Rapid 3. La regla puede favorecer o perjudicar a ramas raw incluso sin tocar su raw/elemento.
5. Los resultados de Pierce/Spread son un techo optimista porque el cálculo coloca cada impacto en el mismo punto débil. Al asignar los impactos a zonas distintas, los perfiles pueden separarse más; la trayectoria real debe probarse en el simulador con hitzones por impacto.

## Cambios de modelo aplicados durante la corrida

La base local guarda los elementos como `Dragon` y `Explosion`, mientras que la primera versión del simulador esperaba etiquetas traducidas. Se corrigió esa lectura antes de esta simulación: Dragón ahora recibe sus multiplicadores/hitzone y Explosion se reconoce como Blast. También se alineó el acceso a recubrimientos con v0.3: en la variante rebalanceada los especialistas elementales usan únicamente Element Coatings y los Raw/Heavy únicamente Power Coatings. Las bases SQLite permanecieron en solo lectura.
