# Corrección de hitzones I08

## Regla corregida

La elegibilidad de I08 requiere únicamente:

1. Monstruo perteneciente a los 80 publicados por I07.
2. `estado_tabla == A`.
3. `nombre_resuelto == 1`.
4. `es_slot_interno == 0`.

No existe ningún umbral de Disparo para elegir una hitzone. `disparo` se conserva como dato físico real; no se promedia, sustituye ni intercambia con el elemento.

## Muestras separadas

| Muestra | Escenarios | Resultados | Uso |
|---|---:|---:|---|
| Todas las hitzones | 48054 | 192216 | principal |
| Representante sin filtro | 12057 | 48228 | secundaria |

- `all_eligible_hitzones`: A recorre todas las zonas de cada monstruo; B/C amplían sus monstruos guardados a todas las zonas elegibles. Es la evaluación principal.
- `representative_no_shot_filter`: A conserva una zona determinista por monstruo/tipo, pero sin filtro de Disparo. Sirve para aislar el efecto del filtro. B/C siguen ampliadas a todas sus zonas, como exige la directiva.
- Los IDs, CSV y resultados de ambas muestras son distintos y no se combinan.

## Efecto del muestreo

| Métrica | I07 | I08 representante | I08 todas |
|---|---:|---:|---:|
| Escenarios | 8422 | 12057 | 48054 |
| Hitzones únicas seleccionadas | 124 | 290 | 538 |
| Hitzones únicas favorables | 88 | 146 | 403 |
| Escenarios favorables | 3451 | 5022 | 15060 |
| Monstruos con escenarios favorables | 75 | 79 | 79 |

La comparación directa separa tres efectos:

1. **Filtro de Disparo:** I07 frente a la muestra representativa sin filtro. Si la zona representante cambia, el cambio se atribuye al conjunto de elegibilidad, no a parámetros.
2. **Ampliación a todas las hitzones:** representante sin filtro frente a todas las hitzones.
3. **Población/datos/modelo:** los 80 IDs y los hashes son iguales. Todos los escenarios coincidentes I07/I08 se recalculan y exigen igualdad exacta en daño físico, elemental, total y diferencia porcentual. La agregación se detiene si aparece una discrepancia.

## Independencia estadística

Cada fila conserva perfil, monstruo, hitzone, parte, elemento, familia, etapa, carga, componentes de daño, total, diferencia porcentual, banda y estado. Para la selección, A/B se colapsan en una unidad paquete/partición/perfil/monstruo/objetivo; las etapas no vuelven a pesar. La dispersión por etapa usa medianas etapa × monstruo en una agregación separada. Los estadísticos posteriores dan un peso igual a cada monstruo; un monstruo con más hitzones no pesa más.

Se publican ambos niveles, p10/p90, monstruos con derrota, monstruos con cualquier pérdida, monstruos con ventaja excesiva y medianas excesivas cuando la banda es única. Las bandas mixtas no reciben una banda inventada: se conservan sus conteos y se publican separadas en `RESUMEN_POR_BANDA_I08.csv`.

## Gates

Los gates se calculan por escenario y por unidad monstruo. La selección principal usa la ponderación por monstruo. Una métrica ausente no aprueba un gate. Las tasas de pérdida y exceso por monstruo usan la mediana interna para derrota y cualquier exceso interno para ventaja excesiva; esta última regla es conservadora y queda declarada. Las victorias y derrotas son estrictas; los empates se reportan aparte y no cuentan como victorias de Raw.
