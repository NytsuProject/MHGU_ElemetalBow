# Interacciones y sensibilidad — Iteración 04

Fecha: 2026-11-28.  
Estado: análisis del modelo local; ninguna mecánica está confirmada en Recomp.

## 1. Fuentes y alcance

Este informe combina tres evidenades:

1. `DIAGNOSTICO_ITERACION_04.md`: ocho ablaciones del integral sobre las 762 hitzones favorables.
2. `results/ABLACIONES_I04.csv`: 702 filas de ablación no sensibles —540 de catálogo favorable y 162 de objetivo fijo/ruta— y 1.000 filas de sensibilidad C1–C4.
3. `results/PARAMETROS_PAQUETES_EFG.json`: resúmenes por paquete, variante y escenario.

No es un factorial completo. Cada ablación cambia una variable respecto de una configuración base y sus efectos no son aditivos ni extrapolables a otro paquete.

## 2. Ablaciones del integral en el catálogo favorable

| Variante | Media global | Victorias/762 | Diferencia frente al integral |
|---|---:|---:|---:|
| Integral | +33,6592% | 573 | — |
| Raw factor 0,70 | +27,4763% | 527 | −6,18 pp |
| Offset elemental 0,00 | +24,5127% | 532 | −9,15 pp |
| Capacidad elemental 20 | +15,9765% | 477 | −17,68 pp |
| Recubrimientos ×1,35/×1,50 | +28,6521% | 548 | −5,01 pp |
| Sin recubrimientos elementales | +4,1879% | 408 | −29,47 pp |
| Power Shot elemental 1,00 | +27,0890% | 546 | −6,57 pp |
| Shot Up elemental 1,00 | +29,2981% | 560 | −4,36 pp |
| C4 sin retipar | +28,2348% | 549 | −5,42 pp |

Por familia, reducir capacidad a 20 deja a Rapid en −19,4156%, Spread en +24,4418% y Pierce en +42,9032%. Sin recubrimientos elementales quedan en −27,3119%, +11,8247% y +28,0511%. Por tanto, los recubrimientos amplifican el resultado, pero no explican toda la ventaja de Spread/Pierce ni todo el déficit de Rapid.

## 3. Interacciones que sí funcionan

### Raw y elemento deben separarse por familia

El diagnóstico muestra contribuciones físicas negativas en las tres familias, pero mayores en Rapid. Subir el factor Raw solo en Rapid reduce su déficit sin levantar indiscriminadamente las otras familias. El offset elemental compensa parte de esa pérdida, pero por sí solo deja a Rapid muy por debajo en moderadas.

E y G ilustran la interacción:

- E: Rapid `rawFactor` 1,00 y offset +0,30; 54/254 victorias, −11,6090%.
- G, catálogo: Rapid `rawFactor` 1,00 y offset efectivo +0,50; 126/254, +2,5809%.
- G, progresión: añade `rawFactorDelta` +0,10 y offset de etapa +0,20; Rapid de Bajo pasa a 5/5 y +34,7134% en ruta.

La combinación física + elemental mejora Rapid, pero el delta de etapa de G produce ventajas amplias. No debe tratarse como una mejora global aplicable a Spread/Pierce.

### Etapa y familia no son intercambiables

F aplica parámetros por etapa. En el catálogo, las builds usan la etapa `G_builds`, fuera de las cuatro etapas de progresión; por eso F no corrige familias en las 762 filas.

En progresión, comparar F con G muestra el costo de mezclar reglas:

- G mejora todos los Rapid disponibles respecto de F, entre +11,80 y +25,32 pp según la pareja.
- G reduce Pierce entre −10,82 y −28,66 pp.
- G empeora Spread: en Bajo pierde Spread/Agua y Spread/Trueno; en G regular pierde las cuatro parejas disponibles.

La siguiente iteración necesita ámbitos etapa × familia, no un delta de etapa común seguido de excepciones de perfil.

