# Baseline de datos: arcos y hitzones

**Estado:** inventario de referencia; no es una propuesta de valores modificados.  
**Dataset aportado:** `datos_juego.rar`. Su manifiesto declara **Monster Hunter Generations Ultimate 1.4.0 – MHGU Recomp**. La extracción se hizo en modo lectura.

## 1. Arcos

El archivo `arcos/arcos.json` declara esquema 1 y contiene 108 registros base. El ID 0 es un registro vacío; quedan **107 arcos**. En total hay **735 registros de nivel** distribuidos entre las ramas.

El inventario tabular por arco está publicado en [`reference/arcos_ultima_mejora.csv`](../reference/arcos_ultima_mejora.csv). Incluye el último nivel registrado de las 107 ramas, sus cuatro cargas, raw, afinidad, elemento, slots y disponibilidad de recubrimientos. No contiene las 735 filas completas de progresión.

### Distribución del último registro de cada rama

| Categoría registrada | Cantidad |
|---|---:|
| Sin elemento | 46 |
| Fuego | 10 |
| Agua | 10 |
| Hielo | 13 |
| Trueno | 11 |
| Dragón | 11 |
| Explosión | 6 |
| **Total** | **107** |

Explosión se conserva como una categoría separada: no se suma a Fuego/Agua/Hielo/Trueno/Dragón para definir arcos elementales.

### Tipo de disparo que define la identidad: tercera carga

La tercera carga será la referencia para clasificar el arco, porque su tipo permanece constante en toda la rama. En la última mejora de cada una de las 107 ramas:

| Tipo de identidad | Arcos |
|---|---:|
| Rapid | 37 |
| Spread | 30 |
| Pierce | 29 |
| Heavy | 11 |
| **Total** | **107** |

### Cuarta carga original (antes del rebalanceo)

| Tipo de cuarta carga original | Arcos |
|---|---:|
| Rapid | 32 |
| Pierce | 32 |
| Spread | 22 |
| Heavy | 18 |
| Sin cuarta carga definida en la última mejora | 3 |

Esta distribución es solo la fotografía del archivo original antes del cambio. No se usará para definir la identidad: la cuarta carga se hará coincidir con la tercera en todos los registros que ya tengan cuarto disparo.

### Recubrimientos disponibles en el último nivel

| Grupo | Arcos del grupo | Power Lv. 1 | Power Lv. 2 | Element Lv. 1 | Element Lv. 2 |
|---|---:|---:|---:|---:|---:|
| Elementales reales (5 elementos) | 55 | 25 | 35 | 31 | 35 |
| Sin elemento | 46 | 27 | 31 | 0 | 0 |

Por tanto, el baseline muestra **20 de 55 arcos elementales sin Element Lv. 2** y **15 de 46 arcos sin elemento sin Power Lv. 2**. Son oportunidades para ampliar la variedad de recubrimientos de rango 2, no una orden de habilitarlos indiscriminadamente.

### Rangos registrados de raw y elemento

Los valores siguientes son los campos extraídos del dataset, sin aplicar normalizaciones adicionales ni asumir cómo los muestra la interfaz:

| Elemento | Cantidad | Raw mínimo–máximo | Raw mediano | Elemento mínimo–máximo | Elemento mediano |
|---|---:|---:|---:|---:|---:|
| Sin elemento | 46 | 300–410 | 325 | 0 | 0 |
| Fuego | 10 | 260–330 | 300 | 15–32 | 20.5 |
| Agua | 10 | 70–340 | 295 | 14–60 | 25 |
| Hielo | 13 | 250–360 | 290 | 15–35 | 22 |
| Trueno | 11 | 260–330 | 300 | 14–34 | 24 |
| Dragón | 11 | 140–340 | 280 | 12–60 | 25 |
| Explosión | 6 | 270–310 | 295 | 16–30 | 20.5 |

Los valores de agua y dragón incluyen armas muy atípicas en raw o elemento; no conviene aplicarles una regla automática sin revisar la rama completa.

### Candidatos para revisión manual

No son nerfs ni buffs ya aprobados:

- **Raw + elemento altos:** Hamal Bow (360 raw / 30 hielo), Beyond the Firmaments (330 / 40 agua), Archbeast Avatar (330 / 20 trueno), Elderfrost Marksman (320 / 20 dragón) y Orcus Sagittus (320 / 21 trueno).
- **Elemento bajo con raw alto:** Snowdrift (330 / 12 dragón), Ukanlos Worldreaver (340 / 13 dragón), Unlimited Daybreak (340 / 14 agua), Gigantomachy (310 / 15 fuego), Max Voltsender (290 / 14 trueno).
- **Casos especiales que no deben tocarse por una regla genérica:** Aquasteed Harp (70 / 60 agua) y Heaven's Breath (140 / 60 dragón).

La utilidad real de cada candidato depende también de sus cuatro cargas, afinidad, recubrimientos, slots, requisitos de Load Up y estilo de juego.


### Cobertura elemento × identidad de arco (tercera carga)

Conteo corregido de las últimas mejoras por tipo de la tercera carga. Esta es la matriz que define la identidad de cada arco después de alinear cuarta con tercera. Explosión se mantiene separada de los cinco elementos normales.

| Tipo | Raw (sin elemento) | Fuego | Agua | Hielo | Trueno | Dragón | Explosión | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Rapid | 18 | 1 | 4 | 5 | 3 | 4 | 2 | 37 |
| Spread | 11 | 4 | 4 | 4 | 2 | 2 | 3 | 30 |
| Pierce | 11 | 3 | 1 | 4 | 5 | 4 | 1 | 29 |
| Heavy | 6 | 2 | 1 | 0 | 1 | 1 | 0 | 11 |

