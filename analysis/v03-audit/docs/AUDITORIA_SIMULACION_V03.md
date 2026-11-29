# Auditoría del simulador y balance v0.3

## Alcance y reproducibilidad

El trabajo se realizó en la copia local del simulador. Las dos bases SQLite se abrieron con `mode=ro`; no se escribió en `C:\GU\Windows-MHGURecomp\data`. El repositorio GitHub se consultó solo en lectura y no se hizo commit ni push. La carpeta local no tiene metadatos `.git`, por lo que no es posible certificar el estado de trabajo del repositorio enlazado desde esta copia.

El guion original de la simulación preliminar no estaba en el árbol. `scripts/reproduce_v03_pre_audit.py` reconstruyó las entradas documentadas y reprodujo los 19 valores visibles del informe anterior a su precisión de 0,1. Eso verifica las cifras publicadas, pero no las fórmulas ni la legalidad de su build: aquella usaba puntos de habilidades introducidos manualmente como si fueran una build con “80 puntos”.

Se corrigieron fórmulas en `damage_model.py` y se congeló una copia anterior como `damage_model_pre_audit_snapshot.py`. La entrada, versiones y SHA-256 se registran en `audit_v03/input_manifest.json`; la reproducción está en `audit_v03/pre_audit_reproduction.json`.

## Errores corregidos

1. Pierce Lv1 usaba MV 5 en cada impacto; la tabla técnica de MHXX da tres impactos de MV 4.
2. TrueShot Up se estaba tratando como bono elemental. La evidencia de skills especifica que TrueShot Up no aumenta el componente elemental de arco; ahora solo multiplica el raw del Power Shot.
3. El Power Shot adicional de Valor se aplicaba también al elemento; ahora ×1,30 solo modifica raw.
4. El modelo agotaba el recubrimiento elemental a 50 usos; la cantidad de carga local y Kiranico es 20. Potencia usa 50.
5. Se revisó el truncamiento: el modelo trunca por separado producto de MV/carga/bonos/coating y distancia en raw, y el producto de carga/coating/bono elemental antes del hitzone elemental. Se combinan componentes por impacto para el daño de HP.
6. El reparto de hitzones anterior colocaba todos los impactos en un punto. Ahora los informes separan óptimo, ruta configurable de impactos y varios monstruos.
7. Las cuatro armas señaladas se comprobaron por nivel final, no por nombre de rama solamente; ver tabla abajo.

## Inventario de factores

Los MVs y coeficientes provienen de documentación técnica de MHXX/MHGU. Son evidencia del juego de esa generación, no medición del ejecutable Recomp. El modelo no estima cadencia, stamina, animaciones, hitstop, estados de misión ni errores de trayectoria. No se debe leer el resultado como DPS.

### Componente físico

| Factor | Valor/fórmula del modelo | Aplicación | Condición, orden y limitación |
|---|---|---|---|
| Raw verdadero | Raw mostrado ÷ 1,2 + bonos planos modelados | Físico | Una vez por impacto; el factor 1,2 es el coeficiente de arco MHGU. |
| MV y cantidad | Rapid: Lv1 12; Lv2 12+4; Lv3 12+4+3; Lv4 12+4+3+2; Lv5 12+4+3+3. Spread Lv1 4+5+4; Lv2 5+6+5; Lv3 4+5+5+5+4; Lv4 4+5+6+5+4; Lv5 5+5+6+5+5. Pierce Lv1 3×4; Lv2 4×4; Lv3–5 5×4. Heavy Lv1–5: 11,14,17,19,20. | Físico por impacto | La ruta B asigna un hitzone por cada flecha/tick; Pierce Lv1 corregido. |
| Carga | C1 ×0,4; C2 ×1; C3 ×1,5; C4 ×1,7 | Físico | Antes de distancia, afinidad y hitzone. |
| Shot Up | Rapid ×1,10; Pierce ×1,10; Spread ×1,30; Heavy ×1,10 | Físico | Habilidad correspondiente activa; no se aplica a elemento. |
| Power coating | Lv1 ×1,35; Lv2 ×1,50 | Físico | Capacidad asumida 50; la fórmula de daño respalda componente raw. |
| Distancia | Multiplicador configurable; pruebas usan ×1,50 | Físico | Se aplica después del truncamiento de potencia del proyectil. ×1,50 es escenario elegido, no una medición por patrón/posición. |
| Afinidad | positivo: promedio entre normal y ×1,25; negativo: ×0,75 | Físico | Se calcula por impacto. WEX suma +50 cuando el registro marca hitzone de disparo ≥45. |
| Critical Boost | crítico raw ×1,40 en lugar de ×1,25 | Físico | Si activa; no aumenta elemento. |
| Attack Up | flat de raw según nivel activo | Físico | Skills del modelo: +10/+15/+20 true raw para los niveles modelados. |
| TrueShot Up | Power Shot raw ×1,20 | Físico | Solo Power Shot; no se aplica al elemento. |
| Power Shot | El seguimiento usa la siguiente carga disponible; ataque de la secuencia | Físico y elemento base | `charge=3`, combo `power`: disparo C3 + seguimiento C4 si Load Up está activo; de lo contrario, C3. El tiempo y stamina no se calculan. |
| Power Shot Valor adicional | ×1,30 | Físico | Solo impacto extra de Valor; no se aplica al elemento. |
| Heavy | MVs anteriores | Físico | El 1,1 de daño a la durabilidad de partes no es daño a HP y no se suma. |
| Hitzone físico | Disparo (%) por impacto | Físico | Multiplica después de distancia/afinidad; quest multiplier=1 en tablas. |
| Multiplicador de misión | ×1,0 en las pruebas | Físico + elemento | Modelo aplica el factor y truncamiento al resultado combinado por impacto; no se modela variación de quest. |

