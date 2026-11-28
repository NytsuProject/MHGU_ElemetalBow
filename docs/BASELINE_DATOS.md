# Baseline de datos: arcos y hitzones

**Estado:** extracción de referencia. Las estadísticas descritas aquí son los datos originales, no los valores modificados.

## 1. Arcos

El archivo aportado `datos_juego.rar` contiene:
- 108 registros base en `arcos/arcos_base.csv`; ID 0 es el registro vacío, quedan **107 ramas**.
- **735 registros reales de nivel** en `arcos/arcos_niveles.csv`, excluyendo el registro vacío ID 0.
- Cada rama tiene entre 3 y 15 niveles.

### Distribución por tipo de la tercera carga en las mejoras finales

La tercera carga es estable a lo largo de cada rama y define la especialidad del arco.

| Tipo de arco | Raw puro | Fuego | Agua | Hielo | Trueno | Dragón | Blast | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Rapid | 18 | 1 | 4 | 5 | 3 | 4 | 2 | 37 |
| Spread | 11 | 4 | 4 | 4 | 2 | 2 | 3 | 30 |
| Pierce | 11 | 3 | 1 | 4 | 5 | 4 | 1 | 29 |
| Heavy | 6 | 2 | 1 | 0 | 1 | 1 | 0 | 11 |
| **Total** | **46** | **10** | **10** | **13** | **11** | **11** | **6** | **107** |

Los cinco elementos normales suman 55 ramas: 50 son Rapid/Spread/Pierce y cinco son Heavy. Hay seis ramas Blast, que se mantienen separadas.

### Raw y elemento de las mejoras finales

Los valores siguientes son los campos exportados; no se han normalizado:

| Elemento registrado | Cantidad | Raw mínimo–máximo | Raw mediano | Elemento mínimo–máximo | Elemento mediano |
|---|---:|---:|---:|---:|---:|
| Ninguno | 46 | 300–410 | 325 | 0 | 0 |
| Fuego | 10 | 260–330 | 300 | 15–32 | 20.5 |
| Agua | 10 | 70–340 | 295 | 14–60 | 25 |
| Hielo | 13 | 250–360 | 290 | 15–35 | 22 |
| Trueno | 11 | 260–330 | 300 | 14–34 | 24 |
| Dragón | 11 | 140–340 | 280 | 12–60 | 25 |
| Blast | 6 | 270–310 | 295 | 16–30 | 20.5 |

### Especiales Heavy que hoy tienen elemento

La tercera carga de estos arcos es Heavy. Para el diseño nuevo se tratarán como físicos, con el raw intacto y elemento testimonial:

| Arco | Raw original | Elemento original |
|---|---:|---:|
| Gigantomachy | 310 | Fuego 15 |
| Diamante Arc | 330 | Fuego 18 |
| Beyond the Firmaments | 330 | Agua 40 |
| Archbeast Avatar | 330 | Trueno 20 |
| Snowdrift | 330 | Dragón 12 |

No existe una rama Heavy/Hielo en las mejoras finales, pero no se intentará cubrir esa combinación: Heavy será una familia raw.

### Cuarta carga y tercera carga

- 717 registros tienen tercera y cuarta carga definidas.
- En 471 de esos 717, el tipo de la cuarta carga difiere del tipo de la tercera.
- Esos cambios afectan a 69 ramas.
- Los otros 246 registros ya coinciden.
- 18 registros no definen cuarta carga; se conservan sin ella.

La regla del proyecto será que la cuarta carga conserve el tipo de la tercera y mantenga su nivel numérico.

## 2. Recubrimientos

El archivo de arcos registra disponibilidad de recubrimientos por nivel, pero no contiene todos los parámetros globales de capacidad de los objetos de recubrimiento.

La referencia técnica usada para Element Coating indica capacidad original de 20; el precedente comunitario MHGU-Rebalanced-Mod elevó Element Lv. 1 y Lv. 2 a 50. Power Lv. 1 y Lv. 2 tienen capacidad 50. Los multiplicadores de referencia son ×1.35 para nivel 1 y ×1.50 para nivel 2. Estos valores se documentan como referencia externa, no como validación independiente del runtime de Recomp.

## 3. Hitzones

El manifiesto de extracción declara:
- **137 monstruos:** 94 grandes y 43 pequeños.
- **1,096 filas** de tabla primaria y **568 filas** de tabla secundaria.
- **3,125 registros** de `bodydata`; 699 referencias a filas de hitzone.
- 14 filas contienen al menos un valor superior a 100.

El esquema exportado identifica columnas `Slash`, `Impact`, `Shot`, `Fire`, `Water`, `Ice`, `Thunder`, `Dragon`, `Dizzy` y `Exhaust`.

No se cambiarán hitzones en la primera versión: los nombres anatómicos de las partes no están resueltos y la semántica de la tabla secundaria no está verificada.

## 4. Datos incluidos y ausentes

**Incluidos:** estadísticas y recubrimientos por nivel de arco, cargas 1–4, elemento, raw, afinidad, slots, requisitos de Load Up, registros binarios originales de las tablas de armas, hitzones y manifiesto.

**No incluidos como conjunto editable:** tablas de armaduras y puntos de habilidad por pieza, así como toda la definición global de los objetos de coating. El valor de capacidad se apoya en referencias externas.

## 5. Procedencia e integridad

El manifiesto aportado declara extracción de `resident.arc`, `dttune` y `bodydata` de MHGU Recomp 1.4.0. Sus hashes y validaciones son afirmaciones del manifiesto; no equivalen a una auditoría independiente.

Hash SHA-256 del archivo recibido `datos_juego.rar`:

```
090918bba9d5d2568c9571a86cf8523015c071abb935568fc1323f3136a2ac83
```

No se publican aquí los binarios originales del juego. El inventario tabular de mejoras finales está en [arcos_ultima_mejora.csv](../reference/arcos_ultima_mejora.csv); es un resumen y no sustituye los 735 registros de progresión.