La cobertura normal raw/elemental suma 101 arcos: 46 raw y 55 con uno de los cinco elementos. Los otros seis son de Explosión y se tratan por separado.

**Hueco elemental real:** no hay ninguna rama Heavy/Hielo en su última mejora. **Pierce/Agua** tiene una sola rama (Drothdymion). Heavy/Fuego, Heavy/Agua, Heavy/Trueno y Heavy/Dragón sí existen; Heavy/Trueno está representado por Archbeast Avatar. Estas familias tienen pocas alternativas en algunos elementos, pero no son huecos absolutos.

La matriz no exige que cada tipo tenga igual cantidad de armas: sirve para localizar dónde falta variedad, no para forzar una distribución idéntica.

## 2. Hitzones

El manifiesto declara:

- **137 monstruos:** 94 grandes y 43 pequeños.
- **1,096 filas** de tabla primaria y **568 filas** de tabla secundaria.
- **3,125 registros** de `bodydata`; 699 referencias a filas de hitzone.
- 14 filas contienen al menos un valor superior a 100.

El esquema extraído identifica las columnas `Slash`, `Impact`, `Shot`, `Fire`, `Water`, `Ice`, `Thunder`, `Dragon`, `Dizzy` y `Exhaust`. La conversión documentada para el arco es `Shot / 100`; los cinco hitzones elementales se interpretan como su valor dividido entre 100.

**Límites que impiden hacer un buff anatómico fiable todavía:**

1. Los nombres anatómicos de las partes no están resueltos. Los índices de parte no se deben presentar como cabeza, alas, patas, etc.
2. La semántica de la tabla secundaria no está verificada.
3. No se ha asignado la elegibilidad de Weakness Exploit.
4. El manifiesto reporta validaciones estructurales de extracción, pero no da por resueltos esos tres puntos.

Por eso, el primer rebalanceo no aumentará los hitzones de monstruos. Cambiarlos puede beneficiar a todas las armas elementales, no solo al arco, y hacerlo sin conocer la parte afectada puede producir buffs invisibles o excesivos.

## 3. Datos incluidos y datos ausentes

**Incluidos:** estadísticas por nivel de arco, elemento, raw, afinidad, cargas, requisitos de Load Up, slots, recubrimientos permitidos y registros binarios originales de las tablas de armas; hitzones de monstruos y manifiesto de extracción.

**No incluidos como conjunto de datos editable:** tablas de armaduras/puntos de habilidad ni la definición completa de capacidad de los objetos de recubrimiento. La capacidad actual de los recubrimientos elementales se toma de referencias externas, no de estos CSV.

## 4. Procedencia e integridad

El manifiesto incluido declara extracción de `resident.arc`, `dttune` y `bodydata` de una instalación local de MHGU Recomp 1.4.0, y registra hashes y validaciones. Esas afirmaciones pertenecen al manifiesto aportado; no equivalen a una auditoría independiente del juego instalado.

Hash SHA-256 del archivo recibido `datos_juego.rar`:

```
090918bba9d5d2568c9571a86cf8523015c071abb935568fc1323f3136a2ac83
```

No se publican aquí los binarios originales del juego. Este documento conserva las cifras agregadas necesarias para orientar el diseño y deja explícitas las incertidumbres.


## 5. Progresión completa y coherencia de cargas

La lectura directa de `arcos/arcos_niveles.csv` del archivo aportado confirma **736 filas contando el registro vacío ID 0**, es decir, **735 registros reales** para **107 ramas**. Cada rama tiene entre 3 y 15 niveles; por tanto, el balance debe editar todas las filas reales y no únicamente las 107 mejoras finales.

### Consistencia de especialidad

En el dataset, el tipo de la tercera carga no cambia dentro de ninguna de las 107 ramas. El tipo de elemento tampoco cambia dentro de una rama. Esto permite conservar una identidad estable por arco durante toda su progresión.

La cuarta carga es distinta en muchos registros:

- 717 registros reales tienen definidos los tipos de carga 3 y 4.
- En **471 de esos 717 registros**, la cuarta carga cambia el tipo de disparo respecto a la tercera.
- Esos cambios afectan a **69 de las 107 ramas**.
- Los otros 246 registros ya coinciden.
- Hay 18 registros sin tipo de cuarta carga, distribuidos en cuatro ramas; se conservan como ausentes y no se les inventa una cuarta carga.

### Regla que se aplicará

Para cada fila de progresión que tenga cuarta carga:

`carga4_tipo_nuevo = carga3_tipo`

Se conserva el nivel de la cuarta carga. Si la tercera es Rapid 4 y la cuarta era Spread 4, la cuarta pasará a Rapid 4; si la cuarta era Spread 5, pasará a Rapid 5. El objetivo es mantener el valor/carga desbloqueado sin cambiar la familia de flecha.

El campo `carga4_raw` también debe actualizarse mediante el encoder correcto. No basta con cambiar el nombre del tipo en el CSV si el dato binario continúa codificando el disparo anterior.

### Datos que justifican el alcance

| Raridad registrada | Registros de nivel | Ramas |
|---:|---:|---:|
| 1 | 81 | 9 |
| 2 | 106 | 14 |
| 3 | 121 | 19 |
| 4 | 54 | 9 |
| 5 | 35 | 6 |
| 6 | 56 | 11 |
| 7 | 56 | 11 |
| 8 | 6 | 2 |
| 9 | 9 | 3 |
| 10 | 21 | 7 |
| 11 | 190 | 16 |
| **Total** | **735** | **107** |

La raridad se conserva como dato de organización. La comprobación de progreso debe cubrir las opciones iniciales, intermedias y finales de cada rama; no se asumirá que retocar la mejora final automáticamente hace viable toda la ruta.
