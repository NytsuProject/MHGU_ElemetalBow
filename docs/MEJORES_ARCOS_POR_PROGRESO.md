# Mejores arcos por progresión — balance v0.3

**Alcance:** recomendaciones para Rango Bajo (LR), Rango Alto (HR) y Rango G (G), aplicando los multiplicadores propuestos en el diseño v0.3.  
**Estado:** ranking de planificación; no es una prueba de DPS ni un balance medido dentro del juego.

## 1. Reglas aplicadas para calcular las estadísticas

Se aplican los valores definidos en `docs/DISENO_BALANCE.md`:

### Especialistas elementales Rapid, Spread y Pierce

- Raw: **×0.70**.
- Elemento según el valor elemental de la mejora final de la rama:

| Elemento final | Factor elemental |
|---|---:|
| ≤20 | ×2.00 |
| 21–30 | ×1.75 |
| 31–40 | ×1.50 |
| >40 | ×1.30 |

El factor se determina mirando la última mejora de la rama y se aplica también a los niveles anteriores. Se redondea al entero más cercano, con mitades hacia arriba.

### Raw y Heavy físicos

- Arcos Raw puros: raw sin cambios, elemento 0.
- Heavy: raw sin cambios; si tenía uno de los cinco elementos normales, se convierte en elemento testimonial 3. No cuenta como arco elemental.
- Blast se mantiene separado de los cinco elementos normales.

### Identidad de disparo

La tercera carga define el tipo del arco. La cuarta carga toma ese mismo tipo, conservando su nivel numérico. Por ejemplo, Rapid 3 + Heavy 4 pasa a Rapid 3 + Rapid 4.

## 2. Cómo se eligió el mejor arco de cada casilla

Para cada combinación elemental se priorizó:
1. valor elemental después del rebalanceo;
2. nivel del disparo en la tercera carga (como indicador práctico de cuántos impactos/hits aporta ese patrón);
3. raw después del ajuste y afinidad para desempatar.

Para builds raw se consideró el raw, la afinidad y el nivel de la tercera carga. Cuando hay un compromiso claro, incluyo una segunda opción.

**Importante:** esto es una clasificación práctica para orientar la progresión, no un cálculo exacto de daño. No incluye hitzones, motion values completos, distancia crítica, skills concretas, Critical Element, Power Shots ni tiempos reales de caza. El multiplicador elemental propuesto de Power Shot tampoco está incluido en las columnas de estadísticas.

## 3. Rango Bajo (LR)

### Especialistas elementales

| Elemento | Tipo | Mejor arco disponible en el tramo | Antes raw/elemento | Después raw/elemento | Tercera carga |
|---|---|---|---:|---:|---|
| Fuego | Rapid | Ashen Wrath (mejora 1) | 150 / 10 | **105 / 18** | Rapid 3 |
| Fuego | Spread | Queen Blaster (mejora 2) | 150 / 11 | **105 / 22** | Spread 3 |
| Fuego | Pierce | Prominence Bow (mejora 1) | 130 / 10 | **91 / 18** | Pierce 3 |
| Agua | Rapid | Blessed Rain (mejora 2) | 140 / 15 | **98 / 23** | Rapid 4 |
| Agua | Spread | Daimyo's Warbow (mejora 2) | 130 / 17 | **91 / 30** | Spread 2 |
| Agua | Pierce | Spongia Bow (mejora 1) | 100 / 10 | **70 / 18** | Pierce 2 |
| Hielo | Rapid | Blango Fur Bow (mejora 3) | 130 / 21 | **91 / 32** | Rapid 3 |
| Hielo | Spread | **No hay opción elemental LR identificada** | — | — | — |
| Hielo | Pierce | Giant's Bow (mejora 2) | 170 / 15 | **119 / 26** | Pierce 3 |
| Trueno | Rapid | Sonic Bow (mejora 3) | 130 / 19 | **91 / 29** | Rapid 3 |
| Trueno | Spread | Khezu Bow (mejora 3) | 120 / 14 | **84 / 25** | Spread 2 |
| Trueno | Pierce | Usurper's Rumble (mejora 1) | 130 / 14 | **91 / 25** | Pierce 3 |
| Dragón | Rapid | Skeletal Bow (mejora 2) | 200 / 12 | **140 / 21** | Rapid 2 |
| Dragón | Spread | Entbehrung (mejora 1) | 140 / 12 | **98 / 21** | Spread 3 |
| Dragón | Pierce | Polar Avian Bow (mejora 1) | 170 / 14 | **119 / 28** | Pierce 4 |

En LR no hay un arco elemental Hielo/Spread en el inventario actual. Esa combinación aparece más adelante; no conviene fabricar artificialmente una opción temprana cambiando una rama que no tiene esa identidad.

### Arcos raw de LR

| Tipo | Recomendación | Raw | Afinidad | Tercera carga | Alternativa / comentario |
|---|---|---:|---:|---|---|
| Rapid | Crow Bow | **150** | +10% | Rapid 3 | Rudra Bow tiene 190 raw, pero Rapid 2 y -20% de afinidad |
| Spread | Chaotic Rapture | **260** | 0% | Spread 3 | Buena opción física temprana |
| Pierce | Arachnid Bow | **130** | +20% | Pierce 4 | Bamboo Taketori tiene más raw (180), pero Pierce 2 y -30% |
| Heavy | Yekla Arc | **150** | 0% | Heavy 3 | Opción física Heavy temprana |

