# Informe de ejemplo: cómo se reflejaría el rebalanceo

**Versión:** propuesta de diseño v0.2  
**Estado:** ejemplos calculados desde la extracción aportada; no son cambios instalados ni daño por impacto medido.

## Resumen ejecutivo

Este ejemplo enseña cómo quedarían las mejoras finales de una muestra de cada combinación elemental/tipo de flecha, los cuatro arcos raw y dos ramas a lo largo de su progreso.

Las reglas usadas son:

1. Los arcos elementales pierden parte del raw y ganan elemento; el factor depende de la estadística elemental final de su rama.
2. Los arcos raw puros conservan raw y siguen sin elemento.
3. La tercera carga define la especialidad. Cuando existe cuarta carga, su tipo se cambia para coincidir con la tercera; el nivel numérico de la cuarta carga se conserva.
4. Los cambios de raw/elemento se aplican a todos los niveles de la rama, no solo a la mejora final.
5. Los arcos elementales priorizan recubrimientos elementales; los raw priorizan Power Coating.
6. Los cuatro skills de tipo de disparo conservan su efecto raw. Si el skill coincide con la flecha, se añade un ×1.05 al componente elemental.

**Los campos raw/elemento de las tablas son los valores exportados por el dataset del juego.** No son DPS, daño por impacto ni un cálculo contra un monstruo concreto. Los resultados de después se han redondeado al entero más cercano (mitades hacia arriba).

## 1. Multiplicadores de las armas

La categoría se determina por el valor elemental de la última mejora de la rama. El mismo factor se propaga a todos los niveles de esa rama:

| Clasificación de la rama | Raw nuevo | Elemento nuevo |
|---|---:|---:|
| Elemento final ≤18 | ×0.92 (-8%) | ×1.20 (+20%) |
| Elemento final 19–25 | ×0.92 (-8%) | ×1.12 (+12%) |
| Elemento final ≥26 | ×0.92 (-8%) | ×1.05 (+5%) |
| Excepción híbrida: raw final ≥320 y elemento final ≥20 | ×0.88 (-12%) | Se mantiene el factor elemental de su banda |

El recorte adicional para híbridos afecta, por ejemplo, a Hamal Bow, Beyond the Firmaments y Archbeast Avatar. La intención es que no mantengan raw de especialista físico y además tengan elemento alto.

No se aumentan las estadísticas de los arcos raw. Se preservan los campos de afinidad, defensa y ranuras, salvo que una revisión posterior justifique un cambio específico.

## 2. Ejemplos elementales por tipo de flecha

En cada fila, el tipo de la tercera carga es la identidad del arco. La última columna muestra la cuarta carga actual y cómo quedaría su tipo; el nivel numérico de la cuarta carga se conserva.

### Rapid

| Elemento | Arco de la última mejora | Antes raw/elem | Después raw/elem | Cuarta carga: antes → después |
|---|---|---:|---:|---|
| Fuego | Ashen Vainglory | 300 / 26 | **276 / 27** | Heavy 5 → Rapid 5 |
| Agua | Elysian Manna | 260 / 32 | **239 / 34** | Rapid 5 → Rapid 5 |
| Hielo | Triumph and Testament | 300 / 35 | **276 / 37** | Rapid 5 → Rapid 5 |
| Trueno | Ultrasonic | 270 / 33 | **248 / 35** | Spread 4 → Rapid 4 |
| Dragón | Fullpelt Bow | 260 / 32 | **239 / 34** | Spread 4 → Rapid 4 |

### Spread

| Elemento | Arco de la última mejora | Antes raw/elem | Después raw/elem | Cuarta carga: antes → después |
|---|---|---:|---:|---|
| Fuego | Hecate Moonsculptor | 260 / 32 | **239 / 34** | Heavy 5 → Spread 5 |
| Agua | Heedful Elizabeth | 250 / 30 | **230 / 32** | Pierce 5 → Spread 5 |
| Hielo | Heavensfall | 250 / 26 | **230 / 27** | Pierce 3 → Spread 3 |
| Trueno | Khezu Que C'est | 260 / 26 | **239 / 27** | Rapid 4 → Spread 4 |
| Dragón | Amber Arc Valanga | 270 / 20 | **248 / 22** | Pierce 3 → Spread 3 |

### Pierce

