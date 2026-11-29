# Recomendación final — Iteración 04

Fecha: 2026-11-28.  
Estado: candidatos experimentales. Ningún paquete está aprobado para implementar.

## 1. Decisión

**No aprobaría E, F ni G como balance final.** G es el único candidato que merece pasar a una validación limitada dentro de MHGU Recomp, porque ofrece la mejor cobertura global, la única media Rapid positiva y el mejor mínimo favorable. Esa validación debe servir para comprobar mecánicas y calibrar una nueva iteración, no para implementar G tal como está.

- **G:** 608/762 victorias favorables, +20,4546%, mínimo −30,7343%. Rapid +2,5809%, Spread +26,4633%, Pierce +32,3194%.
- **F:** mejor referencia de progresión, 25/29 en ruta y +17,1203%, pero no actúa por familia en el catálogo.
- **E:** mejor control del exceso, pero Rapid cae a −11,6090% y solo gana 490/762.
- **Raw:** mantiene 900/900 victorias en objetivos neutrales/resistentes con todos los paquetes.

G no cumple la filosofía: Rapid aún pierde 128 filas favorables, Spread y Pierce superan las bandas y la progresión deja siete derrotas en ruta.

## 2. Respuestas concretas

### 1. ¿Qué factor Raw debería tener Rapid?

Usaría **`rawFactor` 1,00 como base de la siguiente ronda**, no una penalización de 0,70–0,80. Es el valor con el que G deja a Rapid con media positiva en el catálogo. No generalizaría el `rawFactorDelta` +0,10 de progresión de G: en Bajo produce +34,7134% medio y en G regular +26,3811%, por encima de lo deseado.

La validación debe decidir si algunas ramas necesitan 1,00, más Raw físico o mejores motion values. Un factor global mayor no está justificado.

### 2. ¿Qué factor Raw debería tener Spread?

Mantendría **`rawFactor` 1,00**. El exceso de Spread no se explica por Raw sobrado; su ganancia elemental y sus secuencias siguen siendo altas. Subir Raw empeoraría el problema. Si una rama concreta tiene déficit físico, como Hecate Moonsculptor o Heedful Elizabeth, debe compensarse con menos elemento u otro recorte.

### 3. ¿Qué factor Raw debería tener Pierce?

Usaría **`rawFactor` 0,90**, como E y G. El grid de familia contiene seis candidatos Pierce con 0,90 y 36/36 victorias, variando el offset entre −0,20 y +0,30; 0,90 es una elección de contención, no el único valor probado. F usa `rawFactor` 0,80 en el catálogo; su `rawFactor` 1,00 pertenece a `byStage` de progresión y no debe trasladarse al catálogo.

### 4. ¿Qué multiplicadores elementales necesita cada familia?

No cambiaría las bandas elementales base en esta ronda: ≤20 ×2,00; 21–30 ×1,75; 31–40 ×1,50; >40 ×1,30. Los offsets son ajustes aditivos al factor de banda, no multiplicadores independientes.

Los offsets efectivos actualmente simulados son:

| Ámbito | Rapid | Spread | Pierce |
|---|---:|---:|---:|
| G, catálogo | +0,50 | −0,40; Dragón −0,30 | −0,40 |
| G, progresión | +0,70 | −0,20; Dragón −0,10 | −0,20 |

Para la siguiente ronda conservaría estos valores solo como referencia experimental. Rapid necesita además una revisión física; Spread y Pierce necesitan recortes en claras y muy altas. No hay evidencia para una nueva banda elemental global.

### 5. ¿Qué elementos requieren excepciones?

**No aprobaría excepciones uniformes por elemento.** G usa `byProfile` en los 15 perfiles, lo que demuestra que la excepción se convirtió en recalibración sistemática.

Las prioridades son:

- Rapid/Hielo, Rapid/Agua y Rapid/Trueno: revisión física o de secuencia; no más elemento global.
- Spread/Fuego y Spread/Agua: mayor recorte.
- Los cinco Pierce: recorte; Pierce/Trueno además conserva derrotas puntuales.
- Rapid/Dragón y Spread/Dragón: revisar por zona y banda antes de mantener una excepción propia.

Cualquier excepción futura debe justificarse en calibración y validarse en un split nuevo.

### 6. ¿Qué ramas necesitan cambiar sus estadísticas?

Las señales más claras son:

| Rama | Señal | Dirección a estudiar |
|---|---|---|
| Ashen Vainglory | Rapid, Raw 300 frente a referencia 360 | Raw físico, motion value o progresión temprana |
| Elysian Manna | Rapid, Raw 260 | Recuperar físico antes de subir elemento |
| Fullpelt Bow | Rapid, Raw 260 | Recuperar físico y revisar C4 |
| Ultrasonic | Rapid, Raw 270 | Recuperar físico y revisar C4 |
| Absolute Deviance / Cobalt Wildfire | Rapid de Alto, Raw 330/300 | Calibrar físico y elemento por etapa |
| Zilvolt Bow | Desviante, Raw 300 frente a 360 | Revisar físico o nivel de disparo |
| Ukanlos Worldreaver | Spread, Raw 340, elemento 13, afinidad −30 | Elemento/afinidad; no falta Raw |
| Hecate Moonsculptor / Heedful Elizabeth | Spread con déficit físico, pero exceso global | No subir Raw sin compensar elemento |
| Firewaltz Bow / Elderfrost Marksman / Thundercrash | Pierce de Desviante con resultados débiles o irregulares | Elemento, afinidad, habilidades o secuencia |

No se fijarán cantidades exactas de Raw/elemento hasta simular variantes de rama. La base no permite inventar una receta de mejora concreta.

### 7. ¿Qué mejoras intermedias necesitan adelantar o retrasar su potencia?

La base local no contiene la curva de mejoras de las armas, por lo que no se puede señalar un nodo exacto sin otro dato. A nivel de ventana:

- **Adelantar:** capacidad ofensiva de Rapid en Bajo y G regular, ya sea Raw físico, elemento o motion value.
- **Corregir antes de adelantar:** Spread de G regular; F y G tienen pérdidas en esa ventana.
- **Retrasar o segmentar:** la subida global de capacidad/recubrimiento de F, que lleva a Pierce de Bajo a +46,7512%.
- **Desviante:** revisar Pierce/Trueno y Rapid/Trueno por separado; no aplicar el mismo delta a toda la etapa.

### 8. ¿Qué arcos deberían cambiar sus tipos de disparo?

**Ninguno debería cambiar todavía.** Con `retypeC4=True`, C4 ya usa el tipo de C3 conservando su nivel; modificar el tipo almacenado de C4 no cambia el modelo.

Si Recomp confirma que la retipificación no es válida, los primeros candidatos a revisar son Ashen Vainglory, Fullpelt Bow, Ultrasonic, Hecate Moonsculptor, Heedful Elizabeth, Elderfrost Marksman y Thundercrash, porque sus C3 y C4 difieren. Esta es una lista de revisión, no una orden de cambio.

### 9. ¿Qué recubrimientos necesitan modificaciones?

No aprobaría capacidad 50 ni multiplicadores ×1,45/×1,60 para todos. Para la siguiente ruta usaría **capacidad 20 y Element Coating ×1,35/×1,50** como hipótesis de partida, porque:

- Bajar de 50 a 20 reduce la media integral 17,68 pp.
- Sin recubrimientos elementales, Spread y Pierce aún tienen +11,8247% y +28,0511%.
- La capacidad global no corrige a Rapid y amplifica el exceso de las otras familias.

No modificaría Power Coating de Raw para resolver el balance elemental. Primero deben medirse en Recomp capacidad, consumo, agotamiento y compatibilidad.

### 10. ¿Cómo conseguimos que Rapid sea competitivo sin sobrepotenciar Spread y Pierce?

Con una combinación de:

1. `rawFactor` 1,00 para Rapid, sin subida global de etapa.
2. Revisión física/de motion value en las ramas Rapid de Bajo y G regular.
3. Offset elemental selectivo, no un aumento de las bandas para todos.
4. Recortes compensatorios en Spread/Pierce.
5. Evaluación etapa × familia y aceptación por fila, no por media global.

G demuestra que esto puede mejorar Rapid, pero también que el delta de etapa +0,10/+0,20 es demasiado amplio en progresión.

### 11. ¿Cómo evitamos ventajas excesivas como las de Iteración 03?

Aplicando restricciones duras además del promedio:

- Cero derrotas en enfrentamientos verdaderamente favorables.
- Mediana dentro de la banda de debilidad.
- p10 no negativa y mínimo visible por perfil.
- Techo de +25% en muy altas, salvo justificación individual documentada.
- Separación por familia, elemento y etapa; una familia no compensa otra.
- Split por monstruo y holdout nuevo para cada ronda.
- Raw debe conservar su victoria en neutral/resistente.

El integral alcanzó +203,2292% en una fila y +33,6592% de media; ninguna media global puede ocultar ese exceso.

### 12. ¿Cómo garantizamos que la especialización elemental compita durante todo el juego?

No se puede garantizar con los datos actuales. Se puede construir una garantía de diseño si:

1. Se completan las 60 combinaciones etapa/perfil o se documenta por qué faltan.
2. Se verifican recetas y desbloqueos reales.
3. Se afina por etapa × familia, no por etapa global.
4. Se corrigen Spread de G regular y Pierce/Trueno de Desviante.
5. Se evita subir Pierce de Bajo por encima de su banda.
6. Cada etapa supera los mismos criterios de victoria, mediana, p10 y máximo.

Las ventanas de rareza actuales son una pantalla, no una garantía de progresión.

### 13. ¿Qué paquete cumple mejor la filosofía de balance?

**Ninguno la cumple por completo. G es el mejor candidato para una validación limitada en Recomp**, no para implementación. F es la mejor base de progresión y E la mejor base de contención. La siguiente iteración debe tomar esas tres lecciones y crear un paquete etapa × familia, no otro ajuste global.

### 14. ¿Qué perfiles todavía necesitan ajustes?

| Perfil | Estado de G | Acción prioritaria |
|---|---|---|
| Rapid/Fuego | +8,1412%, 37/58 | Mejorar moderadas/claras y mínimo |
| Rapid/Agua | +0,1177%, 20/42 | Revisión física/de rama |
| Rapid/Hielo | −5,1573%, 21/57 | Prioridad máxima |
| Rapid/Trueno | +1,4566%, 32/70 | Revisión física y ruta |
| Rapid/Dragón | +13,7192%, 16/27 | Evitar exceso en moderadas |
| Spread/Fuego | +38,7896%, 58/58 | Recortar |
| Spread/Agua | +38,9882%, 42/42 | Recortar y corregir progresión |
| Spread/Hielo | +22,0416%, 50/57 | Recortar claras/muy altas; corregir G regular |
| Spread/Trueno | +15,2655%, 57/70 | Contener y corregir Bajo |
| Spread/Dragón | +18,8679%, 23/27 | Revisar excepción y G regular |
| Pierce/Fuego | +32,3124%, 58/58 | Recortar |
| Pierce/Agua | +32,6944%, 42/42 | Recortar |
| Pierce/Hielo | +30,2375%, 57/57 | Recortar |
| Pierce/Trueno | +34,3173%, 68/70 | Recortar y corregir dos pérdidas |
| Pierce/Dragón | +30,9667%, 27/27 | Recortar |

### 15. ¿Qué debe validarse en Recomp antes de implementar?

Prioridad:

1. Fórmula de daño, Raw verdadero, afinidad, Critical Element y orden de truncamiento.
2. Bandas elementales y aplicación a toda la rama.
3. Tipos/niveles C1–C4, motion values, impactos y Power Shot.
4. Si C4 puede retipificarse al tipo de C3 conservando nivel.
5. Capacidad y consumo real de Element/Power Coating, agotamiento y compatibilidad.
6. Multiplicadores reales de Element Coating 1/2 y Power Coating 1/2.
7. Efectos reales de habilidades y separación físico/elemental.
8. Hitzones y trayectorias medidas, no rutas configurables.
9. Cadencia, stamina, tiempo, fallos, aperturas y daño por secuencia.
10. Fabricabilidad, recetas, desbloqueos y equivalencia de builds por etapa.

El protocolo completo está en `VALIDACION_PENDIENTE.md`.

## 3. Siguiente iteración recomendada

1. Corregir el runner de ramas para variar Raw, elemento, afinidad, motion values y tipos C3/C4 por arma.
2. Incorporar curvas de mejora y recetas verificadas; conservar la pantalla por rareza como control.
3. Probar deltas etapa × familia, comenzando por Rapid de Bajo/G regular y Spread de G regular.
4. Mantener capacidad 20 mientras se valida el consumo real.
5. Usar un split de monstruos nuevo y no reutilizar el holdout ya observado.
6. Aplicar las restricciones de la respuesta 11 antes de seleccionar un candidato.
7. Validar primero las mecánicas en Recomp y solo entonces proponer implementación.

## 4. Evidencia final

- `results/RESULTADOS_PAQUETES_EFG.csv`: 11.352 filas; 1.000 sensibilidades corregidas; sin identidades duplicadas.
- `results/BUSQUEDA_PARAMETROS_I04.csv`: 343 filas.
- `results/ABLACIONES_I04.csv`: 1.702 filas.
- `results/PARAMETROS_PAQUETES_EFG.json`: configuraciones, split, resúmenes, limitaciones y hashes.
- Checkpoint de corrección: `checkpoints/20261128T213417332948Z/`.

**Decisión final: no implementar. G solo puede avanzar a validación limitada de mecánicas y calibración; requiere una nueva iteración antes de ser un balance aprobable.**