## 4. Rango Alto (HR)

### Especialistas elementales

| Elemento | Tipo | Mejor arco disponible en el tramo | Antes raw/elemento | Después raw/elemento | Tercera carga |
|---|---|---|---:|---:|---|
| Fuego | Rapid | Ashen Pride (mejora 4) | 220 / 25 | **154 / 44** | Rapid 4 |
| Fuego | Spread | Artemis Moonmaker (mejora 3) | 220 / 24 | **154 / 36** | Spread 4 |
| Fuego | Pierce | Nera's Flight (mejora 10) | 220 / 20 | **154 / 30** | Pierce 4 |
| Agua | Rapid | Heaven's Manna (mejora 4) | 180 / 30 | **126 / 45** | Rapid 4 |
| Agua | Spread | Stonefist Greatbow (mejora 10) | 210 / 17 | **147 / 34** | Spread 4 |
| Agua | Pierce | Porifera Bow (mejora 5) | 200 / 18 | **140 / 32** | Pierce 3 |
| Hielo | Rapid | Scarfskin Bow (mejora 6) | 210 / 30 | **147 / 45** | Rapid 4 |
| Hielo | Spread | Ukanlos Skyflier (mejora 4) | 320 / 12 | **224 / 24** | Spread 4 |
| Hielo | Pierce | Colossus's Bow (mejora 4) | 210 / 25 | **147 / 44** | Pierce 4 |
| Trueno | Rapid | Sonic Resonator (mejora 6) | 210 / 25 | **147 / 38** | Rapid 4 |
| Trueno | Spread | Galvanized Core (mejora 6) | 240 / 25 | **168 / 44** | Spread 4 |
| Trueno | Pierce | Dark Lightning (mejora 5) | 240 / 26 | **168 / 46** | Pierce 4 |
| Dragón | Rapid | Akantor Chaos Bow (mejora 3) | 230 / 16 | **161 / 28** | Rapid 4 |
| Dragón | Spread | Angelbreath (mejora 4) | 250 / 16 | **175 / 32** | Spread 5 |
| Dragón | Pierce | Benighted Bow (mejora 4) | 200 / 18 | **140 / 36** | Pierce 4 |

**Lectura del tramo HR:** aquí ya aparecen opciones con cargas 4 y 5 más consistentes. En Hielo/Rapid, Scarfskin Bow es la recomendación equilibrada: Heaven's Glaze tiene más elemento por impacto, pero solo Rapid 2 y mucho menos raw.

### Arcos raw de HR

| Tipo | Recomendación | Raw | Afinidad | Tercera carga | Comentario |
|---|---|---:|---:|---|---|
| Rapid | Kama Sedition | **280** | +20% | Rapid 4 | Buen punto de equilibrio raw/afinidad |
| Spread | Frozen Solstice | **310** | +30% | Spread 4 | Muy buena opción física para HR |
| Pierce | Night Flight | **250** | +40% | Pierce 4 | Destaca por afinidad positiva |
| Heavy | Hunter's Proudbow | **250** | 0% | Heavy 4 | Mejor opción Heavy raw de este tramo |

## 5. Rango G

### Especialistas elementales

| Elemento | Tipo | Mejor arco G recomendado | Antes raw/elemento | Después raw/elemento | Tercera carga |
|---|---|---|---:|---:|---|
| Fuego | Rapid | Ashen Vainglory | 300 / 26 | **210 / 46** | Rapid 4 |
| Fuego | Spread | Hecate Moonsculptor | 260 / 32 | **182 / 48** | Spread 4 |
| Fuego | Pierce | Firewaltz Bow | 270 / 31 | **189 / 47** | Pierce 4 |
| Agua | Rapid | Elysian Manna | 260 / 32 | **182 / 48** | Rapid 5 |
| Agua | Spread | Heedful Elizabeth | 250 / 30 | **175 / 53** | Spread 5 |
| Agua | Pierce | Drothdymion | 300 / 24 | **210 / 42** | Pierce 4 |
| Hielo | Rapid | Fullpelt Bow | 260 / 32 | **182 / 48** | Rapid 4 |
| Hielo | Spread | Amber Arc Valanga | 270 / 20 | **189 / 40** | Spread 3 |
| Hielo | Pierce | Daora's Toxotes | 270 / 25 | **189 / 44** | Pierce 5 |
| Trueno | Rapid | Ultrasonic | 270 / 33 | **189 / 50** | Rapid 4 |
| Trueno | Spread | Khezu Que C'est | 260 / 26 | **182 / 46** | Spread 4 |
| Trueno | Pierce | Arko Du (Y) | 260 / 34 | **182 / 51** | Pierce 4 |
| Dragón | Rapid | Triumph and Testament | 300 / 35 | **210 / 53** | Rapid 4 |
| Dragón | Spread | Heavensfall | 250 / 26 | **175 / 46** | Spread 5 |
| Dragón | Pierce | Altheos Incanonis | 280 / 26 | **196 / 46** | Pierce 5 |

