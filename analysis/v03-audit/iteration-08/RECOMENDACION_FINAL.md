# Recomendación final — Iteración 08

## Estado de cierre

**NO_ACCEPTABLE_PACKAGE**

Mejor compromiso de simulación: **BALANCE_B_MODERATE**. Score de calibración: **46.8623** (menor es mejor). Gates superados: **no**. Fallos: favorableExcessiveRateLe5Pct, profileMedianSpreadLe20PP.

Este estado no certifica MHGU Recomp y no autoriza implementar el mod.

## Respuestas directas

1. **¿El filtro anterior sesgaba los resultados?** sí, el filtro subestimaba la ventaja elemental favorable en la mediana ponderada. La comparación usa la mediana de medianas por monstruo, no el conteo bruto de filas.
2. **¿Cuántas zonas adicionales se incorporaron?** 402 hitzones con Disparo <45; 282 tienen al menos un elemento ≥15 y 74 monstruos tenían una zona favorable excluida.
3. **¿Qué cambió en los perfiles?** Se muestran los 15 perfiles por separado; no se compensa automáticamente ningún perfil débil.
4. **¿Qué paquete ofrece el mejor compromiso?** BALANCE_B_MODERATE, según el score multi-componente de calibración y la selección ponderada por monstruo. La recomendación I07 de no aceptar ningún paquete se mantiene.
5. **¿Qué paquete satisface los gates?** ninguno.
6. **¿Qué perfiles continúan perdiendo?** Rapid/Agua (13.7931%), Pierce/Hielo (6.4516%), Pierce/Trueno (4.5455%), Rapid/Trueno (4.5455%), Spread/Trueno (4.5455%), Pierce/Agua (3.4483%), Rapid/Hielo (3.2258%), Spread/Hielo (3.2258%).
7. **¿Qué perfiles tienen ventaja excesiva?** Pierce/Dragon (100.0%), Pierce/Fuego (100.0%), Rapid/Dragon (100.0%), Rapid/Hielo (100.0%), Rapid/Trueno (100.0%), Spread/Agua (100.0%), Spread/Dragon (100.0%), Spread/Fuego (100.0%), Spread/Hielo (100.0%), Rapid/Fuego (97.2222%), Pierce/Trueno (95.4545%), Pierce/Hielo (93.5484%), Spread/Trueno (93.1818%), Pierce/Agua (93.1034%), Rapid/Agua (89.6552%).
8. **¿Raw sigue competitivo en neutral/resistente?** En BALANCE_B_MODERATE, el elemental gana 48.6928% de unidades monstruo neutrales y 0.0% de resistentes; Raw gana 51.1438% y 100.0%, respectivamente. Los empates son 0.1634% y 0.0%, y no se atribuyen a Raw.
9. **¿Qué limitaciones siguen sin resolverse?** No hay mediciones Recomp; MVs, carga, distancia, críticos, coatings y Power Shot elemental siguen siendo supuestos; C no es causal; validation no es independiente; las recetas MHGU no están verificadas.
10. **¿Qué paso técnico debe seguir?** Medir casos controlados en MHGU Recomp y auditar el modelo antes de otra optimización o implementación. No elevar multiplicadores para corregir resultados simulados.

## Comparación de paquetes — muestra principal, calibración, ponderación por monstruo

| Paquete | Score | Pérdidas fav % | Excesos % | Mediana pp | p10 pp | p90 pp | Elemental gana neutral % | Elemental gana resistente % | Dispersión perfiles pp | Dispersión etapas pp | Monstruos | Gates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V03_BASELINE | 52.3226 | 23.7805 | 90.6504 | 28.5629 | -13.2689 | 114.0249 | 12.5817 | 0.0 | 58.9156 | 15.9824 | 60 | no |
| BALANCE_A_CONSERVATIVE | 47.0232 | 5.8943 | 95.5285 | 46.7641 | 6.6391 | 135.0999 | 34.4771 | 0.0 | 67.5183 | 10.5731 | 60 | no |
| BALANCE_B_MODERATE | 46.8623 | 3.0488 | 97.3577 | 56.3246 | 13.8692 | 148.5055 | 48.6928 | 0.0 | 68.6447 | 10.1258 | 60 | no |
| BALANCE_C_AGGRESSIVE | 48.7539 | 0.813 | 98.5772 | 69.1085 | 24.0345 | 165.7186 | 71.8954 | 0.0 | 74.1632 | 10.8556 | 60 | no |

