# Análisis de sensibilidad — Modelo v5

Fecha: 2026-11-28.  
Estado: sensibilidades locales una a una; no son un factorial completo ni pruebas de mecánicas de Recomp.

## 1. Método

Cada variante parte de `I05_selected` y cambia un solo factor sobre las mismas 29 parejas. Se comparan filas favorables de objetivo fijo y ruta; C1/C2/C4 directos usan solo objetivo fijo porque la ruta I05 está construida para C3. Los deltas son puntos porcentuales frente a la fila de referencia C3. No se seleccionaron parámetros con estas variantes.

La configuración base contiene 5 celdas que cumplen el núcleo de aceptación, 4 parciales, 1 fallida y 2 sin arco elemental en el proxy. Las sensibilidades no corrigen ni ocultan esos estados.

## 2. Efecto global

| Variante | n | Victorias | Derrotas | Media % | Δ medio pp | Mín % | Máx % |
|---|---:|---:|---:|---:|---:|---:|---:|
| rawFactor_minus_0.10 | 55.00 | 48.00 | 7.00 | 9.80 | -5.46 | -8.56 | 36.64 |
| rawFactor_plus_0.10 | 55.00 | 55.00 | 0.00 | 20.64 | 5.39 | 0.65 | 49.40 |
| elementOffset_minus_0.10 | 55.00 | 49.00 | 6.00 | 12.05 | -3.20 | -5.24 | 35.14 |
| elementOffset_plus_0.10 | 55.00 | 53.00 | 2.00 | 18.34 | 3.09 | -2.50 | 47.90 |
| powerShotElement_1.00 | 55.00 | 50.00 | 5.00 | 12.43 | -2.82 | -6.42 | 38.14 |
| shotUpElement_1.00 | 55.00 | 52.00 | 3.00 | 14.84 | -0.41 | -4.16 | 42.64 |
| C4_unretyped | 54.00 | 49.00 | 5.00 | 13.47 | -1.67 | -21.98 | 54.44 |
| C3_level_plus_1 | 49.00 | 46.00 | 3.00 | 16.01 | 1.64 | -4.97 | 44.57 |
| C3_level_minus_1 | 55.00 | 50.00 | 5.00 | 15.66 | 0.41 | -4.06 | 58.32 |
| motionValues_minus_10pct | 55.00 | 53.00 | 2.00 | 23.42 | 8.17 | -2.24 | 60.88 |
| motionValues_plus_10pct | 55.00 | 47.00 | 8.00 | 11.85 | -3.40 | -6.10 | 37.80 |
| coatingCapacity_10 | 55.00 | 49.00 | 6.00 | 11.07 | -4.18 | -7.21 | 36.64 |
| coatingCapacity_30 | 55.00 | 53.00 | 2.00 | 19.43 | 4.18 | -1.10 | 48.65 |
| coatingStrength_1.00 | 55.00 | 43.00 | 12.00 | 6.88 | -8.37 | -10.27 | 30.63 |
| noElementCoatings | 55.00 | 43.00 | 12.00 | 6.88 | -8.37 | -10.27 | 30.63 |
| C1_direct | 29.00 | 28.00 | 1.00 | 55.92 | 40.16 | -13.65 | 187.39 |
| C2_direct | 29.00 | 27.00 | 2.00 | 22.68 | 6.92 | -6.11 | 53.91 |
| C4_direct | 5.00 | 2.00 | 3.00 | 8.38 | -0.92 | -5.35 | 26.69 |

## 3. Efecto medio por familia

| Variante | Rapid Δ pp | Spread Δ pp | Pierce Δ pp |
|---|---:|---:|---:|
| rawFactor_minus_0.10 | -5.64 | -5.10 | -5.69 |
| rawFactor_plus_0.10 | 5.72 | 5.05 | 5.39 |
| elementOffset_minus_0.10 | -3.08 | -2.52 | -4.27 |
| elementOffset_plus_0.10 | 2.89 | 2.94 | 3.55 |
| powerShotElement_1.00 | -2.87 | -2.77 | -2.82 |
| shotUpElement_1.00 | -0.47 | 0.00 | -0.88 |
| C4_unretyped | -0.63 | -0.16 | -4.96 |
| C3_level_plus_1 | 0.74 | 4.18 | 0.00 |
| C3_level_minus_1 | -2.70 | 3.80 | 0.03 |
| motionValues_minus_10pct | 8.13 | 9.60 | 6.33 |
| motionValues_plus_10pct | -3.20 | -0.07 | -8.10 |
| coatingCapacity_10 | -4.10 | -4.12 | -4.38 |
| coatingCapacity_30 | 4.10 | 4.12 | 4.38 |
| coatingStrength_1.00 | -8.20 | -8.24 | -8.76 |
| noElementCoatings | -8.20 | -8.24 | -8.76 |
| C1_direct | 27.00 | 73.89 | 17.31 |
| C2_direct | 3.18 | 15.24 | 1.82 |
| C4_direct | 10.47 | -3.77 | — |

