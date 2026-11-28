# Comparación entre iteraciones — Iteración 04

Fecha: 2026-11-28.  
Estado: comparación de escenarios locales; no es validación dentro del juego.

## 1. Qué es comparable

El catálogo favorable de 762 filas es la comparación más limpia entre Iteración 03 e Iteración 04: mismas claves, monstruos, hitzones, builds de modalidad B y 60 liberaciones. El daño elemental del integral coincide exactamente en las 762 claves; la diferencia máxima de porcentaje es 0,0005 puntos por redondeo.

Las rutas anatómicas no son directamente comparables sin corregir el fallback. Iteración 03 reutilizaba la zona objetivo como `defaultHitzoneId`; Iteración 04 exige una zona visible del monstruo evaluado. El objetivo fijo no cambia. Los valores corregidos se usan para evaluar E/F/G y los históricos se conservan para explicar la evolución.

## 2. Catálogo favorable: 762 hitzones

| Origen | Paquete | Victorias | Media | Mínimo | Máximo |
|---|---|---:|---:|---:|---:|
| I03 | v0.3 | 339/762 | −2,1450% | −54,7653% | +111,6667% |
| I03 | Conservador | 402/762 | +4,0017% | −52,3100% | +120,6250% |
| I03 | Especialización elemental | 443/762 | +10,8945% | −50,5990% | +144,1667% |
| I03 | Recubrimientos y eficiencia | 462/762 | +14,1362% | −49,6320% | +154,0625% |
| I03 | Integral | 573/762 | +33,6592% | −41,6710% | +203,2292% |
| I04 | E — equilibrio por familia | 490/762 | +10,8006% | −39,5134% | +106,4583% |
| I04 | F — equilibrio por progresión | 552/762 | +25,1451% | −41,0758% | +157,7083% |
| I04 | G — integración | 608/762 | +20,4546% | −30,7343% | +112,7083% |

Ningún paquete cumple la regla de victoria en todas las filas favorables. G tiene la mejor cobertura global y el mejor mínimo, pero su media sigue por encima de las bandas en Spread/Pierce y Rapid continúa con 128 derrotas.

## 3. Familias: Integral I03 frente a E/F/G

| Familia | Integral: victorias/media | E: victorias/media | F: victorias/media | G: victorias/media |
|---|---:|---:|---:|---:|
| Rapid | 80/254; −7,5712% | 54/254; −11,6090% | 53/254; −13,6435% | 126/254; +2,5809% |
| Spread | 239/254; +43,3676% | 204/254; +19,5382% | 245/254; +36,3862% | 230/254; +26,4633% |
| Pierce | 254/254; +65,1813% | 232/254; +24,4725% | 254/254; +52,6925% | 252/254; +32,3194% |

E controla mejor el exceso, pero empeora Rapid. F no actúa por familia en este catálogo. G es el único que deja la media Rapid positiva, aunque su mediana es −1,3572% y su p10 −18,1808%.

## 4. Objetivo fijo y ruta del integral

| Escenario | Modalidad | Histórico I03 | Runner I04 corregido |
|---|---|---:|---:|
| Objetivo fijo | A | 15/15; +70,471% | 15/15; +70,4709% |
| Objetivo fijo | B | 13/15; +55,083% | 13/15; +55,0834% |
| Ruta anatómica | A | 15/15; +74,248% | 15/15; +69,2404% |
| Ruta anatómica | B | 13/15; +60,359% | 13/15; +56,2762% |

La coincidencia del objetivo fijo confirma que la corrección de rutas no alteró el cálculo de daño base. En la ruta corregida, Rapid/Trueno sigue siendo una derrota, con −2,7353% en G; el integral conserva dos derrotas.

## 5. Progresión: histórico frente a corregido

| Etapa | Integral histórico | Integral corregido |
|---|---:|---:|
| Bajo rango | 14/14; +38,91% | 13/14; +34,7907% |
| Alto rango | 5/5; +20,59% | 5/5; +17,6317% |
| G regular | 5/6; +11,76% | 5/6; +8,7794% |
| Desviante | 4/4; +27,99% | 3/4; +24,9549% |
| Total ruta | 28/29; +28,6275% | 26/29; +25,0940% |

El total medio sí cambia de forma material: pasa de +28,6275% a +25,0940%, unos 3,53 puntos porcentuales menos. También cambia la composición de victorias y derrotas. Esto demuestra por qué una media global no basta.

Comparación de E/F/G en ruta:

| Paquete | Victorias/29 | Media | Peor mínimo |
|---|---:|---:|---:|
| v0.3 | 7/29 | −7,8234% | −30,4749% |
| Integral I03 (runner I04 corregido) | 26/29 | +25,0940% | −7,4429% |
| E | 17/29 | +5,7275% | −16,9680% |
| F | 25/29 | +17,1203% | −8,5571% |
| G | 22/29 | +15,5282% | −12,7900% |

F es la mejor referencia de progresión. G no supera a F y concentra sus pérdidas en Spread de Bajo/G regular y Pierce/Trueno de Desviante.

## 6. Neutral y resistente

Raw gana 900/900 comparaciones en todos los paquetes.

| Paquete | Ventaja media de Raw |
|---|---:|
| v0.3 | 53,3584% |
| Integral I03 | 43,3862% |
| E | 37,1244% |
| F | 33,2112% |
| G | 30,3144% |

E/F/G acercan más el daño elemental en objetivos neutrales, pero no eliminan la utilidad de Raw. No se debe interpretar esto como un defecto: es coherente con la filosofía generalista de Raw.

## 7. Mejoras metodológicas de Iteración 04

1. Diagnóstico causal antes de elegir parámetros, con descomposición física/elemental y ablaciones.
2. Configuración por familia, etapa, elemento, perfil y arma con orden de resolución explícito.
3. Split determinista por monstruo: 69 monstruos de calibración y 25 de validación; ninguna hitzone de un monstruo cruza el split.
4. Parámetros seleccionados solo con calibración y reporte separado de validación.
5. Corrección del fallback de rutas para impedir zonas de otro monstruo.
6. Separación de objetivo fijo/ruta en sensibilidades y validación de identidades únicas.
7. Corrección de la atribución de sensibilidades: cada variante C1–C4 usa ahora la configuración real de su paquete.
8. Preservación de salidas anteriores y checkpoints ante cada corrección.
9. Distinción explícita entre igual gasto de ranuras, equivalencia de habilidades y fabricabilidad.

## 8. Qué no ha mejorado

- Ningún paquete respeta las tres bandas de ventaja deseadas.
- Rapid sigue sin ser sistemáticamente competitivo en el catálogo.
- Spread y Pierce mantienen excesos en claras y muy altas.
- La pantalla de progresión deja 1 perfil sin pareja en Bajo, 10 en Alto, 9 en G regular y 11 en Desviante; no cubre las 60 combinaciones etapa/perfil.
- Las 29 parejas de progresión no son equivalentes en habilidades.
- No hay curvas de mejora, recetas completas ni validación de recubrimientos/cargas en Recomp.
- Las sensibilidades de carga no miden cadencia, stamina ni viabilidad real de la secuencia.

## 9. Conclusión comparativa

Iteración 04 mejora la atribución y el control de exceso, pero no produce un balance final. G es el mejor punto de partida global; F es la mejor referencia de progresión; E es la mejor referencia de contención. La próxima iteración debe combinar esas leyes por etapa × familia y revisar ramas concretas antes de volver a ajustar multiplicadores globales.
