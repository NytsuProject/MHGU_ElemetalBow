# MHGU Elemental Bow Rebalance

Rebalanceo incremental de los arcos de **Monster Hunter Generations Ultimate (MHGU)** para **MHGU Recomp**.

## Objetivo

Hacer que los arcos elementales sean una elección especializada y competitiva, sin convertir al arco en un arma dominante frente al resto del arsenal ni borrar las builds de raw.

El proyecto conservará cuatro identidades de disparo —Rapid, Pierce, Spread y Heavy— y buscará opciones raw y elementales en cada una. Un arco elemental debe ganar por inversión elemental y enfrentamientos adecuados, no por conservar el mismo raw que un arco físico y recibir elemento gratis.

## Estado del proyecto

**Fase actual: diseño y preparación de datos.** Todavía no se han publicado cambios de balance ni se han modificado archivos del juego.

- Inventario extraído: 107 ramas de arco y 735 registros reales de progresión (todas las rarezas y niveles).
- Hitzones: 137 entradas (94 monstruos grandes y 43 pequeños).
- El inventario de la última mejora de cada rama está en [arcos_ultima_mejora.csv](reference/arcos_ultima_mejora.csv); es un resumen y no sustituye la edición de los 735 registros de progresión.
- La política de identidad de tercera/cuarta carga y de ajustes a todos los niveles está desarrollada en [Progresión completa y coherencia de cargas](docs/PROGRESION_Y_CARGAS.md).
- Las cifras y limitaciones de la extracción están documentadas en [Baseline y límites de datos](docs/BASELINE_DATOS.md).
- La propuesta de balance por fases está en [Diseño de balance](docs/DISENO_BALANCE.md).
- Los ejemplos de estadísticas y habilidades están en [Informe antes/después](docs/INFORME_EJEMPLO_ANTES_DESPUES.md).
- La secuencia prevista para editar y probar los archivos está en [Plan de implementación](docs/IMPLEMENTACION.md).

## Seguimiento

La primera tarea de implementación está en [Issue #1 — v0.1](https://github.com/NytsuProject/MHGU_ElemetalBow/issues/1). El proyecto está todavía en fase documental: no hay parche instalado ni recursos del juego modificados.

## Principios

1. **Especialización:** raw alto sin elemento frente a elemento alto con raw reducido.
2. **Variedad real:** Rapid, Pierce, Spread y Heavy deben tener opciones funcionales raw y elementales.
3. **Progresión completa:** se editarán todos los niveles de las 107 ramas, desde la primera mejora hasta el máximo.
4. **Identidad estable:** la cuarta carga conservará el tipo de la tercera, con o sin Load Up.
5. **Balance global:** no se aumentarán indiscriminadamente los hitzones ni se aplicarán multiplicadores de raw a todo el daño elemental.
6. **Iteración rápida:** cambios pequeños, identificables y fáciles de revertir.

## Alcance de la primera versión

La primera versión se centrará en el daño elemental de las flechas normales, las estadísticas de los arcos, el acceso a recubrimientos elementales y su capacidad. Los hitzones de monstruos y los datos de armaduras quedan separados hasta que sus estructuras estén verificadas.

## Fuentes y atribución

- Datos de referencia: extracción local declarada como **MHGU 1.4.0 – MHGU Recomp**, aportada para este proyecto.
- Mecánicas generales de arco: [manual oficial de Monster Hunter Generations](https://game.capcom.com/manual/MH_Gen/en/page-123.html).
- Fórmulas y valores de referencia: [Laxaria — Bow Damage Calculation & Motion Values](https://laxgg.blogspot.com/p/mhgen-damage-calculation-motion-values.html) y [Yet Another Weapon Guide — Bow (MHGU)](https://docs.google.com/document/d/1vuDNCYYhNvSPHMqPwoC2cyjF-qcuXztYsipi9jUZHa0/mobilebasic).
- Precedente comunitario de cambios de recubrimientos y distribución de arcos: [MHGU-Rebalanced-Mod](https://github.com/Potobc/MHGU-Rebalanced-Mod). Se consulta como referencia, no como base para copiar cambios.

Los documentos distinguen entre datos extraídos, referencias externas y propuestas todavía no implementadas.