`V03_BASELINE` es referencia y no compite como candidato. La jerarquía se decide por score y gates, no por porcentaje de victorias.

## I07 frente a I08 — BALANCE_B_MODERATE, A/B, calibración

| Métrica | I07 | I08 representante | I08 todas | Δ filtro | Δ ampliación |
|---|---|---|---|---|---|
| Escenarios favorables | 2441 | 3387 | 11046 | 946.0 | 7659.0 |
| Victorias elementales favorables | 340 | 470 | 477 | 130.0 | 7.0 |
| Derrotas elementales favorables | 35 | 22 | 15 | -13.0 | -7.0 |
| Pérdidas favorables % | 9.3333 | 4.4715 | 3.0488 | -4.8618 | -1.4227 |
| Mediana favorable pp | 20.7835 | 46.3329 | 56.3246 | 25.5494 | 9.9917 |
| p10 favorable pp | 1.6799 | 7.2273 | 13.8692 | 5.5474 | 6.6419 |
| Excesos favorables % | 85.0667 | 92.4797 | 97.3577 | 7.413 | 4.878 |
| Dispersión perfiles pp | 31.3291 | 52.8089 | 68.6447 | 21.4798 | 15.8358 |

Los escenarios coincidentes de REP y ALL tienen daño idéntico; ALL cubre además exactamente todos los escenarios publicados por I07. Por tanto, las diferencias agregadas proceden del muestreo de hitzones, no de cambios de población, modelo, armas o parámetros. El delta de la muestra representativa incluye el nuevo conjunto elegible y posibles cambios de zona representante; el delta de todas las hitzones añade la ampliación del muestreo.

## Cambios de mediana favorable por perfil

| Perfil | Mediana I07 pp | Mediana representante pp | Δ filtro pp | Mediana todas pp | Δ muestreo pp |
|---|---|---|---|---|---|
| Pierce/Agua | 20.0466 | 47.0199 | 26.9733 | 63.837 | 16.8171 |
| Pierce/Dragon | 14.5146 | 38.617 | 24.1024 | 75.6745 | 37.0575 |
| Pierce/Fuego | 31.6043 | 57.97 | 26.3657 | 62.5799 | 4.6099 |
| Pierce/Hielo | 11.2832 | 44.6864 | 33.4032 | 48.9868 | 4.3004 |
| Pierce/Trueno | 20.9188 | 35.2848 | 14.366 | 48.5063 | 13.2215 |
| Rapid/Agua | 8.9875 | 27.6411 | 18.6536 | 34.8584 | 7.2173 |
| Rapid/Dragon | 19.2645 | 44.1958 | 24.9313 | 83.88 | 39.6842 |
| Rapid/Fuego | 19.7958 | 39.1409 | 19.3451 | 48.864 | 9.7231 |
| Rapid/Hielo | 26.1709 | 66.3649 | 40.194 | 62.2862 | -4.0787 |
| Rapid/Trueno | 13.9489 | 23.3113 | 9.3624 | 44.1546 | 20.8433 |
| Spread/Agua | 40.3166 | 76.1202 | 35.8036 | 103.5031 | 27.3829 |
| Spread/Dragon | 20.4706 | 50.9168 | 30.4462 | 89.0666 | 38.1498 |
| Spread/Fuego | 24.2174 | 48.8291 | 24.6117 | 58.5042 | 9.6751 |
| Spread/Hielo | 23.3242 | 54.6496 | 31.3254 | 52.2691 | -2.3805 |
| Spread/Trueno | 19.9387 | 31.7297 | 11.791 | 44.4602 | 12.7305 |

