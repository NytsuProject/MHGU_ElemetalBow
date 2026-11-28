# Nuevo informe de rebalanceo: especialistas elementales y arcos físicos

**Propuesta:** v0.3 — reemplaza el modelo híbrido anterior.  
**Estado:** diseño para revisión; no se han modificado binarios ni estadísticas del juego.

## 1. Cambio de filosofía

Se elimina por completo la idea de construir arcos híbridos.

El árbol de arcos tendrá tres identidades claras:

1. **Especialistas elementales:** Rapid, Spread y Pierce con raw notablemente reducido, elemento aumentado y recubrimientos elementales. No tendrán Power Coatings.
2. **Especialistas físicos:** arcos raw puros y todos los arcos Heavy. Mantienen su raw, usan Power Coatings y no se apoyan en elemento.
3. **Blast:** seis ramas con Explosión se quedan como categoría de estado separada; no se mezclan con Fuego, Agua, Hielo, Trueno o Dragón.

Heavy deja de tener que cubrir todos los elementos. Puede conservar un valor elemental testimonial por identidad del arma, pero no debe ser una opción de build elemental.

La tercera carga sigue definiendo el tipo del arco. Si existe una cuarta carga, debe conservar ese mismo tipo; se conserva el nivel numérico de la cuarta carga.

## 2. Cobertura real del inventario

La selección se basa en la tercera carga del último nivel de cada rama, no en la cuarta carga original.

| Tipo de arco | Raw puro | Fuego | Agua | Hielo | Trueno | Dragón | Blast | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Rapid | 18 | 1 | 4 | 5 | 3 | 4 | 2 | 37 |
| Spread | 11 | 4 | 4 | 4 | 2 | 2 | 3 | 30 |
| Pierce | 11 | 3 | 1 | 4 | 5 | 4 | 1 | 29 |
| Heavy | 6 | 2 | 1 | 0 | 1 | 1 | 0 | 11 |

Los cinco elementos normales suman **50 ramas elementales Rapid/Spread/Pierce** y **5 ramas Heavy con elemento**, que pasarán a ser físicas con elemento residual. Hay 46 ramas raw sin elemento y 6 ramas Blast, que se mantienen separadas.

La combinación Heavy/Hielo no existe hoy, pero no la vamos a crear: Heavy será una familia física. Para mejorar variedad elemental, la prioridad será ampliar combinaciones dentro de Rapid, Spread y Pierce, sobre todo Pierce/Agua, que solo tiene una rama.

## 3. Nueva regla de estadísticas

### 3.1 Especialistas elementales Rapid, Spread y Pierce

Todos los arcos con Fuego, Agua, Hielo, Trueno o Dragón y cuya tercera carga sea Rapid, Spread o Pierce reciben:

- **Raw: ×0.70** (−30%) en todos los niveles de esa rama.
- Elemento: se aumenta según el valor elemental de la mejora final de la rama:

| Elemento final de la rama | Multiplicador elemental |
|---|---:|
| 20 o menos | ×2.00 |
| 21–30 | ×1.75 |
| 31–40 | ×1.50 |
| Más de 40 | ×1.30 |

El multiplicador de elemento se decide una vez usando la última mejora y se aplica a todos los niveles de esa rama. Así, la progresión no cambia de regla entre niveles.

Los valores finales se redondean al entero más cercano (mitades hacia arriba). La afinidad, defensa, ranuras y niveles de carga se conservan en este pase.

El corte de raw es deliberadamente mayor que en la propuesta anterior. El arco elemental ya no debe conservar suficiente raw como para ser una alternativa competitiva en una build que ignora el elemento. El aumento elemental también es mayor, sobre todo en armas cuyo elemento original era bajo.

### 3.2 Arcos Heavy: físicos

Todos los arcos cuya tercera carga sea Heavy pasan a la familia física:

- Raw: **×1.00**, sin reducción.
- Si ya son raw puros, elemento permanece en 0.
- Si tenían Fuego/Agua/Trueno/Dragón, su campo elemental queda en un valor testimonial de **3** (en la escala del archivo), sin convertirlos en builds elementales.
- No reciben Element Coating Lv. 1 ni Lv. 2.
- Tienen acceso a Power Coating Lv. 1 y Lv. 2 de acuerdo con la progresión.

Ejemplos de Heavy:

| Arco | Antes raw/elemento | Después raw/elemento |
|---|---:|---:|
| Gigantomachy (Fuego) | 310 / 15 | **310 / 3** |
| Diamante Arc (Fuego) | 330 / 18 | **330 / 3** |
| Beyond the Firmaments (Agua) | 330 / 40 | **330 / 3** |
| Archbeast Avatar (Trueno) | 330 / 20 | **330 / 3** |
| Snowdrift (Dragón) | 330 / 12 | **330 / 3** |

Esto resuelve el caso de Beyond the Firmaments: ya no tendrá 330 raw y 40 de elemento. Será un Heavy físico de 330 raw, con elemento residual y Power Coatings.

### 3.3 Raw puro

Los arcos sin elemento mantienen raw y elemento sin cambios. Se les completa el acceso a Power Coating Lv. 2 cuando corresponda a su etapa de progreso.

| Identidad raw | Arco | Antes | Después |
|---|---|---:|---:|
| Rapid | Tigrex Vibrissa | 360 / 0 | **360 / 0** |
| Spread | Wildwood Kalifabra | 350 / 0 | **350 / 0** |
| Pierce | Ursa Major | 340 / 0 | **340 / 0** |
| Heavy | Chthonic Maelstrom | 340 / 0 | **340 / 0** |

### 3.4 Blast

Las seis ramas de Explosión no se consideran arcos elementales normales. Se conserva su valor de Blast y se revisan como una especialidad de estado aparte. No reciben el aumento de Fuego/Agua/Hielo/Trueno/Dragón ni Element Coatings.

## 4. Ejemplos de los 15 perfiles elementales

La siguiente tabla muestra un representante real por cada combinación de los cinco elementos normales con Rapid, Spread y Pierce. Los números son los campos exportados del dataset, no daño por impacto.

La cuarta carga cambia de tipo para coincidir con la tercera; su nivel se conserva.

### Rapid

| Elemento | Arco | Antes raw/elem | Después raw/elem | Cuarta carga antes → después |
|---|---|---:|---:|---|
| Fuego | Ashen Vainglory | 300 / 26 | **210 / 46** | Heavy 5 → Rapid 5 |
| Agua | Elysian Manna | 260 / 32 | **182 / 48** | Rapid 5 → Rapid 5 |
| Hielo | Hamal Bow | 360 / 30 | **252 / 53** | Heavy 4 → Rapid 4 |
| Trueno | Ultrasonic | 270 / 33 | **189 / 50** | Spread 4 → Rapid 4 |
| Dragón | Fullpelt Bow | 260 / 32 | **182 / 48** | Spread 4 → Rapid 4 |

### Spread

| Elemento | Arco | Antes raw/elem | Después raw/elem | Cuarta carga antes → después |
|---|---|---:|---:|---|
| Fuego | Great Kut-Ku Stave | 270 / 25 | **189 / 44** | Pierce 4 → Spread 4 |
| Agua | Kingpincer Warbow | 260 / 26 | **182 / 46** | Spread 4 → Spread 4 |
| Hielo | Heavensfall | 250 / 26 | **175 / 46** | Pierce 3 → Spread 3 |
| Trueno | Khezu Que C'est | 260 / 26 | **182 / 46** | Rapid 4 → Spread 4 |
| Dragón | Amber Arc Valanga | 270 / 20 | **189 / 40** | Pierce 3 → Spread 3 |

### Pierce

