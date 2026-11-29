# Auditoría final v0.3 — Iteración 02

## Respuestas a las preguntas

1. **¿Se evaluaba mal el nivel de habilidades?** Sí. La prueba booleana de árbol confundía árbol activo con objetivo alcanzado. La reconstrucción encontró 12 objetivos previos contados en nivel inferior: ocho Element Atk +1 donde se buscaba +2 y cuatro Attack Up +1 donde se buscaba +2.
2. **¿Cuántas builds cambiaron?** 19 de 19 best-found builds comparadas cambiaron al menos una pieza o joya.
3. **¿Cuántas parejas son realmente comparables?** 0 de 15 parejas modo A alcanzaron los siete objetivos en ambas builds. Al comparar rol por rol hay 41 coincidencias de nivel requerido entre 105 oportunidades; esto no equivale a una pareja completa. Las 15 parejas modo B gastan igual número de ranuras, pero no tienen requisito de skills equivalentes.
4. **¿Qué perfiles no llegaron a sus objetivos?** Los 19 perfiles quedaron por debajo de 7/7 en la frontera retenida. Trece llegaron a 4/7; Spread/Agua, Spread/Hielo, Spread/Trueno, Spread/Dragon, Raw/Pierce y Raw/Heavy llegaron a 3/7. Búsqueda heurística no prueba que esos objetivos sean imposibles.
5. **¿La sensibilidad C4 anterior comparaba condiciones distintas?** Sí. El lado elemental tenía re-tipado OFF y Raw reutilizaba el resultado ON.
6. **¿Qué cambia al aplicar la misma configuración a ambos?** Para el caso OFF/OFF, la media pasa de −25,59% a −20,84% en modo A (+4,75 puntos), y de −32,56% a −27,18% en modo B (+5,38). Cambian 40/75 y 25/75 matchups, respectivamente. Todas las demás filas de sensibilidad recalculan ambos lados.
7. **¿Qué perfiles siguen por debajo de Raw?** En la media generalista de modo A, los 15 perfiles elementales. En modo B, 14 de 15; Pierce/Hielo promedia +1,12%. Las tablas por perfil están en **RESULTADOS_BALANCE_V2.md**.
8. **¿Cuáles son los relativamente fuertes?** En modo A, Spread/Hielo (−4,91%), Pierce/Hielo (−2,21%) y Spread/Agua (−6,14%) se acercan más a Raw. En modo B, Pierce/Hielo (+1,12%) es el único promedio por encima; Pierce/Agua queda en −6,56%. Rapid elemental es débil en todos los promedios mostrados.
9. **¿Qué explica la brecha?** La sensibilidad asigna mayor efecto a la reducción Raw dentro de los factores probados: ×0,75 mejora el promedio en 3,17–3,41 puntos y ×0,65 lo empeora en 3,07–3,62. Bandas ±0,10 mueven 1,64–2,21 puntos; las propuestas de Power Shot y Shot Up mueven menos de 1,7 y 0,9. Aun así, el resultado también depende de builds no equivalentes, arma, patrón, habilidades, coatings y hitzones. No hay evidencia suficiente para atribuir causalidad a un solo factor.
10. **¿Qué es reproducible?** Hashes verificados de las dos bases locales, modelo de origen y entradas originales; builds, parejas, 19 perfiles, escenarios A/B/C y sensibilidad de 1.650 comparaciones se guardan con datos suficiente para inspección. Las pruebas v2 se ejecutaron nuevamente y su registro está en **audit_v03_v2/test_results_v2.txt**. El manifiesto contiene hashes y parámetros. “Reproducible” significa reproducir el simulador bajo la misma versión/configuración, no replicar el juego.
11. **¿Qué falta medir en MHGU Recomp?** Consumo de coatings por acción, Power Coating Lv1, nivel/tipo real de C4 y Power Shot posterior, orden de truncamiento, afinidad y efectos de skills en runtime, ruta/alcance y hitzones en impactos, más cadencia, stamina, animación, hitstop y estado de misión.
12. **¿Hay base para proponer v0.4?** No como cambio definitivo. La auditoría identifica una brecha de Raw y perfiles candidatos a investigar, pero las parejas completas comparables son cero y falta validación en Recomp. Mantener v0.3 y no fijar multiplicadores nuevos es la decisión respaldada por estos datos.

## Revisión de mecánicas y nivel de confianza

El modelo separa daño físico y elemental y guarda MV, nivel y hitzone por impacto. La carga, MVs de Rapid/Spread/Pierce/Heavy, Shot Up físico, TrueShot Up físico del Power Shot, Critical Boost, Weakness Exploit, Critical Element, afinidad, coatings, hitzones separados, distancia, multiplicador de misión y truncamiento se revisaron contra la descripción de Iteración 01. En esta iteración no se cambió deliberadamente una fórmula de daño por el resultado que produce; se añadieron parámetros explícitos para ejecutar la misma regla con distintos factores.

La regla propuesta de C4 cambia el tipo, conserva el nivel numérico y deja que Power Shot seleccione la siguiente carga; la prueba unitaria verifica el comportamiento del código, no que Recomp use esa regla. Power Shot elemental ×1,10 y Shot Up elemental ×1,05 siguen siendo propuestas del proyecto. TrueShot Up y el bono de Valor se mantienen solo en el componente físico del modelo.

Los valores técnicos de MHGU/MHXX usados en el modelo son referencias de generación y documentación, no mediciones del ejecutable Recomp. El consumo base de coating (una unidad por liberación), capacidad aplicada al combate, multiplicadores numéricos de Power Coating Lv1, y orden exacto de redondeo dentro de Recomp conservan incertidumbre. Las pruebas automáticas confirman las fórmulas implementadas, no las reglas del juego.

## Integridad, alcance remoto y datos

Las bases originales se abrieron en modo de solo lectura y sus hashes coinciden con el manifiesto de Iteración 01. No se incluyeron en el paquete. No se modificó **C:\GU\Windows-MHGURecomp\data**. La copia local no contenía analysis/v03-audit/README.md; se leyó desde la rama de referencia y se contrastó con publish_package_v03/README.md. El directorio local no tiene .git, así que no sirve como checkout para certificar el estado Git local. La carpeta Iteración 02 se publica en la rama review/v03-audit-fixes, basada en la revisión especificada, sin merge y sin modificar main.

