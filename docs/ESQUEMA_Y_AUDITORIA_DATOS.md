# Esquema de base de datos y auditoría de fuentes

**Estado:** base de datos canónica verificada (`v2.0.0`) mediante cruce completo entre [Kiranico MHXX/MHGU (ES)](https://mhxx.kiranico.com/es) y `GatheringHallStudios/MHGenDatabase` (licencia MIT).

---

## 1. Estructura de artefactos en `data/`

| Ruta | Formato | Contenido |
|---|---|---|
| `data/mhgu_elemental_bow.sqlite` | SQLite 3 | Base relacional canónica con claves foráneas, índices y vistas analíticas |
| `data/csv/arcos_ramas.csv` | CSV | **107** ramas de arco (`id_arma` `1..107`), árbol padre-hijo y resumen de mejora final |
| `data/csv/arcos_niveles.csv` | CSV | **735** niveles completos de progresión (raw, elemento, afinidad, cargas, *Load Up*, recubrimientos y ranuras; **sin materiales de forja**) |
| `data/csv/arcos_ultima_mejora_corregido.csv` | CSV | **107** mejoras finales con elementos Hielo/Dragón y ranuras corregidas |
| `data/csv/monstruos.csv` | CSV | **130** monstruos (**94** grandes = 76 estándar + 18 desviantes; **36** pequeños) |
| `data/csv/monstruo_hitzonas.csv` | CSV | **1.098** filas de hitzones verificadas por estado (`A`, `B`, `C`), parte anatómica, `Fat` (fatiga) y elegibilidad de *Weakness Exploit* (`>= 45`) |
| `data/csv/monstruo_partes.csv` | CSV | **661** filas de tambaleo, umbral de rotura/corte y color de extracto de kinsecto |
| `data/csv/monstruo_estados.csv` | CSV | **752** filas (`94 × 8`) de umbrales de estado anormal (`Ven`, `Sue`, `Par`, `Aturd`, `Fat`, `Salto`, `Monta`, `Nit`) |
| `data/csv/auditoria_discrepancias.csv` | CSV | **131** discrepancias detectadas y resueltas entre las fuentes |
| `data/json/arcos.json` | JSON | Árbol jerárquico completo de las 107 ramas y sus 735 niveles |
| `data/json/hitzonas.json` | JSON | Estructura anidada completa de los 130 monstruos (hitzones, partes, estados, trampas y aflicciones) |
| `data/raw/` | MD / JSON | Entradas crudas persistidas para reconstrucción 100 % sin conexión |

Por decisión explícita de alcance, **se excluyen en todas las tablas los materiales, recetas y costes de creación o mejora de arcos**.

---

## 2. Tablas y vistas en `data/mhgu_elemental_bow.sqlite`

### Tablas principales

1. **`arcos_ramas` (107 filas)**
   - Clave primaria: `id_arma` (`1..107`, alineado 1 a 1 con `reference/arcos_ultima_mejora.csv` y `mhgu_db_family - 2816`).
   - Nombres multilingües: `nombre_base_es` (oficial EU/ES), `nombre_base_kiranico_es`, `nombre_base_en`, `nombre_base_ja`.
   - Árbol de mejora: `id_arma_padre` y `nivel_ramificacion_padre`.
   - Clasificación de diseño: `categoria_arma` (`Sin elemento`, `Elemental`, `Explosion`).

2. **`arcos_niveles` (735 filas)**
   - Estadísticas completas por nivel (`nivel`, `es_mejora_final`, `rareza`, `raw`, `elemento`, `elemento_valor`, `afinidad`, `afinidad_frenesi`, `defensa`, `tiro_arco_es` [`Foco` / `Amplio` / `Explosivo`]).
   - Cargas desglosadas (`carga1..carga4`, `carga1_tipo..carga4_tipo`, `carga1_nivel..carga4_nivel`, `num_cargas_naturales`, `requiere_load_up`).
   - Máscara binaria de 11 bits (`mascara_recubrimientos`) y columnas booleanas individuales:
     - `1024`: `power_1` (`Pot1`) · `512`: `power_2` (`Pot2`)
     - `256`: `elemento_1` (`Ele1`) · `128`: `elemento_2` (`Ele2`)
     - `64`: `corto_alcance` (`CAlc`) · `32`: `veneno` (`Ven`) · `16`: `paralisis` (`Par`) · `8`: `sueno` (`Sue`) · `4`: `fatiga` (`Fat`) · `2`: `explosivo` (`Nit`) · `1`: `pintura` (`Pin`).

3. **`monstruos` (130 filas)**
   - **94 monstruos grandes** (`76` clase `Grande` incluyendo `Ahtal-Ka` y `Ahtal-Neset` + `18` clase `Desviante`) con tablas completas de combate (`tiene_datos_combate = 1`).
   - **36 monstruos pequeños** (`clase = 'Pequeno'`, `tiene_datos_combate = 0`; tanto Kiranico ES como `mhgu.db` registran tablas vacías de hitzones/estados para monstruos pequeños).

4. **`monstruo_hitzonas` (1.098 filas: 643 en tabla `A` + 455 en tablas `B`/`C`)**
   - Identifica `estado_tabla` (`A`, `B`, `C`), `condicion_estado_es` / `condicion_estado_en` y `indice_parte` (`0..N`, orden exacto de la tabla binaria).
   - Valores enteros porcentuales: `corte`, `impacto`, `disparo`, `fuego`, `agua`, `hielo`, `trueno`, `dragon`, `aturdimiento`, `fatiga`.
   - Elegibilidad precalculada para **Weakness Exploit / Punto Débil (`>= 45`)**: `wex_corte`, `wex_impacto`, `wex_disparo`.

5. **`monstruo_partes` (661 filas)** y **`monstruo_estados` (752 filas)**
   - Umbrales base de tambaleo (`tambaleo`), rotura/corte (`umbral_rotura_corte`), color de extracto (`Rojo`, `Naranja`, `Blanco`, `Verde`) y progresión completa de los 8 estados alterados (`inicial`, `aumento`, `maximo`, `dano`, `duracion_seg`, `reduccion_valor`, `reduccion_intervalo_seg`, `inmune`).

6. **`monstruo_debilidades_resumen` (108 filas)** y **`monstruo_aflicciones` (233 filas)**
   - Efectividad de trampas (escollo/choque), bombas (luz/sónica/boñiga), carnes y rugidos/vientos/temblores.

### Vistas analíticas listas para consulta

- `v_arcos_finales`: las 107 mejoras finales con todas sus cargas y recubrimientos.
- `v_cobertura_cuarto_disparo`: matriz corregida `tipo_cuarto_disparo × elemento`.
- `v_hitzonas_arco_wex`: partes válidas de monstruos grandes con `disparo`, `wex_disparo` y mejor debilidad elemental.

---

## 3. Hallazgos y discrepancias resueltas (`131` registros en `auditoria_discrepancias`)

### 3.1 Inversión Hielo ↔ Dragón en `reference/arcos_ultima_mejora.csv` (`24` arcos)

El extractor binario previo intercambió los códigos de elemento de **Hielo** y **Dragón** en las 24 ramas correspondientes (11 arcos reales de Hielo figuraban como `Dragon` y 13 arcos reales de Dragón figuraban como `Hielo`):

- **11 arcos reales de Hielo (antes etiquetados `Dragon`):** `id_arma` `5` (*Arko Du (W)*), `25` (*Heaven's Breath*), `26` (*Cobalt Wildfire*), `27` (*Hailstorm*), `34` (*Fullpelt Bow*), `35` (*Snowdrift*), `40` (*Daora's Toxotes*), `43` (*Behemoth's Bow*), `57` (*Ukanlos Worldreaver*), `86` (*Elderfrost Marksman*), `97` (*Amber Arc Valanga*).
- **13 arcos reales de Dragón (antes etiquetados `Hielo`):** `id_arma` `39` (*Angelforce*), `46` (*Untergang*), `47` (*L'Innocence*), `50` (*Hamal Bow*), `51` (*Polestar Tangaroa*), `56` (*Akantor Mutilator*), `58` (*Altheos Incanonis*), `61` (*Fatalis Bow*), `83` (*Magnastar Wil*), `89` (*Heavensfall*), `90` (*Bow of Vice & Violence*), `92` (*Triumph and Testament*), `94` (*Auftauchen/Disparition*).

> Nota: `reference/arcos_ultima_mejora.csv` se mantiene sin editar como instantánea histórica de la extracción inicial (según `docs/IMPLEMENTACION.md`, Paso A.1). La tabla corregida está en `data/csv/arcos_ultima_mejora_corregido.csv`.

### 3.2 Ranuras (`slots`) del último nivel en `reference/arcos_ultima_mejora.csv` (`43` arcos)

En 43 ramas (por ejemplo `id_arma=1` *Sophos Bow* con `3` ranuras en vez de `2`, `id_arma=35` *Snowdrift* con `3` en vez de `2`, `id_arma=90` *Bow of Vice & Violence* con `3` en vez de `2`), el CSV histórico registraba las ranuras previas al límite G-Rank en lugar de las ranuras reales del último nivel verificadas tanto en Kiranico ES (`◯◯◯`) como en `mhgu.db`.

### 3.3 Afinidad dual de Frenesí (`3` niveles en `id_arma=94`)

En la rama de Gore Magala Caótico (*Gewinn/Perte 1* → *Verzweiflung/Désir 2* → *Auftauchen/Disparition 3*), `mhgu.db` solo almacenaba `15`, omitiendo el componente negativo de Frenesí `-25%/+15%` presente en Kiranico ES. Se conservan ambos campos (`afinidad = -25`, `afinidad_frenesi = 15`, `afinidad_texto = '-25%/+15%'`).

### 3.4 Nombres anatómicos, estados secundarios y erratas de Kiranico ES / `mhgu.db` (`61` correcciones)

- **Trío Fatalis (`6d3e6`, `67306`, `6b886`):** Kiranico ES tenía desplazadas las etiquetas desde la fila 1 (`Cabeza` duplicada, `Cuello` en lugar de `Pecho`, `Pecho` en lugar de `Espalda`, `Espalda` en lugar de `Patas delanteras`, `(Sin datos)` en lugar de `Alas`). Resuelto 1 a 1 con `mhgu.db`.
- **Brachydios Colérico (`65ed3`):** 14 celdas `(Sin datos)` en estados `A` (baba normal) y `B` (baba roja activa) resueltas comparando índices binarios con Brachydios estándar (`6b096`) y `mhgu.db` (`Cuerno`, `Cabeza`, `Torso`, `Pata delantera Izq.`, `Patas traseras`, `Cola`, `Punta de la cola`, `Pata delantera Der.`).
- **Nerscylla (`60750`):** 6 celdas `(Sin datos)` resueltas (`Aguijón / Púas venenosas` — punto débil clave de arco con `65` Disparo en estado `A` —, `Muslo` y `Patas`).
- **Lao-Shan Lung (`68e56`):** resueltas `Patas` y `Pecho / Vientre superior`, y corregidas las traducciones erróneas `Agalla` → `Boca (Interior)` (`80` Disparo) y `Pie` → `Cola`.
- **Diablos Masacre (`60806`), Astalos (`649d6`), Gore Caótico (`680d5`), Shogun Ceanataur (`6bb96`), Glavenus (`6aa56`), Gravios (`69596`), Nargacuga (`6a856`, `63506`):** desambiguadas partes simétricas, subestados de hoja de cola y fases de furia.
- **Daimyo Hermitaur (`6da86`, fila `B[7]`):** identificada fila residual desplazada en binario (`Corte=0, Impacto=0`), marcada explícitamente con `es_slot_interno = 1` para no distorsionar consultas de *Weakness Exploit*.
- **Ahtal-Neset (`64dd4`):** ausente en `mhgu.db`; incorporado desde Kiranico ES/JP como monstruo grande #94 (`8 + 2` filas; incluso Kiranico japonés muestra `NO DATA` en los nombres de ranura, por lo que se marca `nombre_resuelto = 0` y se documenta la función mecánica en `notas`).

---

## 4. Reproducción y validación

No requiere dependencias externas fuera de la biblioteca estándar de Python 3:

```bash
python3 scripts/build_database.py
python3 scripts/validate_database.py
```