| Elemento | Arco | Antes raw/elem | Después raw/elem | Cuarta carga antes → después |
|---|---|---:|---:|---|
| Fuego | Rubescent Saule | 300 / 22 | **210 / 39** | Pierce 4 → Pierce 4 |
| Agua | Drothdymion | 300 / 24 | **210 / 42** | Pierce 4 → Pierce 4 |
| Hielo | Altheos Incanonis | 280 / 26 | **196 / 46** | Rapid 3 → Pierce 3 |
| Trueno | Arko Du (Y) | 260 / 34 | **182 / 51** | Pierce 4 → Pierce 4 |
| Dragón | Daora's Toxotes | 270 / 25 | **189 / 44** | Rapid 4 → Pierce 4 |

Con esto hay un perfil elemental de cada elemento para Rapid, Spread y Pierce. No se fuerza una identidad elemental Heavy.

## 5. Power Shots: aumentar solo su componente elemental

Aquí separo tres cosas distintas:

- **Power Coating:** recubrimiento físico, no se aumenta.
- **Shot/Charge elemental normal:** sus multiplicadores conocidos por carga se conservan: 0.70, 0.85, 1.00 y 1.125.
- **Power Shot / follow-up (剛射):** esta es la acción cuyo componente elemental quiero elevar.

Propuesta:

- Aplicar **×1.10 relativo al coeficiente elemental actual** del Power Shot/follow-up.
- No modificar motion values raw, número de flechas, consumo de stamina ni distancia crítica.
- No aplicar este bono al arco Heavy físico ni a disparos Blast.

En Valor hay coeficientes separados para sus Power Shots. El README de MHGU-Rebalanced-Mod documenta un par 1.0 + 1.3 como punto de partida y un cambio comunitario a 0.6 + 0.8. Como ejemplo, aplicar ×1.10 relativo a 1.0 + 1.3 produciría 1.10 + 1.43. No asumiré que esos números son los del binario actual de Recomp hasta localizar su campo real.

**Precaución técnica:** el mod comunitario explica que su “ailment modifier” afecta tanto elemento como estados. No quiero subir veneno, parálisis, sueño, agotamiento o Blast accidentalmente. El ×1.10 debe aplicarse solo al daño elemental. Si el campo encontrado mezcla elemento y estado, no se modificará directamente: habrá que separar ese cálculo o dejar el bono del Power Shot fuera de v0.3.

## 6. Habilidades de armadura

Conservamos los multiplicadores físicos que dan valor a las builds raw. Añadimos un beneficio elemental pequeño a las tres especialidades elementales:

| Habilidad | Raw que se conserva | Bono elemental nuevo |
|---|---:|---:|
| Normal/Rapid Up | ×1.10 | ×1.05 para arco elemental Rapid |
| Pierce Up | ×1.10 | ×1.05 para arco elemental Pierce |
| Pellet/Spread Up | ×1.30 | ×1.05 para arco elemental Spread |
| Heavy Up | ×1.10 | Ninguno; Heavy se especializa en raw |

El ×1.05 se aplica solo cuando la habilidad coincide con la tercera carga del arco. No se copia el ×1.30 físico de Spread al elemento.

Se mantienen sin cambios:

- Element Atk Up y los cinco ataques elementales específicos.
- Critical Element.
- Attack Up (S/M/L).
- Focus, Load Up y habilidades de resistencia.
- Los puntos de habilidad que traen las piezas de armadura.

No redistribuiremos puntos de las armaduras en esta fase. El ajuste está en el efecto de la habilidad, no en cambiar las piezas que la otorgan.

## 7. Recubrimientos: familias mutuamente excluyentes

| Familia | Power Lv. 1 | Power Lv. 2 | Element Lv. 1 | Element Lv. 2 |
|---|---|---|---|---|
| Especialista elemental Rapid/Spread/Pierce | No | No | Sí | Sí |
| Raw puro Rapid/Spread/Pierce | Sí | Sí | No | No |
| Heavy físico | Sí | Sí | No | No |
| Blast | Sí, según la rama | Sí, según la rama | No | No |

