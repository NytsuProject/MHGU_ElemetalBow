# Balance por familia — Iteración 04

Fecha: 2026-11-28.  
Estado: candidatos experimentales; ningún paquete está aprobado para implementar.

## 1. Pregunta y evidencia

Se pregunta si los ajustes por familia corrigen el déficit de Rapid sin aumentar el exceso de Spread y Pierce. La evidencia principal es `results/RESULTADOS_PAQUETES_EFG.csv`, generada por `scripts/run_iteration_04.py`.

Cada paquete se reevaluó sobre las mismas 762 hitzones favorables de Iteración 03, con las 15 builds de modalidad B, 60 liberaciones e igual gasto de ranuras. Igual gasto no significa habilidades equivalentes. Las bandas son: moderada +5% a +12%, clara +10% a +20% y muy alta +15% a +25%.

## 2. Parámetros que separan a las familias

| Paquete | Rapid | Spread | Pierce |
|---|---|---|---|
| E | `rawFactor` 1,00; `elementOffset` +0,30 | `rawFactor` 1,00; `elementOffset` −0,20 | `rawFactor` 0,90; `elementOffset` −0,20 |
| F | No separa familias; aplica etapa | No separa familias; aplica etapa | No separa familias; aplica etapa |
| G, catálogo | `rawFactor` 1,00; offset efectivo +0,50 | `rawFactor` 1,00; offset −0,40, salvo Dragón −0,30 | `rawFactor` 0,90; offset −0,40 |
| G, progresión | `rawFactor` 1,10; offset +0,70 | `rawFactor` 1,10; offset −0,20, salvo Dragón −0,10 | `rawFactor` 1,00; offset −0,20 |

`elementOffset` se suma al factor de banda elemental del modelo; no es un porcentaje directo de daño. En el catálogo, la etapa de las builds es `G_builds`, por lo que los deltas de etapa de G no se aplican allí. En progresión sí se aplican sobre familia y perfil.

## 3. Resultado completo por familia

| Paquete | Familia | Victorias/254 | Media | Mediana | p10 | p90 | Mínimo |
|---|---|---:|---:|---:|---:|---:|---:|
| v0.3 | Rapid | 7 | −32,2013% | −35,4353% | −47,5778% | −14,5976% | −54,7653% |
| v0.3 | Spread | 139 | +6,3275% | +2,1891% | −21,9926% | +40,5265% | −31,3697% |
| v0.3 | Pierce | 193 | +19,4389% | +14,5540% | −6,6594% | +51,4581% | −20,1149% |
| I03 integral | Rapid | 80 | −7,5712% | −11,7592% | −29,4241% | +18,9882% | −41,6710% |
| I03 integral | Spread | 239 | +43,3676% | +37,8735% | +3,4808% | +93,2460% | −12,8130% |
| I03 integral | Pierce | 254 | +65,1813% | +57,6042% | +24,9198% | +112,8169% | +5,1724% |
| E | Rapid | 54 | −11,6090% | −14,7058% | −29,2748% | +10,4148% | −39,5134% |
| E | Spread | 204 | +19,5382% | +15,6349% | −6,2635% | +49,3651% | −14,6784% |
| E | Pierce | 232 | +24,4725% | +18,1395% | +2,1705% | +53,0245% | −8,9080% |
| F | Rapid | 53 | −13,6435% | −17,0038% | −30,6078% | +8,8699% | −41,0758% |
| F | Spread | 245 | +36,3862% | +31,5603% | +3,2980% | +74,3651% | −9,0820% |
| F | Pierce | 254 | +52,6925% | +47,7011% | +22,1705% | +89,2648% | +9,5402% |
| G | Rapid | 126 | +2,5809% | −1,3572% | −18,1808% | +28,1058% | −30,7343% |
| G | Spread | 230 | +26,4633% | +23,4127% | +1,3679% | +57,3031% | −9,2784% |
| G | Pierce | 252 | +32,3194% | +26,5625% | +10,5747% | +60,9046% | −0,6322% |

F no corrige familias en este barrido porque su configuración actúa por etapa y las builds del catálogo usan `G_builds`. Su resultado global no debe interpretarse como un efecto de progresión.

## 4. Bandas de debilidad

