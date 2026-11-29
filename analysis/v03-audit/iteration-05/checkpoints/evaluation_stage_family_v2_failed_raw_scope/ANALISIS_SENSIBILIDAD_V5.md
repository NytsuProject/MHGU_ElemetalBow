# Análisis de sensibilidad — Modelo v5

Fecha: 2026-11-28.  
Estado: sensibilidades locales una a una; no son un factorial completo ni pruebas de mecánicas de Recomp.

## 1. Método

Cada variante parte de `I05_selected` y cambia un solo factor sobre las mismas 29 parejas. Se comparan filas favorables de objetivo fijo y ruta; C1/C2/C4 directos usan solo objetivo fijo porque la ruta I05 está construida para C3. Los deltas son puntos porcentuales frente a la fila de referencia C3. No se seleccionaron parámetros con estas variantes.

La configuración base contiene 5 celdas que cumplen el núcleo de aceptación, 4 parciales, 1 fallida y 2 sin arco elemental en el proxy. Las sensibilidades no corrigen ni ocultan esos estados.

## 2. Efecto global

| Variante | n | Victorias | Derrotas | Media % | Δ medio pp | Mín % | Máx % |
|---|---:|---:|---:|---:|---:|---:|---:|
| rawFactor_minus_0.10 | 55 | 51 | 4 | 11.84 | -5.56 | -3.76 | 44.88 |
| rawFactor_plus_0.10 | 55 | 55 | 0 | 22.88 | 5.48 | 7.29 | 63.52 |
| elementOffset_minus_0.10 | 55 | 52 | 3 | 14.15 | -3.25 | -1.75 | 50.04 |
| elementOffset_plus_0.10 | 55 | 55 | 0 | 20.54 | 3.14 | 2.15 | 54.81 |
| powerShotElement_1.00 | 55 | 53 | 2 | 14.53 | -2.87 | -1.46 | 51.44 |
| shotUpElement_1.00 | 55 | 55 | 0 | 16.99 | -0.41 | 0.32 | 54.44 |
| C4_unretyped | 54 | 49 | 5 | 13.47 | -3.60 | -21.98 | 54.44 |
| C3_level_plus_1 | 49 | 49 | 0 | 18.00 | 2.21 | 1.25 | 58.93 |
| C3_level_minus_1 | 55 | 38 | 17 | 6.48 | -10.92 | -26.91 | 44.77 |
| motionValues_minus_10pct | 55 | 52 | 3 | 12.27 | -5.13 | -5.26 | 44.88 |
| motionValues_plus_10pct | 55 | 55 | 0 | 21.69 | 4.29 | 3.85 | 63.52 |
| coatingCapacity_10 | 55 | 52 | 3 | 13.14 | -4.27 | -2.08 | 49.71 |
| coatingCapacity_30 | 55 | 55 | 0 | 21.67 | 4.27 | 3.57 | 59.17 |
| coatingStrength_1.00 | 55 | 45 | 10 | 8.87 | -8.53 | -5.63 | 44.98 |
| noElementCoatings | 55 | 45 | 10 | 8.87 | -8.53 | -5.63 | 44.98 |
| C1_direct | 29 | 28 | 1 | 55.92 | 38.66 | -13.65 | 187.39 |
| C2_direct | 29 | 27 | 2 | 22.68 | 5.42 | -6.11 | 53.91 |
| C4_direct | 5 | 5 | 0 | 19.31 | 2.88 | 3.60 | 50.32 |

## 3. Efecto medio por familia

| Variante | Rapid Δ pp | Spread Δ pp | Pierce Δ pp |
|---|---:|---:|---:|
| rawFactor_minus_0.10 | -5.75 | -5.29 | -5.69 |
| rawFactor_plus_0.10 | 5.79 | 5.23 | 5.39 |
| elementOffset_minus_0.10 | -3.13 | -2.61 | -4.27 |
| elementOffset_plus_0.10 | 2.90 | 3.08 | 3.55 |
| powerShotElement_1.00 | -2.90 | -2.89 | -2.82 |
| shotUpElement_1.00 | -0.47 | 0.00 | -0.88 |
| C4_unretyped | -2.07 | -4.13 | -4.96 |
| C3_level_plus_1 | 3.06 | 3.33 | 0.00 |
| C3_level_minus_1 | -13.96 | -13.57 | -3.35 |
| motionValues_minus_10pct | -5.09 | -4.65 | -5.83 |
| motionValues_plus_10pct | 4.60 | 4.08 | 4.16 |
| coatingCapacity_10 | -4.15 | -4.30 | -4.38 |
| coatingCapacity_30 | 4.15 | 4.30 | 4.38 |
| coatingStrength_1.00 | -8.29 | -8.60 | -8.76 |
| noElementCoatings | -8.29 | -8.60 | -8.76 |
| C1_direct | 27.32 | 69.21 | 17.31 |
| C2_direct | 3.50 | 10.57 | 1.82 |
| C4_direct | -0.87 | 3.81 | — |

