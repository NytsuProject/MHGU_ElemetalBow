# MHGU Elemental Bow Rebalance

Rebalanceo incremental de arcos para **MHGU Recomp**.

## Objetivo

Crear especialistas elementales Rapid, Spread y Pierce que destaquen por elemento y no sirvan como arcos raw con elemento gratis. Los arcos Heavy serán principalmente físicos. Los arcos raw puros conservarán su lugar, y Blast será una categoría separada.

## Reglas centrales v0.3

- **Elementales Rapid/Spread/Pierce:** raw ×0.70; elemento aumentado entre ×1.30 y ×2.00 según el valor elemental final de la rama; solo Element Coatings.
- **Heavy:** raw intacto y elemento testimonial (3 en la escala del archivo, si originalmente tenía elemento); solo Power Coatings.
- **Raw puro:** estadísticas conservadas; solo Power Coatings.
- **Blast:** no se trata como elemento normal.
- **Cargas:** la cuarta carga conserva el tipo de la tercera y mantiene su nivel.
- **Progresión:** cambios para los 735 registros reales de las 107 ramas, no solo las mejoras finales.
- **Power Shot:** propuesta de ×1.10 solo al componente elemental del seguimiento, sin subir raw ni estados.
- **Armaduras:** Shot Up conserva raw y añade ×1.05 elemental cuando coincide con un arco elemental Rapid/Spread/Pierce.

## Inventario

- 107 ramas, 735 registros reales de nivel.
- 50 ramas elementales Rapid/Spread/Pierce.
- 5 ramas Heavy con elemento que pasarán a físicas con elemento testimonial.
- 46 ramas raw puras.
- 6 ramas Blast.

## Documentos y datos verificados

- **Base de datos canónica (`data/`):**
  - SQLite relacional: [`data/mhgu_elemental_bow.sqlite`](data/mhgu_elemental_bow.sqlite)
  - CSVs normalizados (`107` ramas, `735` niveles sin materiales de forja, `130` monstruos = `94` grandes + `36` pequeños, `1.098` hitzones, `661` partes y `752` estados): [`data/csv/`](data/csv/)
  - JSONs jerárquicos: [`data/json/arcos.json`](data/json/arcos.json) y [`data/json/hitzonas.json`](data/json/hitzonas.json)
  - Scripts reproducibles: [`scripts/build_database.py`](scripts/build_database.py) y [`scripts/validate_database.py`](scripts/validate_database.py)
- [Esquema y auditoría de fuentes (131 discrepancias resueltas)](docs/ESQUEMA_Y_AUDITORIA_DATOS.md)
- [Baseline de datos](docs/BASELINE_DATOS.md)
- [Diseño de balance v0.3](docs/DISENO_BALANCE.md)
- [Progresión y cargas](docs/PROGRESION_Y_CARGAS.md)
- [Informe de ejemplos antes/después v0.3](docs/INFORME_EJEMPLO_ANTES_DESPUES.md)
- [Mejores arcos por progreso (LR/HR/G)](docs/MEJORES_ARCOS_POR_PROGRESO.md)
- [Plan de implementación](docs/IMPLEMENTACION.md)
- [Inventario histórico de mejoras finales](reference/arcos_ultima_mejora.csv) · [Versión corregida](data/csv/arcos_ultima_mejora_corregido.csv)

## Estado

El proyecto está en fase de diseño y preparación del parche. No se han modificado archivos del juego ni se presenta este balance como probado.
