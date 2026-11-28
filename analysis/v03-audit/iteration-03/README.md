# Iteración 03 — Directriz de especialización elemental

Este paquete evalúa la directriz nueva con los pares de builds corregidos de Iteración 02, compara cuatro paquetes exploratorios, barre hitzones favorables y neutrales, y añade una pantalla de progresión por rareza y desbloqueo de equipo.

## Archivos

- `docs/DECISION_DIRECTRIZ_BALANCE.md`: lectura y recomendación.
- `scripts/damage_model_v3.py`: copia experimental del modelo v2; permite variar capacidad y multiplicadores de recubrimiento elemental sin modificar la app ni Iteración 02.
- `scripts/evaluate_packages_v3.py`: simulación de paquetes, escenarios A/B/C y hitzones neutrales.
- `scripts/evaluate_progression_builds_v3.py`: builds con piezas y joyas de receta local, filtradas por rango y desbloqueos; igualdad de gasto de ranuras.
- `results/resumen_paquetes_v3.json`: resumen y definiciones completas de paquetes.
- `results/equal_slot_builds_v2.json`: copia de los pares de build de Iteración 02 usados como entrada.
- `results/comparaciones_paquetes_v3.csv`: 8.610 comparaciones detalladas.
- `results/progresion_armas_sin_habilidades_v3.csv`: selección preliminar de armas por ventana de rareza, sin habilidades.
- `results/auditoria_rareza_armas_elegidas_v3.csv`: diferencia de rareza entre las armas usadas en los pares de Iteración 02.
- `results/builds_progresion_v3.json`: pares de builds por etapa proxy y sus piezas, joyas y habilidades.
- `results/comparacion_builds_progresion_v3.csv`: tabla compacta de daño por build y paquete.
- `results/input_manifest_v3.json`: hashes de las bases y del archivo de pares de entrada.

## Reproducción

Desde la carpeta raíz del simulador:

```powershell
python analysis/v03-audit/iteration-03/scripts/evaluate_packages_v3.py
python analysis/v03-audit/iteration-03/scripts/evaluate_progression_builds_v3.py
```

Las dos bases se abren en modo solo lectura. La rama de GitHub, la instalación del juego y las bases de datos no se modifican.

## Alcance

Los paquetes son hipótesis de prueba, porque el estudio anterior solo había definido sus nombres, no sus parámetros. Los escenarios usan 60 liberaciones de arco y no estiman DPS. La ventana de rareza es una aproximación de progresión: la base local de arcos no contiene recetas ni puertas de desbloqueo de armas. La búsqueda de builds es acotada y no demuestra optimalidad global. No hay tabla local de talismanes.