## 4. Cargas no disponibles

| Variante | Perfil | Carga | Máx elemental | Máx Raw | Motivo |
|---|---|---:|---:|---:|---|
| C4_direct | Rapid/Fuego | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C3_level_plus_1 | Rapid/Agua | — | — | — | shot_level_outside_1_to_5 |
| C4_direct | Rapid/Agua | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Hielo | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Trueno | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Dragon | 4 | 4 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Fuego | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Agua | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Trueno | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Dragon | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Fuego | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Agua | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Hielo | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Trueno | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Dragon | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Agua | 4 | 3 | 4 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Hielo | 4 | 3 | 4 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Hielo | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Dragon | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Trueno | 4 | 3 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Dragon | 4 | 4 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C3_level_plus_1 | Spread/Agua | — | — | — | shot_level_outside_1_to_5 |
| C3_level_plus_1 | Spread/Dragon | — | — | — | shot_level_outside_1_to_5 |
| C4_direct | Rapid/Trueno | 4 | 4 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Fuego | 4 | 4 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Hielo | 4 | 4 | 3 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Trueno | 4 | 4 | 3 | requested_charge_unavailable_in_at_least_one_build |

## 5. Interacciones observadas

- La reducción media más grande la produce `C3_level_minus_1`: -10.92 pp.
- El aumento medio más grande lo produce `C1_direct`: 38.66 pp.
- `rawFactor_minus_0.10`: media 11.84%, Δ -5.56 pp, 51/55 victorias.
- `rawFactor_plus_0.10`: media 22.88%, Δ 5.48 pp, 55/55 victorias.
- `elementOffset_minus_0.10`: media 14.15%, Δ -3.25 pp, 52/55 victorias.
- `elementOffset_plus_0.10`: media 20.54%, Δ 3.14 pp, 55/55 victorias.
- `powerShotElement_1.00`: media 14.53%, Δ -2.87 pp, 53/55 victorias.
- `shotUpElement_1.00`: media 16.99%, Δ -0.41 pp, 55/55 victorias.
- `C4_unretyped`: media 13.47%, Δ -3.60 pp, 49/54 victorias.
- `motionValues_minus_10pct`: media 12.27%, Δ -5.13 pp, 52/55 victorias.
- `motionValues_plus_10pct`: media 21.69%, Δ 4.29 pp, 55/55 victorias.
- `coatingCapacity_10`: media 13.14%, Δ -4.27 pp, 52/55 victorias.
- `coatingCapacity_30`: media 21.67%, Δ 4.27 pp, 55/55 victorias.
- `coatingStrength_1.00`: media 8.87%, Δ -8.53 pp, 45/55 victorias.
- `noElementCoatings`: media 8.87%, Δ -8.53 pp, 45/55 victorias.

Los recubrimientos, Power Shot, Shot Up, C4 y motion values modulan el resultado, pero una variante no identifica por sí sola la causa mecánica dentro del juego. Los efectos no son aditivos y no deben extrapolarse a otros paquetes.

## 6. Decisiones de diseño que no se toman

- No se modifican niveles de disparo por una sensibilidad pequeña o por una sola rama.
- No se modifican motion values sin evidencia de Recomp y sin análisis anatómico específico.
- No se cambian capacidad o multiplicadores de recubrimientos como mecánicas confirmadas.
- No se aprueba C4 sin retipar ni se cambia su tipo almacenado.
- No se convierten las variantes en excepciones por perfil o arma.

## 7. Conclusión

Las palancas principales siguen siendo Raw físico y offset elemental por etapa × familia. Las demás variables son moduladores y requieren protocolo Recomp antes de convertirse en cambios definitivos. Ninguna sensibilidad de este informe aprueba una modificación del mod.