**Alternativa relevante — Hielo/Pierce:** Behemoth's Bow termina en 280 raw y 28 de Hielo; con v0.3 quedaría **196 / 49**, Pierce 4. Daora's Toxotes queda en **189 / 44**, Pierce 5 y +20% de afinidad. Daora ofrece un patrón de impactos más favorable para el criterio elemental de esta lista; Behemoth's Bow ofrece más elemento por impacto y algo más de raw. Ambos merecen conservarse como opciones.

### Arcos raw de G

| Tipo | Recomendación | Raw | Afinidad | Tercera carga | Alternativa / comentario |
|---|---|---:|---:|---|---|
| Rapid | Scylla Webdart | **320** | +30% | Rapid 5 | Grimclaw Roar tiene 360 raw, pero -20% de afinidad y Rapid 5 |
| Spread | Wildwood Kalifabra | **350** | 0% | Spread 4 | Aged Bow llega a 380 raw y Spread 5, pero tiene -70% de afinidad |
| Pierce | Houyi | **410** | -25% | Pierce 5 | Rustrazor Striker tiene 350 raw, 0% y Pierce 5 |
| Heavy | Harbinger's Battlebow | **350** | 0% | Heavy 5 | Referencia física Heavy de G |

**Raw Spread G:** Wildwood Kalifabra es la opción más limpia para una build física. Aged Bow es un arma de techo raw más alto, pero su -70% de afinidad obliga a invertir mucho en corregirla. No la pondría como recomendación general sin conocer la build.

## 6. Qué cambia con este ranking

### Elementales

- En LR hay opciones para casi todas las combinaciones, pero falta Hielo/Spread.
- En HR ya se puede elegir una ruta por cada uno de los cinco elementos y los tres tipos Rapid/Spread/Pierce.
- En G los especialistas reciben el mayor salto de elemento, pero pierden el 30% de raw.
- La elección cambia según el tipo de disparo: Rapid/Spread/Pierce tienen volumen de impactos distinto; por eso no se debe mirar únicamente el número elemental.

### Raw y Heavy

- Se mantienen las cuatro rutas raw: Rapid, Spread, Pierce y Heavy.
- Heavy se trata como físico en los tres tramos. Si una rama Heavy tenía elemento, se queda en 3 como valor testimonial y no recibe Element Coatings.
- Las opciones raw no sufren la reducción de raw ×0.70.

## 7. Advertencias sobre interpretación y datos

1. **No es un ranking de DPS medido.** Es una selección por estadísticas de arma y nivel de disparo, no una simulación de daño ni una comparación contra todos los hitzones.
2. **Rango basado en recetas.** La separación LR/HR/G se obtuvo siguiendo las recetas de creación/mejora y los materiales de rango reconocible, no usando la rareza como sustituto. Algunos materiales de eventos/Deviants y ciertos objetos sin sufijo de rango pueden mover un punto de desbloqueo; las filas cercanas a esos límites deben confirmarse en la herrería antes de congelar la lista.
3. **Corrección de nombres de elemento.** Hay discrepancias entre las etiquetas del CSV extraído y las fichas de armas de Kiranico. Ejemplos: Fullpelt Bow aparece como Hielo en Kiranico, Hamal Bow como Dragón y Arko Du (W) como Hielo. Para esta selección se usa la asignación de elemento de las fichas de armas de Kiranico, manteniendo las estadísticas de raw/elemento que corresponden a cada nivel. Esta discrepancia debe corregirse en el mapeo de datos antes de generar el parche.
4. **Load Up.** En todos los arcos listados, la cuarta carga pasa a ser del mismo tipo que la tercera y mantiene su nivel actual. No cambia la selección del arco, pero sí elimina el cambio de especialidad al activar Load Up.
5. **Recubrimientos.** El modelo v0.3 asigna Element Coatings a Rapid/Spread/Pierce elementales y Power Coatings a raw/Heavy físicos. El momento de desbloqueo del nivel 2 debe seguir la progresión de cada rama.

## 8. Fuentes y procedencia

- [Kiranico — Bow (MHGU)](https://mhgu.kiranico.com/bow): fichas de arma, raw, elemento, cargas y recubrimientos.
- [Kiranico — Arco (MHGU, español)](https://mhgu.kiranico.com/es/bow): referencia adicional de nombres y progresión.
- [MHGU Weapon Trees](https://github.com/ArmoredRaven17/mhgu-weapon-trees): árbol de mejoras y niveles de las armas.
- [MHGU Collection Tracker](https://github.com/ArmoredRaven17/mhgu-collection-tracker): datos estructurados de estadísticas y recetas usados para revisar la progresión por nivel.
- Datos locales del proyecto: `datos_juego.rar`, especialmente `arcos/arcos_niveles.csv` (735 registros reales).

Este documento es una guía de selección para la propuesta v0.3. No significa que estos valores se hayan aplicado al juego ni que la clasificación de desbloqueo haya sido probada dentro de Recomp.
