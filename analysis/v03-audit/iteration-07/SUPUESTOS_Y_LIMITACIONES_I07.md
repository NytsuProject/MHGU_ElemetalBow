# Supuestos y limitaciones I07

## Reglas de escenario

- Población: unión I04/I05, 94 monstruos; se excluyen por completo 72 y 105.
- Estado de hitzone: A, zona resuelta, no slot interno, `disparo >= 45`.
- Favorable: elemento ≥15; neutral: 5–14; resistente: ≤4. Es una regla de análisis I07, no una etiqueta del juego.
- Categoría A: misma build vacía, sin habilidades, y una zona representante determinista por monstruo/tipo:
  - favorable: mayor elemento, luego mayor `disparo`;
  - neutral: distancia a 10, luego mayor `disparo`;
  - resistente: menor elemento, luego mayor `disparo`.
- Categoría B: una build práctica completa, legal y con vector idéntico en ambos arcos. Se prueba primero la build elemental y después la Raw. No se busca una build nueva.
- Categoría C: builds prácticas guardadas; no es evidencia causal del arma.
- Todas usan 60 disparos, quest 1,0, distancia 1,5, estado A, secuencia Power y recubrimiento auto por arma.
- A cubre matchups transversales para análisis de sensibilidad del arma; no afirma que esa progresión esté disponible en cada quest.

## Dependencia

Cada fila es una condición de simulación, no un ensayo independiente. `independentUnitId` y `dependencyGroupId` son el monstruo. También se registran grupos de pareja/arma e hitzone. Como máximo hay 80 unidades monstruo, no 8422 observaciones independientes.

## Selección y optimización

Se prueban cuatro configuraciones: referencia BASELINE previa y tres candidatos acotados A/B/C. B es I05 seleccionado; A resta 0,10 Raw/elemento por celda; C suma 0,10, con límites explícitos. No hay búsqueda exhaustiva ni aleatoriedad.

El objetivo usa solo calibración I05 y categorías A/B. Penaliza pérdidas favorables, ventajas > banda+5 pp, valores bajo banda, victorias elementales neutrales/resistentes, dispersión entre perfiles/etapas y concentración de victorias en un monstruo. C no entra en el objetivo porque no aísla el arma.

Gates de simulación: pérdidas favorables ≤5%, excesos ≤5%, Raw gana ≥50% en neutral/resistente, dispersión de medianas ≤20 pp, ningún monstruo aporta >25% de victorias, 15 perfiles y 10 celdas activas. Superarlos no equivale a aprobar el balance.

## Limitaciones decisivas

1. No hay mediciones Recomp ni pruebas manuales.
2. Los MVs, constantes de carga, distancia, críticos y recubrimientos siguen siendo supuestos del modelo.
3. La partición de validación I05 se usa solo como exploración; no es evidencia independiente y no se utiliza para elegir parámetros.
4. Las builds comunes son legales según slots/runtime, pero las recetas MHGU y talismanes siguen sin verificación.
5. Solo 80 monstruos aportan escenarios ejecutables; las combinaciones ausentes quedan en `DISPONIBILIDAD_ESCENARIOS_I07.csv`. Las celdas `G_regular_proxy/Pierce` y `Desviante_rareza_11/Spread` permanecen `unavailable_no_elemental_bow_in_proxy`.
6. A usa una zona representante por tipo; B/C usan todas las zonas elegibles de sus cinco monstruos guardados.
7. Las 29 parejas originales no son equivalentes. B construye una comparación común solo con builds ya guardadas; C permanece no causal.
8. La etapa por rareza no prueba desbloqueo ni progresión real.
9. Auto recubrimiento y capacidad modelada no miden inventario, consumo real, stamina, DPS, precisión ni tiempo.
10. Ningún resultado autoriza implementar el mod, cambiar el juego o afirmar que una configuración es definitiva.
