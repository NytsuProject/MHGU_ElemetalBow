# Propuesta de balance v0.4 — sensibilidad, no implementación

## Decisión actual

**No recomiendo fijar todavía nuevos multiplicadores para v0.4.** La simulación v0.3 falla como verificación final por tres causas visibles: no hay talismanes en la DB local, las builds no activan las siete habilidades requeridas y no existe medición de los cambios de daño/consumo en MHGU Recomp. Este documento sí deja una prueba de sensibilidad reproducible para decidir qué variables medir primero; no cambia constantes definitivas ni datos de armas.

## Diseño del barrido

Se probó una variable a la vez contra los 15 perfiles y los mismos cinco matchups distribuidos de C (75 parejas). El resto de la parametría se conserva. Valores de raw: 0,65 / 0,70 / 0,75. Bandas elementales: calendario v0.3 y cada banda ±0,10. PowerShot elemental: ×1,00 / ×1,10. Shot Up elemental: ×1,00 / ×1,05. Regla C4: sin re-tipar / re-tipar a C3 conservando nivel. Es una prueba de sensibilidad, no una estimación de parámetros óptimos.

## Resultado agregado de sensibilidad

| Barrido | Raw esp. | Bandas elem. Δ | PS elem. | Shot Up elem. | Retipar C4 | Media Elem/Raw (75) | Perfiles con media + |
|---|---|---|---|---|---|---|---|
| base_v03 | 0.70 | +0.00 | 1.10 | 1.05 | sí | -28.30% | 1/15 |
| raw_factor_065 | 0.65 | +0.00 | 1.10 | 1.05 | sí | -31.83% | 0/15 |
| raw_factor_075 | 0.75 | +0.00 | 1.10 | 1.05 | sí | -25.04% | 1/15 |
| element_bands_minus_010 | 0.70 | -0.10 | 1.10 | 1.05 | sí | -30.20% | 0/15 |
| element_bands_plus_010 | 0.70 | +0.10 | 1.10 | 1.05 | sí | -26.82% | 1/15 |
| power_shot_element_off | 0.70 | +0.00 | 1.00 | 1.05 | sí | -29.80% | 0/15 |
| power_shot_element_110 | 0.70 | +0.00 | 1.10 | 1.05 | sí | -28.30% | 1/15 |
| shot_up_element_off | 0.70 | +0.00 | 1.10 | 1.00 | sí | -29.11% | 1/15 |
| shot_up_element_105 | 0.70 | +0.00 | 1.10 | 1.05 | sí | -28.30% | 1/15 |
| fourth_charge_retype_off | 0.70 | +0.00 | 1.10 | 1.05 | no | -30.33% | 1/15 |
| fourth_charge_retype_on | 0.70 | +0.00 | 1.10 | 1.05 | sí | -28.30% | 1/15 |

## Interpretación y recomendación de pruebas

En esta configuración de builds, la mayor mejora agregada de las variables unitarias fue Raw elemental ×0,75 (media −25,04% frente a −28,30% base); las bandas +0,10 dan −26,82%, y conservar C4 re-tipado mejora frente a dejarlo original. Ninguna variante eleva a más de 1/15 la cantidad de perfiles con media positiva. El paquete de siete habilidades aún no está representado, así que estos cambios no se deben convertir en números de parche.

### Propuesta de trabajo v0.4

1. Mantener los valores de v0.3 intactos en la implementación y tratar `Raw ×0,75` solo como candidato experimental de mayor prioridad; no generalizarlo como decisión final porque mejora también los perfiles fuertes y no resuelve resistencias elementales.
2. Probar por separado la regla C4 (tipo de C3, nivel C4) en juego. Esta regla eleva el potencial de algunos arcos al producir un patrón más útil, incluso Raw; no requiere alterar valores de elemento.
3. Medir físicamente las dos bonificaciones nuevas (Power Shot elemento ×1,10 y Shot Up elemento ×1,05). Si Recomp no las implementa como propuesta, retirarlas del escenario balanceado; las habilidades originales son físicas.
4. Antes de una v0.4 numérica, importar la tabla de talismanes verificable, construir pares con efectos activos comparables y medir los 5 matchups de C en Recomp.

## Riesgos / progreso LR-HR-G

Las pruebas usan armas finales G y armaduras G; no informan progreso LR/HR. El rebalanceo de ramas enteras desde el valor elemental final puede cambiar niveles de progreso y umbrales: las bandas aplican a toda la rama, no solo al arco final. Hace falta repetir el barrido con arcos LR/HR y armaduras accesibles por rango. Los perfiles con debilidad elemental 0 o baja son una razón de diseño para que Raw siga existiendo; no se recomienda forzar 15/15 victorias elementales.

## Pendientes de verificación

- Talismán: puntos, ranuras, rareza y legalidad real de combinación; hoy no hay tabla local.
- Consumo de coating por lanzamiento, PowerShot y flecha; el sensitivity registra tres hipótesis y no las confunde con dato medido.
- Recomp: lectura de raw/elemento final, MV y C4, redondeos, Critical Element, TrueShot Up, coating, daño por parte y multiplicador por quest.
- Capturar cadencia/stamina si luego se desea comparar daño por tiempo. Hasta entonces el output es daño por secuencia y 60 liberaciones, jamás DPS.
- Validar trayectorias de Spread/Pierce/Rapid con grabación o datos medidos; Escenario B/C son rutas configurables, no simulación geométrica.

## Reproducción

Desde la carpeta del simulador:

```powershell
python scripts/reproduce_v03_pre_audit.py
python scripts/solve_real_builds.py
python scripts/match_build_slot_budgets.py
python scripts/generate_v03_audit_results.py
python scripts/sensitivity_v04.py
python -m unittest discover -s tests -v
```

Los scripts de generación no sobrescriben artefactos. Se debe mover la salida anterior antes de volver a ejecutar un generador con guardia de escritura.