| Elemento | Arco de la última mejora | Antes raw/elem | Después raw/elem | Cuarta carga: antes → después |
|---|---|---:|---:|---|
| Fuego | Firewaltz Bow | 270 / 31 | **248 / 33** | Pierce 5 → Pierce 5 |
| Agua | Drothdymion | 300 / 24 | **276 / 27** | Pierce 4 → Pierce 4 |
| Hielo | Altheos Incanonis | 280 / 26 | **258 / 27** | Rapid 3 → Pierce 3 |
| Trueno | Arko Du (Y) | 260 / 34 | **239 / 36** | Pierce 4 → Pierce 4 |
| Dragón | Arko Du (W) | 240 / 33 | **221 / 35** | Rapid 4 → Pierce 4 |

### Heavy

| Elemento | Arco de la última mejora | Antes raw/elem | Después raw/elem | Cuarta carga: antes → después |
|---|---|---:|---:|---|
| Fuego | Diamante Arc | 330 / 18 | **304 / 22** | Pierce 4 → Heavy 4 |
| Agua | Beyond the Firmaments | 330 / 40 | **290 / 42** | Heavy 5 → Heavy 5 |
| Hielo | **No existe actualmente** | — | — | Se necesita crear una opción en una rama |
| Trueno | Archbeast Avatar | 330 / 20 | **290 / 22** | Pierce 4 → Heavy 4 |
| Dragón | Snowdrift | 330 / 12 | **304 / 14** | Spread 4 → Heavy 4 |

### Qué nos dice esta matriz

La extracción contiene 19 de las 20 combinaciones posibles de los cinco elementos normales por cuatro tipos de flecha. La única que falta en las mejoras finales actuales es **Heavy/Hielo**. Pierce/Agua solo tiene una rama, Drothdymion.

Hay seis arcos de Explosión (Blast), pero los mantendría fuera de esta matriz: Explosión no es uno de los cinco elementos normales y se debe balancear por separado.

### Ejemplo de híbrido que recibe un recorte de raw mayor

| Arco | Antes raw/elem | Después raw/elem | Motivo |
|---|---:|---:|---|
| Hamal Bow | 360 / 30 | **317 / 32** | Raw ≥320 y elemento ≥20: raw ×0.88, elemento ×1.05 |

Este es precisamente el tipo de arco que no queremos que conserve una build física casi equivalente a la de un raw puro mientras suma elemento de forma gratuita.

## 3. Arcos raw: uno de cada tipo

Estos arcos no reciben elemento ni reducción de raw. La cuarta carga se ajusta para coincidir con la tercera.

| Especialidad | Arco | Antes raw/elem | Después raw/elem | Cuarta carga: antes → después |
|---|---|---:|---:|---|
| Rapid | Tigrex Vibrissa | 360 / 0 | **360 / 0** | Heavy 4 → Rapid 4 |
| Spread | Wildwood Kalifabra | 350 / 0 | **350 / 0** | Pierce 4 → Spread 4 |
| Pierce | Ursa Major | 340 / 0 | **340 / 0** | Pierce 4 → Pierce 4 |
| Heavy | Hunter's Bravebow | 340 / 0 | **340 / 0** | Spread 4 → Heavy 4 |

La disponibilidad de Power Coating Lv. 2 se debe completar en arcos raw que todavía no lo tengan. Wildwood Kalifabra es un ejemplo de candidato al que le daría Power Lv. 2.

## 4. Cómo se vería durante la progresión

La tabla anterior usa la última mejora de cada rama para que las 19 combinaciones se puedan comparar. Eso **no** significa que el cambio se aplique solo al endgame.

### Ejemplo elemental: rama Fullpelt Bow (Dragón/Rapid)

La última mejora tiene 260 raw y 32 Dragón. Por tanto, toda la rama recibe raw ×0.92 y elemento ×1.05, desde la primera mejora.

| Etapa | Arco | Antes raw/Dragón | Después raw/Dragón | Tercera/cuarta carga |
|---|---|---:|---:|---|
| Inicial | Blango Fur Bow | 80 / 15 | **74 / 16** | Rapid 2 / Spread 2 → Rapid 2 / Rapid 2 |
| Intermedia | Scarfskin Bow | 160 / 24 | **147 / 25** | Rapid 3 / Spread 3 → Rapid 3 / Rapid 3 |
| Final | Fullpelt Bow | 260 / 32 | **239 / 34** | Rapid 4 / Spread 4 → Rapid 4 / Rapid 4 |

