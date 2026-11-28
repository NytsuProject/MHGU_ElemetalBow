# MHGU Elemental Bow Rebalance

Rebalanceo incremental de los arcos de **Monster Hunter Generations Ultimate (MHGU)** para **MHGU Recomp**.

## Objetivo

Hacer que los arcos elementales sean una elección especializada y competitiva, sin convertir al arco en un arma dominante frente al resto del arsenal ni borrar las builds de raw.

El proyecto conservará cuatro identidades de disparo —Rapid, Pierce, Spread y Heavy— y buscará opciones raw y elementales en cada una. Un arco elemental debe ganar por inversión elemental y enfrentamientos adecuados, no por conservar el mismo raw que un arco físico y recibir elemento gratis.

## Estado del proyecto

**Fase actual: diseño y preparación de datos.** Todavía no se han publicado cambios de balance ni se han modificado archivos del juego.

- Inventario verificado en [`data/`](data/):
  - Base relacional SQLite: [`data/mhgu_elemental_bow.sqlite`](data/mhgu_elemental_bow.sqlite).
  - **Arcos:** **107 ramas** y **735 registros de nivel** completos (sin materiales de forja) en [`data/csv/`](data/csv/) y [`data/json/arcos.json`](data/json/arcos.json).
  - **Monstruos y hitzones:** **130 monstruos** (**94 grandes** = 76 estándar + 18 Desviantes, y **36 pequeños**), con **1.098 filas de hitzones** verificadas por estado (`A`/`B`/`C`), elegibilidad de *Weakness Exploit* (`Disparo >= 45`), **661 partes del cuerpo** y **752 registros de estado anormal** en [`data/csv/`](data/csv/) y [`data/json/hitzonas.json`](data/json/hitzonas.json).
  - Scripts reproducibles de ETL y validación: [`scripts/build_database.py`](scripts/build_database.py) y [`scripts/validate_database.py`](scripts/validate_database.py).
- La extracción histórica inicial de la última mejora se conserva en [`reference/arcos_ultima_mejora.csv`](reference/arcos_ultima_mejora.csv); la versión auditada y corregida está en [`data/csv/arcos_ultima_mejora_corregido.csv`](data/csv/arcos_ultima_mejora_corregido.csv).
- El esquema detallado y las 131 discrepancias resueltas están en [Esquema y auditoría de datos](docs/ESQUEMA_Y_AUDITORIA_DATOS.md).
- Las cifras base y límites de alcance están documentadas en [Baseline y límites de datos](docs/BASELINE_DATOS.md).
- La propuesta de balance por fases está en [Diseño de balance](docs/DISENO_BALANCE.md).
- La secuencia prevista para editar y probar los archivos está en [Plan de implementación](docs/IMPLEMENTACION.md).

## Seguimiento

La primera tarea de implementación está en [Issue #1 — v0.1](https://github.com/NytsuProject/MHGU_ElemetalBow/issues/1). El proyecto está todavía en fase documental: no hay parche instalado ni recursos del juego modificados.

## Principios

1. **Especialización:** raw alto sin elemento frente a elemento alto con raw reducido.
2. **Variedad real:** Rapid, Pierce, Spread y Heavy deben tener opciones funcionales raw y elementales.
3. **Progresión:** los cambios se aplicarán a los niveles de las ramas, no solo a la última mejora.
4. **Balance global:** no se aumentarán indiscriminadamente los hitzones ni se aplicarán multiplicadores de raw a todo el daño elemental.
5. **Iteración rápida:** cambios pequeños, identificables y fáciles de revertir.

## Alcance de la primera versión

La primera versión se centrará en el daño elemental de las flechas normales, las estadísticas de los arcos, el acceso a recubrimientos elementales y su capacidad. Los hitzones de monstruos y los datos de armaduras quedan separados hasta que sus estructuras estén verificadas.

## Fuentes y atribución

- Datos de referencia local: extracción declarada como **MHGU 1.4.0 – MHGU Recomp**.
- Validación cruzada de armas, monstruos, hitzones y estados: [Kiranico MHXX/MHGU (ES)](https://mhxx.kiranico.com/es) y [`GatheringHallStudios/MHGenDatabase`](https://github.com/GatheringHallStudios/MHGenDatabase) (licencia MIT).
- Mecánicas generales de arco: [manual oficial de Monster Hunter Generations](https://game.capcom.com/manual/MH_Gen/en/page-123.html).
- Fórmulas y valores de referencia: [Laxaria — Bow Damage Calculation & Motion Values](https://laxgg.blogspot.com/p/mhgen-damage-calculation-motion-values.html) y [Yet Another Weapon Guide — Bow (MHGU)](https://docs.google.com/document/d/1vuDNCYYhNvSPHMqPwoC2cyjF-qcuXztYsipi9jUZHa0/mobilebasic).
- Precedente comunitario de cambios de recubrimientos y distribución de arcos: [MHGU-Rebalanced-Mod](https://github.com/Potobc/MHGU-Rebalanced-Mod). Se consulta como referencia, no como base para copiar cambios.

Los documentos distinguen entre datos extraídos, referencias externas y propuestas todavía no implementadas.