### Componente elemental

| Factor | Valor/fórmula del modelo | Aplicación | Condición, orden y limitación |
|---|---|---|---|
| Elemento base | Valor de la columna local usado directamente (p.ej. 30) | Elemental | Base de arma; sin elemento = 0. No se midió la presentación del menú de Recomp. La tabla local invierte algunos nombres Hielo/Dragón y su registro de discrepancias los remapea. |
| Carga | C1 ×0,70; C2 ×0,85; C3 ×1; C4 ×1,125 | Elemental por impacto | Separado del MV físico y antes del hitzone elemental. |
| Element Atk Up | +1: ×1,05 +4; +2: ×1,10 +6; global +10%; parte porcentual combinada limitada a ×1,20 | Elemental | Solo elemento. No se inventa aplicación en talentos no activados. |
| Element coating | Lv1 ×1,35; Lv2 ×1,50; capacidad asumida 20 | Elemental | El manual confirma aumento elemental y Kiranico capacidad 20; multiplicadores numéricos de Lv1/Lv2 son referencia comunitaria, falta una medición de Recomp. |
| Critical Element | ×1,35 en impactos que critican | Elemental | Bow-specific; calculado según afinidad por impacto. No modifica raw. |
| PowerShot elemental v0.3 | ×1,10 | Elemental | Propuesta del proyecto, no mecánica original confirmada; se varía en sensibilidad. |
| Shot Up elemental v0.3 | ×1,05 | Elemental | Propuesta del proyecto, no efecto original de Shot Up confirmado; se varía en sensibilidad. |
| TrueShot/Valor | ×1,0 | Elemental | Ninguno de esos bonos físicos se traslada al elemento. |
| Hitzone elemental | Columna del elemento (%) por impacto | Elemental | Independiente del hitzone de disparo; sin distancia. Hielo y Dragón se separan por columna. |
| Caps / redondeo | Element skills porcentuales hasta ×1,20; floor en núcleo por impacto | Elemental | Se calcula por cada impacto, luego el hitzone; el valor final de daño HP trunca por resultado físico+elemental. |

### Cuarta carga y recubrimientos

La regla v0.3 sustituye solo el tipo de la carga 4 con el tipo de la carga 3 y conserva el nivel C4. No sustituye el nivel, no cambia C1–C3 y no aplica de nuevo al Power Shot: el Power Shot busca el registro de la siguiente carga. La regla también alcanza arcos Raw si tienen un tipo definido en C3. La diferencia Raw entre variantes es por patrón, no por reducción de Raw.

El número de unidades consumidas por un disparo, Power Shot, secuencia o flecha no se encontró confirmado específicamente para Recomp en el material local. Por eso se mantienen tres escenarios de consumo: una unidad por liberación (base de este informe), una por secuencia de dos disparos y una por flecha/impacto. No se debe tomar 60 como tiempo de cacería: son 60 liberaciones del arco.

