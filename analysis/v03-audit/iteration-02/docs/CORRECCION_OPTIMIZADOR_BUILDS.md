# Corrección del optimizador de builds

## Defecto corregido

La lógica anterior podía considerar completo un objetivo por encontrar el árbol de habilidad entre las habilidades activas, sin verificar el nivel. Por ejemplo, 10 puntos de Ataque activan Ataque +1, pero no satisfacen una meta de 15 puntos para Ataque +2.

Al reconstruir el resultado anterior contra los umbrales reales de habilidades_activadas, aparecieron 12 objetivos acreditados de más: ocho objetivos elementales +2 que solo habían activado +1 y cuatro builds Raw con Ataque +1 en lugar de Ataque +2. Los perfiles y niveles están enumerados en **audit_v03_v2/baseline_comparison_v2.json**.

## Evaluación por nivel

El optimizador v2 extrae del catálogo local:

- ID del árbol, puntos acumulados y umbrales de cada nivel positivo.
- Habilidad y efecto realmente activados.
- Nombre objetivo y efecto que se busca.
- Puntos faltantes, progreso parcial y estado.

Cada objetivo registra los campos targetTreeId, targetPoints, targetSkillName, actualPoints, actualThreshold, actualSkillName, targetReached, pointsMissing y status.

Los estados distinguen reached, lower_tier, inactive y unavailable. fulfilled solo suma objetivos cuyo umbral real alcanza el solicitado. coverage y capped_vec conservan progreso parcial para ordenar candidatos, pero nunca lo convierten en objetivo cumplido. El orden de búsqueda prioriza objetivos completos y luego reduce la distancia pendiente.

El daño usa el efecto de la habilidad que la tabla dice que está activa en los puntos obtenidos; no inserta el efecto teórico del objetivo no alcanzado. Esto evita aplicar, por ejemplo, el bono de Ataque +2 cuando el build solo llega a Ataque +1.

## Objetivos revisados

Las siete familias se mantienen separadas por tipo de build:

| Rol | Raw | Elemental |
|---|---|---|
| Disparo | Rapid/Normal, Spread o Pierce según el perfil | Igual patrón |
| Carga | Carga+ | Carga+ |
| Disparo certero | TrueShot Up | TrueShot Up |
| Zona débil | Weakness Exploit | Weakness Exploit |
| Daño principal | Attack Up | Element Atk del elemento |
| Daño crítico | Critical Boost | Critical Element |
| Recubrimiento | Power Coating | Element Coating |

Los IDs, puntos y nombres ingleses/españoles se derivan del catálogo local y se incluyen por objetivo en **real_builds_v2.json**. El ID y el efecto descriptivo son la referencia cuando una etiqueta local traducida resulte ambigua.

## Efecto observado

Las 19 builds comparadas con Iteración 01 cambiaron en al menos una pieza o colocación de joyas. En la búsqueda v2, las builds best-found llegaron a 3/7 o 4/7 objetivos; ninguna llegó a 7/7. Es un resultado de la frontera heurística retenida, no una demostración de imposibilidad global.

Las pruebas nuevas comprueban Ataque +1/+2, habilidades inactivas, múltiples umbrales, orden de candidatos, coincidencia de niveles en parejas y aplicación del efecto realmente activado. La salida y la ejecución completa se documentan en **audit_v03_v2/test_results_v2.txt**.