## Perfiles elementales — BALANCE_B_MODERATE, categoría A, favorable, muestra principal

| Perfil | Monstruos | Victorias % | Mediana monstruo pp | p10 pp | p90 pp | Mín pp | Máx pp | Derrota mediana % | Alguna pérdida % | Algún exceso % |
|---|---|---|---|---|---|---|---|---|---|---|
| Pierce/Agua | 29 | 96.5517 | 63.837 | 8.3962 | 118.6001 | -7.3135 | 190.5952 | 3.4483 | 10.3448 | 93.1034 |
| Pierce/Dragon | 24 | 100.0 | 75.6745 | 18.2782 | 426.6667 | 2.439 | 426.6667 | 0.0 | 0.0 | 100.0 |
| Pierce/Fuego | 36 | 100.0 | 62.5799 | 25.5187 | 105.2386 | 11.2368 | 168.3451 | 0.0 | 13.8889 | 100.0 |
| Pierce/Hielo | 31 | 93.5484 | 48.9868 | 8.3444 | 155.964 | -14.152 | 204.499 | 6.4516 | 41.9355 | 93.5484 |
| Pierce/Trueno | 44 | 95.4545 | 48.5063 | 17.5364 | 127.9658 | -8.0 | 535.2941 | 4.5455 | 29.5455 | 95.4545 |
| Rapid/Agua | 29 | 86.2069 | 34.8584 | -4.1076 | 69.419 | -16.3717 | 125.9907 | 13.7931 | 75.8621 | 89.6552 |
| Rapid/Dragon | 24 | 100.0 | 83.88 | 23.8025 | 483.7925 | 5.1794 | 483.7925 | 0.0 | 8.3333 | 100.0 |
| Rapid/Fuego | 36 | 100.0 | 48.864 | 22.7544 | 80.5343 | 5.5105 | 148.5207 | 0.0 | 5.5556 | 97.2222 |
| Rapid/Hielo | 31 | 96.7742 | 62.2862 | 21.7352 | 199.2624 | -5.9723 | 260.5539 | 3.2258 | 41.9355 | 100.0 |
| Rapid/Trueno | 44 | 95.4545 | 44.1546 | 8.4707 | 110.8755 | -11.1582 | 409.5156 | 4.5455 | 47.7273 | 100.0 |
| Spread/Agua | 29 | 100.0 | 103.5031 | 27.0142 | 175.3876 | 0.5003 | 297.4072 | 0.0 | 10.3448 | 100.0 |
| Spread/Dragon | 24 | 100.0 | 89.0666 | 24.9891 | 499.1018 | 5.1349 | 499.1018 | 0.0 | 41.6667 | 100.0 |
| Spread/Fuego | 36 | 100.0 | 58.5042 | 23.6686 | 98.7821 | 6.7842 | 210.392 | 0.0 | 25.0 | 100.0 |
| Spread/Hielo | 31 | 96.7742 | 52.2691 | 17.9233 | 177.2486 | -1.2425 | 229.9383 | 3.2258 | 38.7097 | 100.0 |
| Spread/Trueno | 44 | 95.4545 | 44.4602 | 13.173 | 125.533 | -12.0907 | 582.4074 | 4.5455 | 20.4545 | 93.1818 |

## Etapa × familia — BALANCE_B_MODERATE