| Paquete | Familia | Moderada: victorias, media | Clara: victorias, media | Muy alta: victorias, media |
|---|---|---:|---:|---:|
| I03 integral | Rapid | 0/95; −25,0704% | 37/105; −4,7076% | 43/54; +17,6466% |
| I03 integral | Spread | 80/95; +15,2785% | 105/105; +49,3029% | 54/54; +81,2425% |
| I03 integral | Pierce | 95/95; +33,3098% | 105/105; +72,1130% | 54/54; +107,7732% |
| E | Rapid | 0/95; −25,2843% | 19/105; −9,4851% | 35/54; +8,3197% |
| E | Spread | 49/95; +2,2138% | 101/105; +23,3076% | 54/54; +42,6869% |
| E | Pierce | 74/95; +6,9789% | 104/105; +28,1649% | 54/54; +48,0684% |
| F | Rapid | 0/95; −26,8129% | 18/105; −11,7064% | 35/54; +5,7582% |
| F | Spread | 86/95; +13,6450% | 105/105; +41,2698% | 54/54; +66,8979% |
| F | Pierce | 95/95; +29,0141% | 105/105; +57,7562% | 54/54; +84,5027% |
| G | Rapid | 1/95; −13,9749% | 73/105; +5,3005% | 52/54; +26,4187% |
| G | Spread | 74/95; +8,9977% | 102/105; +30,1167% | 54/54; +50,0863% |
| G | Pierce | 93/95; +15,0027% | 105/105; +35,9499% | 54/54; +55,7249% |

Ningún paquete coloca las tres familias dentro de sus intervalos. G es el único con media Rapid positiva, pero su mediana sigue negativa y falla casi todas las debilidades moderadas. Spread y Pierce conservan excesos importantes en claras y muy altas.

## 5. Lectura por familia

### Rapid

El integral redujo el déficit, pero dejó 174 derrotas. E empeora Rapid porque compensa el menor elemento con factores comunes de Power Shot, Shot Up y recubrimiento más bajos que I03. F tampoco actúa sobre familia en el catálogo.

G mejora Rapid hasta 126/254 y +2,5809%, pero:

- Solo 1/95 victorias en moderadas, con −13,9749% medio.
- 73/105 en claras, pero +5,3005% queda por debajo del mínimo deseado de +10%.
- 52/54 en muy altas, con +26,4187%, ligeramente por encima de +25%.
- p10 −18,1808% y mínimo −30,7343%.

Por tanto, G no hace competitivo a Rapid de forma sistemática. La siguiente iteración debe probar palancas físicas o de motion value específicas de Rapid, no otro aumento elemental global.

### Spread

E es el que más reduce la magnitud: +19,5382% medio y 204/254 victorias. G conserva 230/254, pero sube a +26,4633%. En moderadas, la media de G está dentro del intervalo; en claras y muy altas la supera ampliamente. Además, 21/95 moderadas siguen siendo derrotas.

Spread necesita reducir el exceso sin perder cobertura. Su problema no se resuelve solo bajando recubrimientos: el diagnóstico mostró +11,8247% medio incluso sin recubrimientos elementales.

### Pierce

E acerca Pierce a +24,4725%, pero deja 22 derrotas. F y G recuperan casi toda la cobertura con +52,6925% y +32,3194%, respectivamente. G supera el techo de diseño en las tres bandas y todavía pierde dos filas favorables.

Pierce debe tratarse por separado de Spread. Su ventaja resiste la ablación de C4 y recubrimientos, por lo que reducir solo elemento no garantiza eliminar el exceso.

## 6. Descomposición física/elemental del integral

| Familia | Contribución física | Contribución elemental | Participación elemental en la build elemental |
|---|---:|---:|---:|
| Rapid | −66,8521 pp | +59,1432 pp | 62,4686% |
| Spread | −50,8600 pp | +94,4052 pp | 64,0399% |
| Pierce | −44,9058 pp | +110,1563 pp | 65,0219% |

Las contribuciones son expectativas de componentes. El total aplica truncado por impacto sobre su suma, por lo que no tienen por qué cuadrar exactamente con el porcentaje total.

La pérdida física de Rapid no queda compensada por su ganancia elemental. Spread y Pierce obtienen una ganancia elemental mucho mayor. Esta diferencia justifica ámbitos separados, pero no autoriza un multiplicador único.

## 7. Conclusión

- **E** es el mejor control del exceso, pero no resuelve Rapid y pierde demasiadas filas.
- **F** no es un paquete de familia; sirve para estudiar progresión.
- **G** ofrece la mejor cobertura global y la única media Rapid positiva, pero no cumple las bandas ni la victoria sistemática.
- Ninguno debe implementarse. G es el punto de partida más útil para una nueva iteración, no un balance final.

La lectura detallada por elemento está en `BALANCE_POR_ELEMENTO.md`; la progresión, en `BALANCE_PROGRESION.md`.