El mismo ajuste porcentual se aplica a los siete niveles de esa rama. La tabla muestra tres hitos, no únicamente esos tres registros.

### Ejemplo raw: rama Petrified Bow

| Etapa | Arco | Antes raw/elemento | Después raw/elemento | Tercera/cuarta carga |
|---|---|---:|---:|---|
| Inicial | Petrified Bow Lv. 1 | 70 / 0 | **70 / 0** | Rapid 2 / Spread 2 → Rapid 2 / Rapid 2 |
| Intermedia | Petrified Bow Lv. 6 | 160 / 0 | **160 / 0** | Rapid 3 / Spread 3 → Rapid 3 / Rapid 3 |
| Final | Sophos Bow | 320 / 0 | **320 / 0** | Rapid 4 / Spread 4 → Rapid 4 / Rapid 4 |

Así se preservan las builds raw durante todo el progreso, mientras que las ramas elementales adquieren una identidad y una curva elemental propia.

## 5. Recubrimientos: dos familias de build

La especialización también se debe notar en los recubrimientos. Mi recomendación para v0.1:

| Familia de arco | Power Lv. 1 | Power Lv. 2 | Element Lv. 1 | Element Lv. 2 |
|---|---|---|---|---|
| Raw puro | Sí | **Sí** | No | No |
| Elemental | Puede conservarse donde ya exista como opción secundaria | **No** | **Sí** | **Sí** |

No dejaría una misma arma con Power Lv. 2 y Element Lv. 2 a la vez. De esa forma, el arco elemental no puede convertirse también en la opción de Power Lv. 2 para una build raw. Los arcos puros raw conservan el acceso completo a Power Lv. 2.

Capacidad y multiplicadores:

| Recubrimiento | Capacidad actual | Capacidad propuesta | Multiplicador |
|---|---:|---:|---:|
| Power Lv. 1 | 50 | 50 | ×1.35 |
| Power Lv. 2 | 50 | 50 | ×1.50 |
| Element Lv. 1 | 20 | **50** | ×1.35 |
| Element Lv. 2 | 20 | **50** | ×1.50 |

Solo se aumenta la capacidad elemental. No se sube el multiplicador del recubrimiento: el aumento de usos ya hace más sostenible la especialización elemental. Los arcos representativos de cada elemento/tipo deben tener acceso a Element Lv. 2 cuando se justifique por progresión.

## 6. Habilidades de armadura: qué cambiaría y qué dejaría intacto

La clave es separar el multiplicador raw del elemental. En el juego original, las habilidades de tipo de flecha aumentan el poder del disparo físico; la fórmula elemental se calcula aparte y no incluye el multiplicador Shot-Type Up. Los valores de referencia publicados para raw son Rapid ×1.10, Pierce ×1.10, Spread ×1.30 y Heavy ×1.10. Las páginas de Kiranico confirman que las cuatro habilidades se activan con +10 puntos y funcionan con arco.

### Propuesta: mantener el beneficio raw y añadir un bono elemental pequeño

| Habilidad | Efecto raw que se conserva | Efecto elemental nuevo para el arco |
|---|---:|---:|
| Normal/Rapid Up | ×1.10 | ×1.05 si dispara Rapid |
| Pierce Up | ×1.10 | ×1.05 si dispara Pierce |
| Pellet/Spread Up | ×1.30 | ×1.05 si dispara Spread |
| Heavy Up | ×1.10 | ×1.05 si dispara Heavy |

No copiaría ×1.30 de Spread al elemento. Spread ya tiene varios impactos por disparo; trasladar todo su multiplicador raw al elemento podría hacer que esa familia dominara las builds elementales.

### Otras habilidades

| Habilidad | Efecto actual de referencia | Qué haría |
|---|---|---|
| Element Atk Up | ×1.10 elemento | Mantener |
| Fuego/Agua/Trueno/Hielo/Dragón +1 | +5% y +4 elemento | Mantener |
| Fuego/Agua/Trueno/Hielo/Dragón +2 | +10% y +6 elemento | Mantener |
| Critical Element | En arco, ×1.35 al elemento de los críticos | Mantener |
| Attack Up (S/M/L) | +10/+15/+20 raw | Mantener intacto |
| Load Up | Desbloquea una carga del arco | Mantener; la cuarta carga toma el tipo de la tercera |
| Focus | Reduce el tiempo de carga | Mantener intacto |

