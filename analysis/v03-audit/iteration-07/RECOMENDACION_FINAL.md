# Recomendación final — Iteración 07

## Estado de cierre

**NO_ACCEPTABLE_PACKAGE**

Mejor compromiso de simulación: **BALANCE_B_MODERATE**. Score de calibración: **31.7171** (menor es mejor). Gates de calibración: **no superados**. Fallos: favorableLossRateLe5Pct, favorableExcessiveRateLe5Pct, profileMedianSpreadLe20PP.

Este estado no confirma el balance en MHGU Recomp y no autoriza implementar el mod.

## Comparación de candidatos

| Paquete | Score | Pérdidas fav % | Excesos % | Mediana fav pp | p10 fav pp | Neutral elemental gana % | Resistente elemental gana % | Gates |
|---|---|---|---|---|---|---|---|---|
| BALANCE_A_CONSERVATIVE | 35.9282 | 24.7849 | 35.5592 | 15.383 | -8.9608 | 9.9805 | 1.4252 | no |
| BALANCE_B_MODERATE | 31.7171 | 11.5936 | 48.5047 | 23.6063 | -1.1199 | 16.8421 | 1.9002 | no |
| BALANCE_C_AGGRESSIVE | 33.8139 | 3.3183 | 66.1614 | 33.6283 | 7.0796 | 34.191 | 2.0586 | no |

Distribución favorable completa por candidato:

| Paquete | Filas fav | Victorias | Derrotas | Victorias % | Media pp | Mediana pp | p10 pp | Mín pp | Máx pp |
|---|---|---|---|---|---|---|---|---|---|
| BALANCE_A_CONSERVATIVE | 2441 | 1836 | 605 | 75.2151 | 23.298 | 15.383 | -8.9608 | -29.4205 | 314.0018 |
| BALANCE_B_MODERATE | 2441 | 2158 | 283 | 88.4064 | 31.8932 | 23.6063 | -1.1199 | -23.2189 | 344.9864 |
| BALANCE_C_AGGRESSIVE | 2441 | 2360 | 81 | 96.6817 | 42.74 | 33.6283 | 7.0796 | -15.2455 | 359.9819 |

La referencia `V03_BASELINE` se conserva en todos los CSV; no compite como candidato I07. La validación I05 es exploratoria, no independiente: para BALANCE_B_MODERATE, pérdidas favorables 13.758% y mediana 25.2739 pp.

## 1. Qué paquete ofrece el mejor compromiso

BALANCE_B_MODERATE. Se elige por el objetivo multi-componente de calibración, no por la media global. Si no supera los gates, la recomendación es no aceptar ninguno, aunque sea el menos malo.

## 2. Qué familias y elementos mejoran

| Familia | Filas fav | Victorias % | Mediana pp | p10 pp | Máx pp |
|---|---|---|---|---|---|
| Pierce | 827 | 90.33 | 23.09 | 0.64 | 155.02 |
| Rapid | 863 | 84.47 | 19.53 | -4.10 | 262.97 |
| Spread | 751 | 90.81 | 30.26 | 1.10 | 344.99 |

| Elemento | Filas fav | Victorias % | Mediana pp | p10 pp |
|---|---|---|---|---|
| Agua | 348 | 83.62 | 24.70 | -5.57 |
| Dragon | 324 | 93.21 | 24.95 | 2.59 |
| Fuego | 439 | 97.27 | 31.90 | 7.55 |
| Hielo | 436 | 84.63 | 20.70 | -4.60 |
| Trueno | 894 | 86.02 | 19.85 | -1.62 |

| Etapa | Filas fav | Victorias % | Mediana pp | p10 pp |
|---|---|---|---|---|
| Alto_rango_proxy | 393 | 79.13 | 18.99 | -7.21 |
| Bajo_rango_proxy | 1152 | 89.84 | 24.31 | -0.18 |
| Desviante_rareza_11 | 423 | 91.73 | 25.16 | 1.75 |
| G_regular_proxy | 473 | 89.64 | 23.46 | -0.11 |

Desglose por banda de debilidad:

| Banda de debilidad | Filas fav | Victorias % | Mediana pp | p10 pp | Mín pp | Máx pp |
|---|---|---|---|---|---|---|
| clara | 1018 | 95.28 | 28.10 | 5.66 | -17.37 | 217.43 |
| moderada | 794 | 70.91 | 5.93 | -7.21 | -23.22 | 138.48 |
| muy_alta | 629 | 99.36 | 40.35 | 16.87 | -12.00 | 344.99 |

En BALANCE_B_MODERATE, la mediana moderada de 5.93 pp cae dentro de +5–+12%, pero las medianas clara (28.10 pp) y muy alta (40.35 pp) superan ampliamente sus bandas. El p10 moderado de -7.21 pp confirma que una mediana positiva no elimina las derrotas.

La dispersión de medianas por etapa es 6.1653 pp y por perfil 44.0631 pp. La etapa supera su gate, pero la inconsistencia entre perfiles lo incumple.

Estas cifras comparan el arco elemental frente a Raw en categorías A/B; no separan artificialmente la contribución de builds prácticas C.

## 3. Qué perfiles continúan perdiendo

