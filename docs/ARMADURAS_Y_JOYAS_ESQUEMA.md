# Base de Datos de Armaduras de Artillero, Joyas y Habilidades (Fase 2)

**Estado:** verificada al 100 % (`v2.1.0`) mediante triple validación cruzada entre:
1. **`GatheringHallStudios/MHGenDatabase` (`mhgu.db`, licencia MIT)** — localización oficial en español e inglés de Nintendo Switch (*MHGU*).
2. **[Kiranico MHXX/MHGU en español](https://mhxx.kiranico.com/es)** — nombres japoneses, URLs canónicas, árboles de habilidad, recetas A/B de joyas y desempate de estadísticas.
3. **`AthenaADP/MHGU-ASS` (tablas ROM de MHGU/MHXX)** — progresión de desbloqueo (*Aldea ★* y *Gremio HR*), banderas de evento/arena/`jEvent`, descomposición de habilidades compuestas y verificación del motor de tipos de cazador.

> **Garantía de no modificación de Fase 1:** ningún archivo, tabla ni vista de la Fase 1 (arcos y hitzones de monstruos) fue alterado. Las nuevas tablas y vistas se anexaron limpiamente a `data/mhgu_elemental_bow.sqlite` y además se distribuyen de forma independiente en `data/mhgu_armaduras_joyas.sqlite`.

---

## 1. Resumen de registros verificados

| Entidad | Tabla SQLite | Archivo CSV / JSON | Registros |
|---|---|---|---:|
| **Armaduras equipables con Arco (Total)** | `armaduras_artillero` | `armaduras_artillero.csv` / `.json` | **3.523** |
| ↳ *Exclusivas de Artillero (MHGU)* | `tipo_cazador = 'Artillero'` | `exclusivo_mhxx_jp = 0` | *2.761* |
| ↳ *Universales Espadachín/Artillero (MHGU)* | `tipo_cazador = 'Ambos'` | `exclusivo_mhxx_jp = 0` | *115* |
| ↳ *Cascos de Espadachín equipables por Artillero (MHGU)* | `tipo_cazador = 'Espadachin_Cabeza_Universal'` | `exclusivo_mhxx_jp = 0` | *554* |
| ↳ *Eventos/DLC exclusivos de MHXX Japón (`jEvent`)* | `exclusivo_mhxx_jp = 1` | Filtrados en `v_armaduras_artillero_mhgu` | *93* |
| **Familias / Sets de armadura** | `armaduras_familias` | `armaduras_familias.csv` | **1.234** |
| **Puntos de habilidad en armaduras** | `armadura_puntos_habilidad` | `armadura_puntos_habilidad.csv` | **9.247** |
| **Materiales de forja de armaduras** | `armadura_materiales` | `armadura_materiales.csv` | **13.095** |
| **Joyas fabricables (100 % del catálogo)** | `joyas` | `joyas.csv` / `joyas_y_habilidades.json` | **242** |
| **Puntos de habilidad en joyas** | `joya_puntos_habilidad` | Integrado en `joyas.csv` y `.json` | **420** |
| **Recetas de forja de joyas (Variantes A y B)** | `joya_recetas` | `joya_recetas.csv` | **759** |
| **Árboles de habilidad** | `arboles_habilidad` | `arboles_habilidad.csv` | **205** |
| **Habilidades activadas (+10 / +15 / +20 / -10)** | `habilidades_activadas` | `habilidades_activadas.csv` | **326** |
| **Registros de auditoría cruzada** | `auditoria_armaduras_joyas` | `auditoria_armaduras_joyas.csv` | **176** |

---

## 2. Hallazgos clave de la auditoría cruzada

1. **Los 554 cascos de sets de Espadachín equipables por Artillero/Arco:**
   En `mhgu.db`, los `556` cascos pertenecientes a familias de Espadachín figuran como `hunter_type = 0`. Sin embargo, en el motor real de *MHGU/MHXX* (confirmado en `head.txt` de `AthenaADP/MHGU-ASS` con `type = 0`), **todos los cascos excepto `Rostro cadavérico` y `Rostro cadavérico S` son universales** y pueden equiparse con Arco para ganar casi el doble de defensa física y puntos clave (p. ej. *Casco de Rathalos S*, *Casco Sol plateado Z*, *Yelmo de Neset*). Se incluyen etiquetados explícitamente como `Espadachin_Cabeza_Universal`.

2. **Desempate de resistencias en `Chánd. Sanguinario XX` (`id_armadura = 1377542`):**
   De las `3.430` piezas occidentales de *MHGU*, `3.429` coincidieron al 100 % en defensa base, defensa máxima, ranuras y las 5 resistencias elementales entre `mhgu.db` y `AthenaADP/MHGU-ASS`. La única discrepancia (`Chánd. Sanguinario XX`: `-1` vs `+1` en Agua/Rayo/Hielo/Draco) fue verificada directamente en Kiranico ES (`bougu/5b848`: `+5 | -1 | -1 | -1 | -1`), confirmando que `mhgu.db` tenía el dato exacto (`-1`).

3. **Corrección de 16 erratas de traducción fan-patch en joyas de Kiranico ES:**
   Kiranico ES utiliza la traducción fan de *MHXX* en 3DS, donde varias joyas presentan el número de ranura equivocado en su nombre en español (por ejemplo, `匠珠【１】` de 1 ranura aparece como `J. artesano 2` en lugar de `J. artesano 1`; `装填珠【１】` aparece como `J. recargando 2` en lugar de `J. recargando 1`; `走継珠【２】` aparece como `J. pies rap. 3` en lugar de `Joya fondo 2`). Se adopta siempre `nombre_es` oficial de Nintendo Switch y se conserva `nombre_kiranico_es` como referencia cruzada.

---

## 3. Reconstrucción y validación

```bash
python3 scripts/build_armors_decorations.py
python3 scripts/validate_database.py
python3 scripts/validate_armors_decorations.py
```