### Contención de exceso y cobertura pueden coexistir, pero no con los valores actuales

E reduce la media de Spread de +43,3676% a +19,5382% y la de Pierce de +65,1813% a +24,4725%. Sin embargo, Rapid cae a −11,6090% y hay 272 derrotas favorables. G recupera cobertura global hasta 608/762, pero deja medias de +26,4633% en Spread y +32,3194% en Pierce.

Esto confirma que el objetivo no debe ser una única media global. Hacen falta restricciones simultáneas de victoria, mínimo, mediana y techo por banda.

## 4. Interacciones redundantes o insuficientes

- **C4 almacenado:** si `retypeC4=True`, el tipo original de C4 no participa en el resultado. Cambiar ese dato sin validar la regla de retipificación sería redundante.
- **Power Shot elemental:** quitarlo reduce la media integral 6,57 pp, pero no separa suficientemente las familias.
- **Shot Up elemental:** reduce 4,36 pp; en esta pantalla no cambia Spread porque las habilidades activas no lo aprovechan igual.
- **Offset elemental global:** aporta daño a las tres familias y también alimenta el exceso de Spread/Pierce.
- **Capacidad 50 global:** mejora cobertura, pero amplifica todas las familias. No es una corrección selectiva de Rapid.
- **Excepciones de perfil de G:** los 15 perfiles tienen excepción. La capa se convirtió en una segunda calibración sistemática, no en un conjunto selectivo de casos.
- **F en el catálogo:** no actúa sobre `G_builds`; interpretar sus +25,1451% como mejora de progresión sería un error de ámbito.

## 5. Sensibilidades C1–C4 corregidas

### Corrección de atribución

La primera salida replicaba la configuración integral bajo cinco nombres de sensibilidad. La auditoría detectó que B, I03, E, F y G tenían valores idénticos. Se corrigió el runner para aplicar cada variante sobre la configuración real de su paquete y se añadió `sensitivityVariant` a la identidad de cada fila.

Se regeneraron únicamente las 1.000 filas de sensibilidad. Las 10.352 filas no sensibles de `RESULTADOS_PAQUETES_EFG.csv` y las 702 filas no sensibles de `ABLACIONES_I04.csv` son idénticas a las preservadas. Los resultados anteriores están en `checkpoints/20261128T213417332948Z/superseded_shot_sensitivity_labels/`.

### Carga directa C1–C4

Cada celda muestra `victorias/n; media` en objetivo fijo/ruta. C4 solo tiene 10 observaciones porque los cinco Rapid no disponen de carga 4 en al menos uno de los dos arcos.

| Paquete | C1 fijo / ruta | C2 fijo / ruta | C3 fijo / ruta | C4 fijo / ruta |
|---|---|---|---|---|
| v0.3 | 11/15; +56,24% / 11/15; +40,95% | 10/15; +20,16% / 9/15; +14,86% | 10/15; +12,15% / 9/15; +12,74% | 10/10; +29,38% / 9/10; +32,05% |
| I03 integral | 14/15; +120,91% / 15/15; +100,06% | 14/15; +67,31% / 12/15; +59,94% | 13/15; +55,08% / 13/15; +56,28% | 10/10; +78,99% / 10/10; +83,59% |
| E | 14/15; +64,99% / 12/15; +50,10% | 12/15; +31,67% / 11/15; +25,58% | 12/15; +24,46% / 11/15; +24,82% | 10/10; +36,89% / 10/10; +39,77% |
| F | 14/15; +93,13% / 12/15; +75,25% | 12/15; +51,08% / 11/15; +44,35% | 12/15; +41,41% / 11/15; +42,31% | 10/10; +63,72% / 10/10; +67,23% |
| G | 15/15; +77,03% / 15/15; +60,81% | 14/15; +41,98% / 12/15; +35,49% | 15/15; +35,11% / 14/15; +35,11% | 10/10; +44,41% / 10/10; +47,34% |

Lecturas:

- C1 tiene las medias más altas en todos los paquetes. El daño no crece de forma monótona con el número de carga en este modelo; no se debe asumir que C4 es siempre mejor.
- G es el único paquete que gana los 15 objetivos fijos con C1 y C3, pero no con C2. En ruta, C2 deja tres pérdidas y C3 deja una.
- Incluso G en C3 tiene +35,11% medio, muy por encima de los intervalos de diseño. Su mínimo de ruta es −2,7353%.
- C4 no puede usarse para comparar los 15 perfiles: excluye precisamente a Rapid.

### C3 ±1 de nivel de disparo

Estas variantes modifican el nivel de disparo, no la carga.

| Paquete | C3+1 fijo / ruta | C3−1 fijo / ruta |
|---|---|---|
| v0.3 | 10/15; +11,37% / 9/15; +11,91% | 10/15; +10,38% / 9/15; +11,02% |
| I03 integral | 13/15; +53,90% / 13/15; +55,00% | 12/15; +52,65% / 12/15; +53,92% |
| E | 13/15; +23,83% / 12/15; +24,05% | 12/15; +22,36% / 12/15; +22,75% |
| F | 12/15; +40,54% / 11/15; +41,29% | 12/15; +39,34% / 11/15; +40,25% |
| G | 15/15; +34,37% / 14/15; +34,21% | 13/15; +32,49% / 13/15; +32,52% |

El efecto es pequeño. En G, subir un nivel no arregla la pérdida de ruta y reducirlo añade otra derrota. Los niveles de disparo no son la palanca principal para corregir la distribución entre familias.

### C4 sin retipar

Esta variante mantiene `charge=3`, pero permite que C4 aparezca como Power Shot con su tipo original.

| Paquete | C4 sin retipar fijo / ruta | C3 retipificado fijo / ruta |
|---|---|---|
| v0.3 | 9/15; +9,06% / 9/15; +13,75% | 10/15; +12,15% / 9/15; +12,74% |
| I03 integral | 14/15; +50,20% / 13/15; +56,68% | 13/15; +55,08% / 13/15; +56,28% |
| E | 12/15; +21,77% / 11/15; +26,61% | 12/15; +24,46% / 11/15; +24,82% |
| F | 12/15; +38,12% / 11/15; +44,40% | 12/15; +41,41% / 11/15; +42,31% |
| G | 14/15; +32,18% / 14/15; +37,09% | 15/15; +35,11% / 14/15; +35,11% |

Retipificar ayuda en objetivo fijo, pero no de forma uniforme en ruta. La ablación del catálogo sí mostró una mejora global; la diferencia depende de la secuencia y las zonas. No se debe cambiar el tipo almacenado de C4 hasta validar esta regla en Recomp.

## 6. Cargas no disponibles

Hay 25 observaciones ausentes: cinco perfiles Rapid × cinco paquetes. No son derrotas.

| Perfil | Máximo elemental | Máximo Raw | Motivo de exclusión de C4 directo |
|---|---:|---:|---|
| Rapid/Agua | 4 | 3 | Raw sin C4 |
| Rapid/Dragón | 4 | 3 | Raw sin C4 |
| Rapid/Fuego | 4 | 3 | Raw sin C4 |
| Rapid/Hielo | 3 | 3 | Ningún lado alcanza C4 |
| Rapid/Trueno | 4 | 3 | Raw sin C4 |

C4 directo solo representa Spread y Pierce. C4 sin retipar usa carga 3 y sí cubre los 15 perfiles, por lo que no contradice esta lista.

## 7. Conclusión

Las palancas útiles son las que actúan por familia y etapa: Raw físico de Rapid, offset elemental selectivo y corrección de ramas intermedias. Los recubrimientos, Power Shot, Shot Up y C4 amplifican o modulan el resultado, pero no resuelven por sí solos la distribución. Cualquier nueva iteración debe evaluar combinaciones etapa × familia y aplicar límites por fila, banda y split antes de aceptar una media.
