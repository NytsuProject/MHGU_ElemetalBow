# Fuentes crudas y licencia (`data/raw/`)

Este directorio almacena únicamente las entradas de texto estructurado necesarias para reconstruir de manera **100 % determinista y sin conexión a red** la base de datos del proyecto mediante `python3 scripts/build_database.py`.

## Contenido

1. `kiranico_es/`
   - Índice completo de monstruos (`mon_index.md`: 130 entradas = 94 monstruos grandes + 36 pequeños).
   - Inventario completo de arcos y sus niveles (`yumi_1_8.md`, `yumi_9_15.md`, `yumi_16_21.md`: 107 ramas, 735 niveles, sin recetas ni materiales de forja).
   - Tablas completas de **Datos de daño** (estados `A`, `B`, `C`), **Partes del cuerpo** (tambaleo, rotura/corte y extracto de kinsecto) y **Estado anormal** para los 94 monstruos grandes (`monsters_*.md`).
   - Fuente: [Kiranico MHXX/MHGU (ES)](https://mhxx.kiranico.com/es).

2. `mhgu_db_subset.json`
   - Subconjunto limpio extraído de [`GatheringHallStudios/MHGenDatabase`](https://github.com/GatheringHallStudios/MHGenDatabase) (`mhgu.db`, licencia **MIT**).
   - Incluye únicamente estadísticas de combate/progresión de arcos (`735` filas, excluyendo materiales y costes de creación/mejora) y tablas de monstruos (`monsters`, `monster_damage`, `monster_status`, `monster_weakness`, `monster_ailment`) empleadas para validación cruzada, máscara binaria de recubrimientos, requisito de *Load Up* (`Carga+`) y resolución de nombres anatómicos/condiciones de estado.

No se incluye ningún archivo binario propietario del juego (`*.arc`, `*.w10d`, `*.gmd`, `*.wcd`, `*.wpd`).