| Etapa | Familia | Unidades monstruo | Victorias % | Mediana pp | p10 pp | Máx pp |
|---|---|---|---|---|---|---|
| Alto_rango_proxy | Pierce | 44 | 95.4545 | 45.6878 | 11.9364 | 505.2632 |
| Alto_rango_proxy | Rapid | 60 | 91.6667 | 38.112 | 1.3706 | 265.2893 |
| Alto_rango_proxy | Spread | 55 | 100.0 | 95.3994 | 30.5773 | 441.1943 |
| Bajo_rango_proxy | Pierce | 164 | 97.561 | 55.0117 | 14.0411 | 501.5789 |
| Bajo_rango_proxy | Rapid | 164 | 96.9512 | 60.7786 | 16.7601 | 471.4286 |
| Bajo_rango_proxy | Spread | 133 | 96.9925 | 56.5217 | 13.0273 | 582.4074 |
| Desviante_rareza_11 | Pierce | 111 | 97.2973 | 53.7406 | 15.2473 | 566.6667 |
| Desviante_rareza_11 | Rapid | 44 | 97.7273 | 57.8736 | 21.2604 | 409.5156 |
| G_regular_proxy | Rapid | 68 | 94.1176 | 36.1396 | 3.6532 | 507.0215 |
| G_regular_proxy | Spread | 120 | 99.1667 | 76.5678 | 19.9745 | 584.0237 |

## Elementos — BALANCE_B_MODERATE

| Elemento | Unidades monstruo | Victorias % | Mediana pp | p10 pp | Máx pp |
|---|---|---|---|---|---|
| Agua | 87 | 94.2529 | 53.8462 | 8.1037 | 297.4072 |
| Dragon | 72 | 100.0 | 80.5795 | 18.9898 | 499.1018 |
| Fuego | 108 | 100.0 | 57.1039 | 21.0993 | 210.392 |
| Hielo | 93 | 95.6989 | 57.8822 | 17.9233 | 260.5539 |
| Trueno | 132 | 95.4545 | 45.6549 | 13.173 | 582.4074 |

## Bandas de debilidad — BALANCE_B_MODERATE