Rapid/Trueno (60 pérdidas), Rapid/Agua (51 pérdidas), Pierce/Trueno (44 pérdidas), Pierce/Hielo (31 pérdidas), Spread/Trueno (21 pérdidas), Rapid/Hielo (19 pérdidas), Spread/Dragon (18 pérdidas), Spread/Hielo (17 pérdidas), Spread/Fuego (10 pérdidas), Rapid/Dragon (4 pérdidas), Pierce/Agua (3 pérdidas), Spread/Agua (3 pérdidas), Pierce/Fuego (2 pérdidas). El detalle por etapa, perfil, monstruo e hitzone está en los resúmenes y `RESULTADOS_SIMULACION_I07.csv`.

Las diez derrotas favorables más adversas de BALANCE_B_MODERATE en calibración son:

| Escenario | Categoría | Perfil | Monstruo | Hitzone | Carga | Δ pp |
|---|---|---|---|---|---|---|
| I07-A-P15-M40-Z12-C1 | A | Rapid/Agua | Seltas | Cuerpo (12) | 1 | -23.2189 |
| I07-A-P12-M40-Z12-C3 | A | Pierce/Hielo | Seltas | Cuerpo (12) | 3 | -19.4643 |
| I07-A-P02-M40-Z12-C2 | A | Rapid/Agua | Seltas | Cuerpo (12) | 2 | -18.4048 |
| I07-A-P16-M40-Z12-C3 | A | Rapid/Hielo | Seltas | Cuerpo (12) | 3 | -17.6986 |
| I07-A-P15-M44-Z49-C1 | A | Rapid/Agua | Giadrome | Cabeza (49) | 1 | -17.3739 |
| I07-A-P15-M116-Z910-C1 | A | Rapid/Agua | Deviljho | Pecho (910) | 1 | -17.1367 |
| I07-A-P15-M127-Z1047-C1 | A | Rapid/Agua | Alatreon | Cabeza (1047) | 1 | -17.1367 |
| I07-A-P15-M62-Z212-C1 | A | Rapid/Agua | Malfestio | Cabeza (212) | 1 | -17.1367 |
| I07-A-P02-M40-Z12-C1 | A | Rapid/Agua | Seltas | Cuerpo (12) | 1 | -16.8617 |
| I07-A-P15-M46-Z56-C1 | A | Rapid/Agua | Cephadrome | Cuerpo (56) | 1 | -16.8152 |

## 4. Dónde se producen ventajas excesivas

Pierce/Trueno (169), Rapid/Trueno (159), Spread/Agua (112), Pierce/Fuego (111), Spread/Fuego (99), Spread/Dragon (94), Rapid/Hielo (77), Spread/Hielo (75), Rapid/Dragon (52), Spread/Trueno (52), Rapid/Fuego (48), Pierce/Hielo (44), Pierce/Agua (35), Rapid/Agua (31), Pierce/Dragon (26). Un exceso significa superar la banda superior en más de 5 pp.

## 5. Qué supuestos influyen más

| Variación | Δ media pp | Δ máximo absoluto pp | Victorias % base | Victorias % variante |
|---|---|---|---|---|
| coatingStrength_1.00 | -7.7957 | 14.9316 | 80.7692 | 62.3077 |
| noElementCoatings | -7.7957 | 14.9316 | 80.7692 | 62.3077 |
| rawFactor_minus_0.10 | -5.7935 | 10.0 | 80.7692 | 63.8462 |
| chargeElementMultipliers_C3_plus_10pct | 4.1818 | 9.4566 | 80.7692 | 90.7692 |
| elementOffset_minus_0.10 | -2.9284 | 8.8339 | 80.7692 | 70.7692 |
| rawFactor_plus_0.10 | 5.495 | 8.3333 | 80.7692 | 91.5385 |
| chargeRawMultipliers_C3_plus_10pct | 4.3602 | 8.3333 | 80.7692 | 90.0 |
| coatingCapacity_10 | -3.8978 | 7.4658 | 80.7692 | 70.7692 |

Las variaciones de mayor impacto absoluto por fila son `coatingStrength_1.00`, `noElementCoatings`, `rawFactor_minus_0.10`. No implican que esos parámetros deban cambiarse; señalan dónde el modelo es más incierto.

Las sensibilidades se ejecutan sobre objetivos guardados, C3, calibración y categorías B/C. Son diagnóstico del modelo, no aprobación de MVs, cargas, recubrimientos o habilidades.

## 6. Parámetros recomendados para continuar

- Conservar la protección Raw y la identidad etapa/familia.
- Conservar como referencia el candidato B completo; no tomar solo su media.
- Mantener A/C como límites de sensibilidad, no como implementación.
- No modificar `rawFactor`, recubrimientos, Power Shot ni Shot Up sin evidencia independiente: son los supuestos con mayor impacto observado.
- Si se autoriza otra optimización, ajustar `rawFactor`/`elementOffset` por celda y reevaluar con los mismos gates; no buscar una media global positiva.
- No modificar MVs, habilidades, cargas, C4 o recubrimientos sin fundamento y verificación independiente.
- Si se abre otra iteración, corregir primero los supuestos con mayor impacto y repetir una evaluación prospectiva una sola vez.

## 7. Por qué no es definitivo

No hay mediciones Recomp, recetas MHGU verificadas, validación favorable inédita ni optimización de builds tras cambios de ranuras. Los MVs y varias constantes son supuestos. Las filas comparten monstruos y armas. La etapa por rareza es un proxy. La categoría C no es causal. Estas limitaciones impiden aprobar o implementar el balance.