## Auditoría de cuatro discrepancias de armas

| Perfil | Arco elegido para v0.3 | Arco preliminar | Hechos locales y razón de selección |
|---|---|---|---|
| Fuego / Spread | Hecate Moonsculptor, rama 55 Lv5 | Great Kut-Ku Stave, rama 31 Lv8 | Hecate: raw260/Fuego32, Spread4 C3, Heavy5 C4, 3 ranuras, E1+E2. Tras regla C4, obtiene Spread5. Kut-Ku: raw270/Fuego25, Spread3 C3, Pierce4 C4, 0 ranuras, Power1+2/E1. Hecate representa mejor el especialista Spread elemental; Kut-Ku conserva más raw/coatings físicos. |
| Fuego / Pierce | Firewaltz Bow, rama 77 Lv15 | Rubescent Saule, rama 16 Lv7 | Firewaltz: raw270/Fuego31, Pierce4→Pierce5, Power1/E2, 0 ranuras. Rubescent: raw300/Fuego22, Pierce4→Pierce4, Power2/E1, 2 ranuras. Firewaltz es el representante elemental; Rubescent es mejor compromiso raw/coatings/ranuras. |
| Agua / Spread | Heedful Elizabeth, rama 104 Lv3 | Kingpincer Warbow, rama 11 Lv8 | Heedful: raw250/Agua30, Spread5 C3, Pierce5 C4, 2 ranuras, E1+2; con regla C4 queda Spread5. Kingpincer: raw260/Agua26, Spread4→Spread4, una ranura, Power1/E2. Heedful encaja mejor en el perfil Spread elemental. |
| Dragón / Rapid | Triumph and Testament, rama 92 Lv3 | Hamal Bow, rama 50 Lv6 | Triumph: raw300/Dragón35, Rapid4→Rapid5, 0 ranuras/recubrimientos originales. Hamal: raw360/Dragón30, afinidad −25%, Rapid3→Heavy4, una ranura, Power2/E2. No hay ganador universal: Triumph es el representante Rapid elemental; Hamal es alternativa con más raw y recubrimientos, menor afinidad y peor carga de flecha. Deben conservarse ambos en pruebas de selección final. |

La base de discrepancias local registra la inversión de etiquetas Hielo/Dragón en un conjunto de filas y la corrección frente a referencias. Los resultados usan las columnas elementales correspondientes al elemento que declara cada arco; las etiquetas del CSV anterior no se reutilizaron como verdad.

Los valores y niveles de las armas seleccionadas se contrastaron con el catálogo [MHGU Bow de Kiranico](https://mhgu.kiranico.com/bow). No existe un único arco “mejor” sin fijar build y estilo: la selección de arriba representa el patrón elemental final que el balance intenta especializar; Hamal queda como alternativa que debe medirse junto a Triumph and Testament.

## Evidencia técnica y límites

- La tabla de carga, MVs, tipos de flecha, Pierce 1 y Heavy está contrastada con [Kuroyonhon MHXX Bow mechanics](https://kuroyonhon.com/mhxx/memo/15.php), referencia técnica comunitaria del juego.
- Las etapas de truncamiento de daño raw/elemento se contrastaron con [Kuroyonhon MHXX Damage Simulator](https://kuroyonhon.com/mhxx/d/dame.php).
- El efecto de TrueShot Up y Critical Element se cotejó con [MHXX skill table](https://www.kuroyonhon.com/mhxx/program/skill.php). El bono Valor se cotejó con [prueba técnica de Valor](https://kuroyonhon.com/mhxx/memo/54.php).
- El [manual oficial de Capcom para MHXX Bow](https://game.capcom.com/manual/MHXX/pre/page/2/3) documenta niveles de carga, tipos de flecha y efecto de coatings, pero no publica todos los multiplicadores numéricos.
- Capacidad inventariable: [Power Coating Lv2, 50](https://mhgu.kiranico.com/item/5bd69), [Element Coating Lv1, 20](https://mhgu.kiranico.com/item/5abdb). Kiranico no valida el consumo real durante Recomp.
- El daño se presenta como proyección: faltan comprobación en runtime Recomp de truncamiento, patrón/carga, cuarto disparo y consumo; también mediciones de cadencia, stamina y trayectoria.