| Perfil | Banda | Unidades monstruo | Victorias % | Mediana pp | p10 pp | p90 pp |
|---|---|---|---|---|---|---|
| Pierce/Agua | clara | 20 | 100.0 | 69.9309 | 22.6388 | 136.1299 |
| Pierce/Agua | moderada | 24 | 95.8333 | 37.4484 | 6.3552 | 78.5513 |
| Pierce/Agua | muy_alta | 9 | 100.0 | 83.4797 | 32.2387 | 746.6667 |
| Pierce/Dragon | clara | 11 | 100.0 | 82.9574 | 39.6731 | 134.375 |
| Pierce/Dragon | moderada | 14 | 100.0 | 43.7512 | 9.3849 | 97.9504 |
| Pierce/Dragon | muy_alta | 11 | 100.0 | 107.6613 | 37.561 | 426.6667 |
| Pierce/Fuego | clara | 26 | 100.0 | 66.6504 | 23.0643 | 137.8251 |
| Pierce/Fuego | moderada | 28 | 100.0 | 43.7674 | 19.8807 | 103.7381 |
| Pierce/Fuego | muy_alta | 14 | 100.0 | 56.6341 | 26.6294 | 262.3463 |
| Pierce/Hielo | clara | 21 | 100.0 | 83.81 | 18.5852 | 204.499 |
| Pierce/Hielo | moderada | 26 | 80.7692 | 27.666 | -6.1004 | 84.6617 |
| Pierce/Hielo | muy_alta | 6 | 100.0 | 40.6533 | 31.1506 | 144.9561 |
| Pierce/Trueno | clara | 31 | 100.0 | 48.4029 | 16.1951 | 105.2323 |
| Pierce/Trueno | moderada | 37 | 94.5946 | 33.5526 | 8.7092 | 87.5 |
| Pierce/Trueno | muy_alta | 14 | 100.0 | 95.9323 | 28.8461 | 302.9412 |
| Rapid/Agua | clara | 20 | 95.0 | 41.393 | 10.9575 | 99.4177 |
| Rapid/Agua | moderada | 24 | 79.1667 | 13.2499 | -4.5483 | 53.1784 |
| Rapid/Agua | muy_alta | 9 | 100.0 | 53.0943 | 18.3828 | 609.3276 |
| Rapid/Dragon | clara | 11 | 100.0 | 91.872 | 44.3179 | 152.7268 |
| Rapid/Dragon | moderada | 14 | 100.0 | 48.3021 | 13.3035 | 121.6388 |
| Rapid/Dragon | muy_alta | 11 | 100.0 | 121.9589 | 43.7156 | 483.7925 |
| Rapid/Fuego | clara | 26 | 100.0 | 57.0371 | 14.8953 | 100.2416 |
| Rapid/Fuego | moderada | 28 | 100.0 | 32.1241 | 14.741 | 67.2515 |
| Rapid/Fuego | muy_alta | 14 | 100.0 | 46.5039 | 16.8872 | 184.8641 |
| Rapid/Hielo | clara | 21 | 100.0 | 116.0098 | 30.2762 | 260.5539 |
| Rapid/Hielo | moderada | 26 | 88.4615 | 40.2046 | 2.6092 | 115.8781 |
| Rapid/Hielo | muy_alta | 6 | 100.0 | 62.3252 | 49.4594 | 193.4237 |
| Rapid/Trueno | clara | 31 | 93.5484 | 47.9297 | 7.6204 | 106.2588 |
| Rapid/Trueno | moderada | 37 | 94.5946 | 26.1167 | 4.5613 | 70.0535 |
| Rapid/Trueno | muy_alta | 14 | 100.0 | 77.4003 | 17.493 | 255.6895 |
| Spread/Agua | clara | 20 | 100.0 | 119.7678 | 45.1157 | 205.8039 |
| Spread/Agua | moderada | 24 | 100.0 | 64.8335 | 21.4747 | 133.897 |
| Spread/Agua | muy_alta | 9 | 100.0 | 155.1764 | 57.759 | 1104.8861 |
| Spread/Dragon | clara | 11 | 100.0 | 96.6216 | 50.6335 | 146.3158 |
| Spread/Dragon | moderada | 14 | 100.0 | 50.7284 | 13.3114 | 122.1139 |
| Spread/Dragon | muy_alta | 11 | 100.0 | 131.5985 | 50.8104 | 499.1018 |
| Spread/Fuego | clara | 26 | 100.0 | 73.3332 | 18.0196 | 122.8179 |
| Spread/Fuego | moderada | 28 | 100.0 | 39.7727 | 14.1579 | 83.8212 |
| Spread/Fuego | muy_alta | 14 | 100.0 | 55.4749 | 20.7835 | 249.5683 |
| Spread/Hielo | clara | 21 | 100.0 | 98.5984 | 27.7307 | 229.9383 |
| Spread/Hielo | moderada | 26 | 96.1538 | 34.6683 | 4.9941 | 92.1143 |
| Spread/Hielo | muy_alta | 6 | 100.0 | 51.7374 | 43.5661 | 172.99 |
| Spread/Trueno | clara | 31 | 93.5484 | 45.6639 | 13.1034 | 117.3722 |
| Spread/Trueno | moderada | 37 | 94.5946 | 31.5315 | 6.6088 | 82.199 |
| Spread/Trueno | muy_alta | 14 | 100.0 | 97.5804 | 25.5459 | 323.7918 |

En las tablas de etapa, elemento y banda, «unidades monstruo» cuenta unidades de ponderación perfil × monstruo × objetivo, con las dimensiones de cada tabla; no equivale al número de monstruos independientes. La tabla de perfiles sí usa un monstruo por perfil y objetivo.

## Lectura causal

Las tablas identifican resultados de simulación. Una pérdida puede deberse a bajo componente físico, baja contribución elemental, poca debilidad, perfil de disparo, estadísticas del arco o limitación del modelo; esas causas no se afirman sin evidencia adicional. La clasificación por hitzone permanece visible para localizar el fenómeno.
