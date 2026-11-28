# Evaluación de la directriz de especialización elemental

## Decisión

**No aprobaría ninguno de los cuatro paquetes como balance final ni lo llevaría a una modificación del juego todavía.** El paquete integral hace ganar a la mayoría de las builds en los blancos seleccionados, pero deja pérdidas individuales, eleva demasiado Spread y Pierce, y no resuelve de forma uniforme todos los enfrentamientos favorables. v0.3 también falla el nuevo criterio de victoria durante la progresión.

La limitación principal no es solo un multiplicador: los pares anteriores mezclaban armas de rarezas distintas. Solo **2 de 15** pares usan un arco elemental y su referencia Raw con la misma rareza. Por ejemplo, Rapid/Hielo comparaba rareza 1 contra 8 y Pierce/Trueno rareza 1 contra 11. Esos resultados sirven para detectar perfiles débiles, pero no para aprobar valores definitivos.

## Paquetes comparados

Los cuatro nombres existían en la solicitud, pero el estudio anterior no les había asignado valores. Para poder compararlos los operacionalicé como estas hipótesis:

| Paquete | Raw elemental | Ajuste a banda de elemento | Capacidad elemental | Recubrimiento elem. 1 / 2 | Power Shot elem. | Shot Up elem. |
|---|---:|---:|---:|---:|---:|---:|
| Conservador | ×0,75 | +0,10 | 20 | ×1,35 / ×1,50 | ×1,10 | ×1,05 |
| Especialización elemental | ×0,75 | +0,20 | 20 | ×1,35 / ×1,50 | ×1,15 | ×1,10 |
| Recubrimientos y eficiencia | ×0,70 | +0,10 | 50 | ×1,35 / ×1,50 | ×1,10 | ×1,05 |
| Rebalance integral | ×0,80 | +0,20 | 50 | ×1,45 / ×1,60 | ×1,15 | ×1,10 |

Todos re-tipifican C4 al tipo de C3 conservando el nivel, igual que la hipótesis v0.3. Las bonificaciones de Power Shot elemental y Shot Up elemental siguen siendo propuestas del proyecto, no mecánicas originales verificadas en Recomp. Las capacidades y magnitudes de recubrimientos distintas de los valores de referencia también son supuestos de balance.

## Builds G seleccionadas: escenarios A y B

Ambos escenarios usan las builds modo B de Iteración 02: el mismo número de ranuras de joyas gastadas, pero no necesariamente los mismos niveles de habilidad. En A todos los impactos usan una hitzone fija del matchup perfilado; en B se aplica la ruta anatómica configurada en el estudio anterior.

| Paquete | Escenario A: victorias / 15 | Media | Escenario B: victorias / 15 | Media | Peor resultado B |
|---|---:|---:|---:|---:|---:|
| v0.3 | 10/15 | +12,15% | 9/15 | +15,45% | −31,73% Rapid/Trueno |
| Conservador | 10/15 | +19,08% | 10/15 | +22,70% | −26,60% Rapid/Trueno |
| Especialización elemental | 11/15 | +27,60% | 10/15 | +31,64% | −21,23% Rapid/Trueno |
| Recubrimientos y eficiencia | 11/15 | +32,04% | 10/15 | +36,52% | −20,34% Rapid/Trueno |
| Rebalance integral | 13/15 | +55,08% | 13/15 | +60,36% | −5,77% Rapid/Trueno |

El integral gana 15/15 en A, pero A es la exposición ideal de todos los impactos sobre una sola zona. En B, más cercano a una ruta de impactos, aún pierde dos perfiles Rapid. Además, una ventaja media de +60% supera por mucho las bandas de diseño. El promedio no basta para aceptar el paquete.

## Barrido individual de hitzones favorables

El escenario C recorre las hitzones de estado A que cumplen: zona visible con nombre resuelto, no interna, hitzone de disparo ≥45 y hitzone del elemento correspondiente ≥15. Cada fila asigna todos los impactos a una sola zona para comparar la calidad de esa conexión; es una pantalla de hitzones, no una trayectoria real de combate. Hay 762 comparaciones favorables por paquete, sobre las 15 combinaciones de disparo y elemento.

| Paquete | Gana / pierde | Media | Peor hitzone individual | ¿Ganan todas las favorables? |
|---|---:|---:|---|---|
| v0.3 | 339 / 423 | −2,15% | −54,77% | No |
| Conservador | 402 / 360 | +4,00% | −52,31% | No |
| Especialización elemental | 443 / 319 | +10,90% | −50,60% | No |
| Recubrimientos y eficiencia | 462 / 300 | +14,14% | −49,63% | No |
| Rebalance integral | 573 / 189 | +33,66% | −41,67% | No |

El peor caso integral es **Rapid/Hielo contra el cuerpo de Seltas**: hitzone de hielo 15, hitzone de disparo 80; el elemental queda 41,67% por debajo de Raw. Las debilidades moderadas ganan en promedio +7,84% con el integral, pero pierden 110 de 285 filas. Las zonas de debilidad clara promedian +38,90%, y las muy altas +68,89%; ambos promedios exceden las bandas objetivo. El integral, por tanto, no cumple ni la regla de victoria individual ni el límite de una ventaja perceptible pero proporcionada.

La lectura por familia revela el origen:

- **Rapid** queda corto: con el integral, los promedios C son −9,61% Agua, +2,60% Dragon, −1,36% Fuego, −15,19% Hielo y −9,22% Trueno. Cuatro de cinco promedios siguen bajo Raw.
- **Spread** se pasa en varios perfiles: Agua +63,19% y Fuego +61,51%; Hielo y Trueno aún conservan derrotas individuales.
- **Pierce** queda sobrepotenciado en esta pantalla: sus cinco perfiles promedian entre +56,39% y +73,71%.

En 900 hitzones neutrales o resistentes (elemento ≤5 y disparo ≥45), Raw vence 900/900 comparaciones en todos los paquetes. Su ventaja media va de −53,36% elemental/Raw en v0.3 a −43,39% en el integral. Raw conserva utilidad clara en estos casos.

## Progresión con armas y equipo por etapa

Para mejorar la comparación, la pantalla de armas selecciona por rareza la mejor arma de cada combinación shot/elemento frente al mismo matchup objetivo, sin armadura ni habilidades. Después se optimizan pares de builds usando piezas y joyas con recetas locales y puertas de desbloqueo de la base de equipo. Los pares gastan el mismo número de ranuras de joyas.

Las etapas de arma son **ventanas proxy de rareza**, no disponibilidad demostrada por misión. La tabla local de arcos no incluye recetas ni desbloqueos. En el resumen siguiente, solo se cuentan perfiles con una candidata elemental y Raw en la misma ventana.

| Ventana proxy | Perfiles emparejables | v0.3: gana, media, peor | Conservador: gana, media | Especialización: gana, media | Recubrimientos: gana, media | Integral: gana, media, peor |
|---|---:|---:|---:|---:|---:|---:|
| Bajo rango (rareza 1–3) | 14/15 | 7/14; +1,71%; −18,55% | 8/14; +7,75% | 8/14; +13,13% | 10/14; +20,20% | 14/14; +38,91%; +9,17% |
| Alto rango (4–6) | 5/15 | 0/5; −8,64%; −13,79% | 1/5; −2,19% | 4/5; +1,45% | 4/5; +4,25% | 5/5; +20,59%; +12,13% |
| G regular (7–10) | 6/15 | 0/6; −17,87%; −30,48% | 0/6; −11,98% | 2/6; −7,23% | 2/6; −3,88% | 5/6; +11,76%; −7,44% |
| Desviante (11) | 4/15 | 1/4; −7,70%; −23,13% | 2/4; −1,68% | 2/4; +6,20% | 2/4; +7,91% | 4/4; +27,99%; +3,98% |

Esto identifica pérdidas de v0.3 ya en bajo rango y pérdidas en todos los perfiles emparejables de Alto y G regular. El integral cubre más pares, pero promedia +38,91% en bajo rango y +27,99% en Deviantes; en G regular todavía pierde Spread/Hielo por 7,44%. No es una solución aceptable de progresión.

Hay 29 pares de build stage-screen. La búsqueda es acotada (300 estados de armadura, 4 candidatas, 16 estados de joya por coste), sin optimalidad global. Los perfiles emparejables faltantes no son victorias ni derrotas: no había pareja en la ventana proxy seleccionada. En Alto, por ejemplo, solo 5 de 15 shot/elemento tenían ambas armas en la misma ventana.

## Inversión de fabricación

La base local contiene materiales de fabricación para armaduras y recetas para joyas, y la búsqueda solo acepta piezas/joyas con receta. La base de arcos no tiene tabla de recetas ni desbloqueos de arma, así que no permite calcular el coste completo de la rama, sus materiales clave ni el farmeo adicional del arco. Tampoco permite convertir el esfuerzo en tiempo. No recomiendo inventar esos costes.

## Recomendación de rebalance

1. **No implementar un multiplicador global a partir de estos cuatro paquetes.** El integral mejora cobertura, pero eleva demasiado Spread/Pierce y aún deja pérdidas individuales.
2. **Separar por familia de disparo y por rama.** Rapid necesita recuperar daño bruto o escalar antes su elemento; Spread y especialmente Pierce necesitan recortar el bono global que los lleva a márgenes de 30–150% en varias filas.
3. **No subir capacidad elemental a 50 para todos.** En el paquete de eficiencia mejora cobertura general, pero no corrige Rapid y deja brechas grandes. Probarlo por rama solo después de validar consumo y capacidad en Recomp.
4. **Revisar progresión intermedia por rama.** El mismo arco final no representa las armas accesibles en rango bajo/alto. Las ramas débiles deben ganar poder en sus niveles tempranos y medios, no solo en el valor final.
5. Mantener a Raw como referencia eficaz para objetivos neutrales/resistentes; en esta evaluación conservó victorias amplias en esos perfiles.

Como siguiente barrido de diseño usaría parámetros por familia, sin aplicarlos aún como parche: Rapid con `rawFactor` aproximado de 0,85–0,90 y prueba de `elementOffset` +0,10 a +0,20; Spread alrededor de `rawFactor` 0,70–0,75 y `elementOffset` −0,10 a 0,00; Pierce con `rawFactor` 0,70–0,75 y una reducción de elemento de −0,10 a 0,00. Mantendría capacidad 20 y los multiplicadores de recubrimiento actuales durante ese barrido para aislar el efecto. Estos son rangos de calibración propuestos, **no valores simulados ni aprobados**.

Antes de aprobar números finales faltan: receta/desbloqueo verificable de armas; selección de arcos de igual etapa; builds legales por etapa con habilidades comparables; y medición en Recomp de C4, capacidad/consumo de recubrimientos y bonos de Power Shot/Shot Up elemental. La regla de aceptación debe aplicarse a cada matchup favorable emparejado, con su peor caso visible.