Los valores de elemento específico y Critical Element de la tabla están resumidos de documentación comunitaria de habilidades MHGU; las páginas oficiales de Kiranico confirman que esas habilidades existen y se aplican al arco. No propongo modificar esos números en la primera versión porque ya se combinan con el aumento de elemento de las armas, la nueva sinergia ×1.05 y los recubrimientos elementales.

### ¿Hay que cambiar los puntos de las piezas de armadura?

En v0.1 **no cambiaría los puntos de habilidad de cada pieza**. Cambiaría el efecto que recibe el jugador cuando activa la habilidad Shot Up. Así no alteramos piezas de armadura que pueden ser útiles para otras armas ni tenemos que rediseñar todavía todos los sets.

Si el resultado sigue favoreciendo demasiado a Attack Up en comparación con los sets elementales, la siguiente perilla sería subir moderadamente el efecto bow-only de Element Atk Up, no aumentar el raw de los arcos elementales ni tocar Attack Up para todo el juego.

El dataset actual no trae una tabla editable de armaduras y puntos por pieza, así que no se deben inventar nombres de piezas ni redistribuciones de puntos.

## 7. Límite importante de la cuarta carga

La regla aplicada en este informe cambia el **tipo** de la cuarta carga y conserva su nivel numérico. Así, por ejemplo, Snowdrift pasa de Heavy 5 / Spread 4 a Heavy 5 / Heavy 4.

Hay 67 registros en los que el nivel numérico de la cuarta carga es inferior al de la tercera. La carga cuatro sigue teniendo el multiplicador de cuarta carga, pero su nivel de flecha puede ser inferior. No he subido automáticamente esos niveles: eso sería una modificación adicional de poder. Conviene revisar esta decisión antes de generar el binario final.

## 8. Conclusión

El ejemplo deja cuatro identidades claras:

- **Raw:** raw completo, sin elemento, Power Lv. 2.
- **Elemental:** raw reducido, elemento aumentado, Element Lv. 2 y sin Power Lv. 2.
- **Todos los tipos:** Rapid, Spread, Pierce y Heavy mantienen una ruta raw; y los cinco elementos tienen variedad elemental, salvo el hueco actual Heavy/Hielo que se debe cubrir.
- **Armaduras:** las habilidades específicas del disparo mantienen sus multiplicadores raw, pero ahora también aportan ×1.05 al elemento cuando coinciden con la flecha.

El informe es una propuesta para revisar. Ninguno de estos valores está instalado ni se presenta como balance probado.

## Fuentes mecánicas externas

- [Laxaria — MHGen Bow Damage Calculation & Motion Values](https://laxgg.blogspot.com/p/mhgen-damage-calculation-motion-values.html): separación de fórmulas raw/elemental, cargas, coatings y cantidad de impactos.
- [Laxaria — MHGen Armour Skills](https://laxgg.blogspot.com/p/mhgen-armour-skills.html): referencia para los multiplicadores de Rapid, Pierce, Spread y Heavy Up.
- [Kiranico — MHGU Skill List](https://mhgu.kiranico.com/skill): habilidades disponibles, umbrales de puntos y compatibilidad con arco.
- [Monster Hunter Wiki — MHGU Items/Ammo & Coatings](https://monsterhunterwiki.org/wiki/MHGU/Items/Ammo_%26_Coatings): capacidad actual de Power y Element Coatings.
- [Monster Hunter Wiki — Crit Element](https://monsterhunter.fandom.com/wiki/Crit_Element_%28Skill_Tree%29) y [Fire Atk](https://monsterhunter.fandom.com/wiki/Fire_Atk_%28Skill_Tree%29): valores detallados de las habilidades elementales, como referencia comunitaria.
- [CAPCOM — Bow Manual](https://game.capcom.com/manual/MH_Gen/en/page-123.html): descripción oficial de Rapid, Pierce, Spread y Heavy.

## Procedencia de las estadísticas

Los datos de armas de este informe se leyeron del archivo `datos_juego.rar` proporcionado para el proyecto, en particular `arcos/arcos.json` y `arcos/arcos_niveles.csv`. El inventario de ejemplos usa el último registro de cada rama; los dos ejemplos de progresión usan niveles reales de sus ramas completas.
