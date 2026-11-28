# Baseline de datos: arcos y hitzones

**Estado:** inventario de referencia; no es una propuesta de valores modificados.  
**Dataset aportado:** `datos_juego.rar`. Su manifiesto declara **Monster Hunter Generations Ultimate 1.4.0 – MHGU Recomp**. La extracción se hizo en modo lectura.

## 1. Arcos

El archivo `arcos/arcos.json` de la extracción inicial declara esquema 1 y contiene 108 registros base (el ID 0 es vacío; quedan **107 arcos** y **735 registros de nivel**).

La base de datos verificada y cruzada con Kiranico ES y `mhgu.db` está publicada en:

- SQLite: [`data/mhgu_elemental_bow.sqlite`](../data/mhgu_elemental_bow.sqlite)
- CSVs completos (`107` ramas y `735` niveles, sin materiales de forja): [`data/csv/arcos_ramas.csv`](../data/csv/arcos_ramas.csv), [`data/csv/arcos_niveles.csv`](../data/csv/arcos_niveles.csv) y [`data/csv/arcos_ultima_mejora_corregido.csv`](../data/csv/arcos_ultima_mejora_corregido.csv)
- JSON jerárquico: [`data/json/arcos.json`](../data/json/arcos.json)
- Detalle de auditoría (24 elementos Hielo/Dragón invertidos y 43 conteos de ranuras en el CSV histórico [`reference/arcos_ultima_mejora.csv`](../reference/arcos_ultima_mejora.csv), conservado intacto como referencia): [`docs/ESQUEMA_Y_AUDITORIA_DATOS.md`](ESQUEMA_Y_AUDITORIA_DATOS.md)

### Distribución verificada del último registro de cada rama

| Categoría verificada | Cantidad |
|---|---:|
| Sin elemento | 46 |
| Fuego | 10 |
| Agua | 10 |
| Hielo | 11 |
| Trueno | 11 |
| Dragón | 13 |
| Explosión | 6 |
| **Total** | **107** |

Explosión se conserva como una categoría separada: no se suma a Fuego/Agua/Hielo/Trueno/Dragón para definir arcos elementales. *(En la extracción inicial los códigos de Hielo y Dragón aparecían intercambiados: 13/11 en vez de los **11 Hielo / 13 Dragón** reales del juego).*

### Tipo del cuarto disparo registrado

| Tipo | Arcos |
|---|---:|
| Rapid | 32 |
| Pierce | 32 |
| Spread | 22 |
| Heavy | 18 |
| Sin tipo en el cuarto registro | 3 |

Esto describe únicamente el cuarto registro de carga del último nivel extraído, no la disponibilidad real de cada arco sin considerar Load Up ni estilos.

### Recubrimientos disponibles en el último nivel

| Grupo | Arcos del grupo | Power Lv. 1 | Power Lv. 2 | Element Lv. 1 | Element Lv. 2 |
|---|---:|---:|---:|---:|---:|
| Elementales reales (5 elementos) | 55 | 25 | 35 | 31 | 35 |
| Sin elemento | 46 | 27 | 31 | 0 | 0 |

Por tanto, el baseline muestra **20 de 55 arcos elementales sin Element Lv. 2** y **15 de 46 arcos sin elemento sin Power Lv. 2**. Son oportunidades para ampliar la variedad de recubrimientos de rango 2, no una orden de habilitarlos indiscriminadamente.

### Rangos verificados de raw y elemento

Los valores siguientes corresponden al último nivel de cada rama tras corregir la inversión Hielo/Dragón:

| Elemento | Cantidad | Raw mínimo–máximo | Raw mediano | Elemento mínimo–máximo | Elemento mediano |
|---|---:|---:|---:|---:|---:|
| Sin elemento | 46 | 300–410 | 325 | 0 | 0 |
| Fuego | 10 | 260–330 | 300 | 15–32 | 20.5 |
| Agua | 10 | 70–340 | 295 | 14–60 | 25 |
| Hielo | 11 | 140–340 | 280 | 12–60 | 25 |
| Trueno | 11 | 260–330 | 300 | 14–34 | 24 |
| Dragón | 13 | 250–360 | 290 | 15–35 | 22 |
| Explosión | 6 | 270–310 | 295 | 16–30 | 20.5 |

Los valores de agua y hielo incluyen armas muy atípicas en raw o elemento; no conviene aplicarles una regla automática sin revisar la rama completa.

### Candidatos para revisión manual

No son nerfs ni buffs ya aprobados:

- **Raw + elemento altos:** Hamal Bow (360 raw / 30 dragón), Beyond the Firmaments (330 / 40 agua), Archbeast Avatar (330 / 20 trueno), Elderfrost Marksman (320 / 20 hielo) y Orcus Sagittus (320 / 21 trueno).
- **Elemento bajo con raw alto:** Snowdrift (330 / 12 hielo), Ukanlos Worldreaver (340 / 13 hielo), Unlimited Daybreak (340 / 14 agua), Gigantomachy (310 / 15 fuego), Max Voltsender (290 / 14 trueno).
- **Casos especiales que no deben tocarse por una regla genérica:** Aquasteed Harp (70 / 60 agua) y Heaven's Breath (140 / 60 hielo).