Element Coating Lv. 1 y Lv. 2 pasan de 20 a **50 usos**. Sus multiplicadores permanecen en ×1.35 y ×1.50. Power Coating conserva 50 usos y sus multiplicadores actuales.

Los desbloqueos se mantienen ordenados por progresión: no se entregará todo el recubrimiento de nivel 2 a cada arco desde la primera mejora. Se reemplaza la familia de recubrimiento que no corresponde, pero se conserva el momento de progreso en que aparecen los niveles altos.

## 8. Ejemplo durante toda la progresión

La rama Ashen tiene siete niveles. Su mejora final tiene 26 de Fuego, así que todos sus niveles reciben raw ×0.70 y elemento ×1.75.

| Nivel | Nombre | Antes raw/elem | Después raw/elem | Cargas 3/4 después |
|---:|---|---:|---:|---|
| 1 | Ashen Wrath | 150 / 10 | **105 / 18** | Rapid 3 / Rapid 4 |
| 2 | Ashen Wrath | 170 / 15 | **119 / 26** | Rapid 3 / Rapid 4 |
| 3 | Ashen Wrath | 200 / 20 | **140 / 35** | Rapid 3 / Rapid 4 |
| 4 | Ashen Pride | 220 / 25 | **154 / 44** | Rapid 4 / Rapid 4 |
| 5 | Ashen Pride | 270 / 26 | **189 / 46** | Rapid 4 / Rapid 5 |
| 6 | Ashen Pride | 280 / 26 | **196 / 46** | Rapid 4 / Rapid 5 |
| 7 | Ashen Vainglory | 300 / 26 | **210 / 46** | Rapid 4 / Rapid 5 |

La rama no se vuelve elemental solo al final: cada mejora va ganando elemento mientras pierde raw proporcionalmente. Load Up da una cuarta carga Rapid, no una flecha Heavy.

En la rama raw Petrified Bow, los 11 niveles mantienen exactamente sus valores de raw y elemento (70→320 raw y 0 elemento). Solo cambia el tipo de cuarta carga de Spread a Rapid, siguiendo la tercera carga.

## 9. Límites y exclusiones

- No habrá una familia de arcos híbridos.
- No se tocará globalmente el hitzone elemental de los monstruos en esta versión.
- No se aumentará el raw global de los arcos.
- No se aumentarán los motion values físicos base de las flechas.
- No se cambiarán valores de Blast en este pase.
- El elemento residual Heavy no tendrá recubrimiento elemental ni sinergia elemental de Shot Up.
- Las cifras son un punto de partida de balance; no representan simulaciones, DPS contra monstruos ni una garantía de equilibrio.

## 10. Fuentes mecánicas

- [MHXX Bow reference — Kuroyonhon](https://kuroyonhon.com/mhxx/memo/15.php): tipos, cargas, modificadores elementales por carga, Power Shot y movimientos de estilos. La tabla confirma 0.70/0.85/1.00/1.125 como modificadores elementales de carga.
- [Laxaria — MHGen Bow Damage Calculation](https://laxgg.blogspot.com/p/mhgen-damage-calculation-motion-values.html): separación de daño raw y elemental, función de recubrimientos y número de impactos.
- [MHGU Rebalanced Mod](https://github.com/Potobc/MHGU-Rebalanced-Mod): precedente de capacidad 50 para Element Coating y de ajustes a Valor Power Shots. Se usa como referencia comunitaria, no como medición independiente de Recomp.
- [Kiranico — MHGU Skills](https://mhgu.kiranico.com/skill): nombres y umbrales de habilidades de tipo de disparo.
- [CAPCOM — Bow Manual](https://game.capcom.com/manual/MH_Gen/en/page-123.html): función de los cuatro tipos de flecha.

## 11. Procedencia de los datos

Los ejemplos se han calculado a partir de la extracción aportada `datos_juego.rar`, concretamente `arcos/arcos_niveles.csv`. Hay 735 registros reales en 107 ramas. Los valores se muestran en la escala de los campos exportados; no se han normalizado ni convertido a daño final.