## 4. Cargas no disponibles

| Variante | Perfil | Carga | Máx elemental | Máx Raw | Motivo |
|---|---|---:|---:|---:|---|
| C4_direct | Rapid/Fuego | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C3_level_plus_1 | Rapid/Agua | — | — | — | shot_level_outside_1_to_5 |
| C4_direct | Rapid/Agua | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Hielo | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Trueno | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Dragon | 4.00 | 4.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Fuego | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Agua | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Trueno | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Dragon | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Fuego | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Agua | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Hielo | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Trueno | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Dragon | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Agua | 4.00 | 3.00 | 4.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Hielo | 4.00 | 3.00 | 4.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Hielo | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Spread/Dragon | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Trueno | 4.00 | 3.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Rapid/Dragon | 4.00 | 4.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C3_level_plus_1 | Spread/Agua | — | — | — | shot_level_outside_1_to_5 |
| C3_level_plus_1 | Spread/Dragon | — | — | — | shot_level_outside_1_to_5 |
| C4_direct | Rapid/Trueno | 4.00 | 4.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Fuego | 4.00 | 4.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Hielo | 4.00 | 4.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |
| C4_direct | Pierce/Trueno | 4.00 | 4.00 | 3.00 | requested_charge_unavailable_in_at_least_one_build |

## 5. Interacciones observadas

- La reducción media más grande la produce `coatingStrength_1.00`: -8.37 pp.
- El aumento medio más grande lo produce `C1_direct`: 40.16 pp.
- `rawFactor_minus_0.10`: media 9.80%, Δ -5.46 pp, 48/55 victorias.
- `rawFactor_plus_0.10`: media 20.64%, Δ 5.39 pp, 55/55 victorias.
- `elementOffset_minus_0.10`: media 12.05%, Δ -3.20 pp, 49/55 victorias.
- `elementOffset_plus_0.10`: media 18.34%, Δ 3.09 pp, 53/55 victorias.
- `powerShotElement_1.00`: media 12.43%, Δ -2.82 pp, 50/55 victorias.
- `shotUpElement_1.00`: media 14.84%, Δ -0.41 pp, 52/55 victorias.
- `C4_unretyped`: media 13.47%, Δ -1.67 pp, 49/54 victorias.
- `motionValues_minus_10pct`: media 23.42%, Δ 8.17 pp, 53/55 victorias.
- `motionValues_plus_10pct`: media 11.85%, Δ -3.40 pp, 47/55 victorias.
- `coatingCapacity_10`: media 11.07%, Δ -4.18 pp, 49/55 victorias.
- `coatingCapacity_30`: media 19.43%, Δ 4.18 pp, 53/55 victorias.
- `coatingStrength_1.00`: media 6.88%, Δ -8.37 pp, 43/55 victorias.
- `noElementCoatings`: media 6.88%, Δ -8.37 pp, 43/55 victorias.

Los recubrimientos, Power Shot, Shot Up, C4 y motion values modulan el resultado, pero una variante no identifica por sí sola la causa mecánica dentro del juego. Los efectos no son aditivos y no deben extrapolarse a otros paquetes.

## 6. Decisiones de diseño que no se toman

- No se modifican niveles de disparo por una sensibilidad pequeña o por una sola rama.
- No se modifican motion values sin evidencia de Recomp y sin análisis anatómico específico.
- No se cambian capacidad o multiplicadores de recubrimientos como mecánicas confirmadas.
- No se aprueba C4 sin retipar ni se cambia su tipo almacenado.
- No se convierten las variantes en excepciones por perfil o arma.

## 7. Conclusión

Las palancas principales siguen siendo Raw físico y offset elemental por etapa × familia. Las demás variables son moduladores y requieren protocolo Recomp antes de convertirse en cambios definitivos. Ninguna sensibilidad de este informe aprueba una modificación del mod.