La utilidad real de cada candidato depende también de sus cuatro cargas, afinidad, recubrimientos, slots, requisitos de Load Up y estilo de juego.


### Cobertura elemento × tipo del cuarto disparo (verificada)

Conteo de arcos por tipo del cuarto registro. Explosión se deja separada y las tres ramas sin tipo en el cuarto registro (`Renegade Bow`, `Sedition Piercer` [raw] y `Akantor Mutilator` [dragón]) no se incluyen en las cuatro filas principales:

| Tipo | Raw (sin elemento) | Fuego | Agua | Hielo | Trueno | Dragón | Explosión | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Rapid | 11 | 2 | 2 | 4 | 5 | 6 | 2 | 32 |
| Spread | 10 | 0 | 3 | 4 | 2 | 2 | 1 | 22 |
| Pierce | 14 | 5 | 4 | 1 | 4 | 2 | 2 | 32 |
| Heavy | 9 | 3 | 1 | 2 | 0 | 2 | 1 | 18 |

Los huecos más evidentes en el cuarto registro son **Spread/Fuego** y **Heavy/Trueno** (cero arcos en ambos casos). Agua tiene poca cobertura Heavy (un arco), y **Hielo tiene poca cobertura Pierce (un único arco: *Amber Arc Valanga*, Pierce 3)** — tras corregir la inversión Hielo/Dragón, Dragón cuenta en realidad con dos arcos Pierce en cuarto disparo (*Heavensfall* y *Bow of Vice & Violence*). Son prioridades para revisar ramas y asignaciones; no implica que las otras cargas de esas armas tampoco tengan esas familias.

## 2. Hitzones y monstruos

### 2.1 Base enciclopédica verificada (`data/`)

Mediante la validación cruzada entre Kiranico ES y `mhgu.db` ([`data/mhgu_elemental_bow.sqlite`](../data/mhgu_elemental_bow.sqlite), [`data/csv/monstruo_hitzonas.csv`](../data/csv/monstruo_hitzonas.csv) y [`data/json/hitzonas.json`](../data/json/hitzonas.json)):

- **130 monstruos canónicos:** **94 monstruos grandes** (76 estándar incluyendo `Ahtal-Ka` y `Ahtal-Neset` + 18 Desviantes) y **36 monstruos pequeños** (sin tablas de hitzone/estados en Kiranico ni `mhgu.db`).
- **1.098 filas de hitzones** distribuidas por estado (`643` en tabla `A` + `455` en tablas `B` y `C`), incluyendo la columna `Fat` (fatiga), condiciones semánticas verificadas por estado (`Normal`, `Enfurecido`, `Cargado`, `Cubierto de barro`, `Baba roja`, `Partes rotas`, etc.) y elegibilidad precalculada de **Weakness Exploit (`Disparo >= 45`)**.
- **Resolución anatómica:** `1.087 / 1.098` filas (`100 %` de los 93 monstruos biológicos grandes) cuentan con nombre anatómico verificado en español e inglés; las 11 restantes corresponden a las 10 ranuras sin etiqueta oficial del mecha `Ahtal-Neset` (`NO DATA` incluso en Kiranico japonés) y 1 ranura binaria interna sin uso en Daimyo Hermitaur (`B[7]`).
- **Cobertura de Weakness Exploit para arco:** 90 de los 94 monstruos grandes tienen al menos una zona con `Disparo >= 45` en algún estado (`139` partes en estado `A` y `93` en estados `B`/`C`). Solo **4 monstruos grandes** carecen de zonas `Disparo >= 45` en cualquier estado: *Arzuros Ámbar*, *Lagombi Alud*, *Uragaan Vítreo* y *Kushala Daora*.
- **661 filas** de partes del cuerpo (tambaleo, rotura/corte y extracto) y **752 filas** (`94 × 8`) de estados anormales.

### 2.2 Relación con la extracción binaria (`datos_juego.rar`)

El manifiesto binario original declaraba 137 entradas internas (94 grandes y 43 pequeños, debido a subentradas internas de monstruos pequeños), 1.096 filas primarias y 568 secundarias. Aunque los nombres anatómicos, estados secundarios y elegibilidad de *Weakness Exploit* ya están resueltos a nivel de base de datos en `data/`, **el primer rebalanceo seguirá sin aumentar los hitzones de monstruos** porque:

1. Todavía debe verificarse el mapeo exacto byte a byte entre cada índice de `dttune`/`resident.arc` y las tablas editables de Recomp antes de empaquetar un parche binario.
2. Cambiar hitzones beneficia globalmente a todas las armas elementales (espadas dobles, espada y escudo, ballestas elementales), no solo al arco.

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
