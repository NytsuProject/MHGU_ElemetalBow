from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import damage_model as dm
AUD=ROOT/'audit_v03'
OUTS=[ROOT/'docs'/'AUDITORIA_SIMULACION_V03.md',ROOT/'docs'/'VALIDACION_BUILDS_V03.md',ROOT/'docs'/'RESULTADOS_BALANCE_V03.md',ROOT/'docs'/'PROPUESTA_BALANCE_V04.md']
for p in OUTS:
    if p.exists(): raise FileExistsError(f'Refusing to overwrite {p}')
CAT=dm.load_catalogs()
profiles=json.loads((AUD/'real_builds_verified.json').read_text(encoding='utf-8'))['profiles']
source_by={p['label']:p for p in profiles}
pairs=json.loads((AUD/'equal_slot_builds_verified.json').read_text(encoding='utf-8'))['pairs']
sim=json.loads((AUD/'sim_results_verified.json').read_text(encoding='utf-8'))
sens=json.loads((AUD/'sensitivity_v04.json').read_text(encoding='utf-8'))
bow_by={int(x['id_nivel']):x for x in CAT['bows']}
jewel_by={int(x['id_joya']):x for x in CAT['jewels']}
tree_by={int(x['id_arbol']):x['nombre_es'] for x in CAT['trees']}

def pct(n): return f'{n:+.2f}%'
def md_table(headers,rows):
    return '| '+' | '.join(headers)+' |\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('| '+' | '.join(str(x).replace('|','/') for x in row)+' |' for row in rows)
def build_text(p,placements,budget):
    b=bow_by[int(p['bowId'])]
    used_by={k:0 for k in p['slotsByEquipment']}
    for j in placements:used_by[j['equipment']]=used_by.get(j['equipment'],0)+int(jewel_by[int(j['jewelId'])]['ranuras_requeridas'])
    charges=', '.join(f"C{i} {b.get(f'carga{i}_tipo')} Lv{b.get(f'carga{i}_nivel')}" for i in range(1,5) if b.get(f'carga{i}_tipo'))
    coats=', '.join(k for k in ('power_1','power_2','elemento_1','elemento_2') if b.get(k)) or 'ninguno'
    out=[f"**{p['label']} — {b['nombre_en']} (rama {b['nombre_final_en']}, nivel {b['nivel']})**",
         f"- Arco: raw {b['raw']}, {b['elemento']} {b['elemento_valor']}, afinidad {b['afinidad']}%, {charges}; ranuras de arma {p['weaponSlots']}; coatings originales: {coats}."]
    for piece in p['pieces']:
        skill=', '.join(f"{tree_by.get(int(t),t)} {v:+d}" for t,v in piece['skills'].items()) or 'sin puntos'
        equipment=PARTS[piece['slot']]
        out.append(f"- {piece['slot']}: {piece['nameEn']} / {piece['nameEs']} — {piece['slots']} ranuras, {used_by.get(equipment,0)} usadas; {skill}; receta local: {piece['recipeRows']} filas.")
    jewels=[]
    for j in placements:
        item=jewel_by[int(j['jewelId'])]
        jewels.append(f"{item['nombre_es']} ({item['ranuras_requeridas']}) → {j['equipment']}")
    out.append('- Talismán: ninguno; la base local no contiene talismanes.')
    out.append('- Joyas: '+('; '.join(jewels) if jewels else 'ninguna')+'.')
    out.append(f"- Habilidades activas comprobadas por el modelo: {', '.join(p['activeSkillsMatched']) or 'ninguna'}; {sum(p['targetSkillsActiveMatched'].values())}/7 objetivos del set.")
    cap=sum(p['slotsByEquipment'].values())
    distribution=', '.join(f"{k} {used_by.get(k,0)}/{v}" for k,v in p['slotsByEquipment'].items())
    out.append(f"- Ranuras usadas/disponibles por equipo: {distribution}. Total: {p['usedSlotsMatched']}/{budget} joyas consumidas; {cap} ranuras físicas disponibles. Factibilidad: las cinco piezas y joyas tienen receta en la base local; no se pudo verificar talismán ni inventario personal.")
    return '\n'.join(out)

# Audit and formula inventory.
audit='''# Auditoría del simulador y balance v0.3

## Alcance y reproducibilidad

El trabajo se realizó en la copia local del simulador. Las dos bases SQLite se abrieron con `mode=ro`; no se escribió en `C:\\GU\\Windows-MHGURecomp\\data`. El repositorio GitHub se consultó solo en lectura y no se hizo commit ni push. La carpeta local no tiene metadatos `.git`, por lo que no es posible certificar el estado de trabajo del repositorio enlazado desde esta copia.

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

## Evidencia técnica y límites

- La tabla de carga, MVs, tipos de flecha, Pierce 1 y Heavy está contrastada con [Kuroyonhon MHXX Bow mechanics](https://kuroyonhon.com/mhxx/memo/15.php), referencia técnica comunitaria del juego.
- Las etapas de truncamiento de daño raw/elemento se contrastaron con [Kuroyonhon MHXX Damage Simulator](https://kuroyonhon.com/mhxx/d/dame.php).
- El efecto de TrueShot Up y Critical Element se cotejó con [MHXX skill table](https://www.kuroyonhon.com/mhxx/program/skill.php). El bono Valor se cotejó con [prueba técnica de Valor](https://kuroyonhon.com/mhxx/memo/54.php).
- El [manual oficial de Capcom para MHXX Bow](https://game.capcom.com/manual/MHXX/pre/page/2/3) documenta niveles de carga, tipos de flecha y efecto de coatings, pero no publica todos los multiplicadores numéricos.
- Capacidad inventariable: [Power Coating Lv2, 50](https://mhgu.kiranico.com/item/5bd69), [Element Coating Lv1, 20](https://mhgu.kiranico.com/item/5abdb). Kiranico no valida el consumo real durante Recomp.
- El daño se presenta como proyección: faltan comprobación en runtime Recomp de truncamiento, patrón/carga, cuarto disparo y consumo; también mediciones de cadencia, stamina y trayectoria.
'''

# Fabricability and matched builds.
build_lines=['# Validación de builds v0.3','', '## Criterio y faltantes','', 'La base local contiene 3.523 piezas artillero y 242 joyas; el optimizador filtró armaduras G, neutras de género, no evento/no arena y joyas con receta registrada. Se generaron cinco piezas por build. La base no incluye tabla de talismanes, máximos de talismán ni ranuras de talismán: ningún talismán se inventó. Las recetas presentes verifican que existen registros para forjar, no comprueban materiales del inventario del jugador ni un orden de progreso de fabricación.', '', 'Las builds originales de 80 puntos no eran fabricables: usaban puntos manuales. Las builds nuevas alcanzan como máximo 4/7 objetivos antes de igualar joyas; algunas parejas elementales caen a 2/7–3/7 después del ajuste. Por ello las ranuras de joya gastadas sí son iguales en cada pareja, pero sus efectos activos no son equivalentes. No hay conclusión de “misma inversión total” hasta importar talismanes y acordar una métrica común de habilidades.', '', '## Presupuesto de joyas por pareja', '', md_table(['Patrón','Ranuras por elemento (Fuego, Agua, Hielo, Trueno, Dragón)'],[[shot,', '.join(str(p['sharedJewelSlotBudget']) for p in pairs if p['elemental']['shotType']==shot)] for shot in ('Rapid','Spread','Pierce')]), '', 'Cada pareja usa cinco armaduras de rango G; las joyas listadas más abajo son las del resultado efectivamente simulado, recortadas a un presupuesto común de ranuras. “Activas” son las habilidades reales que recalcula el simulador con esos puntos; no se cuentan puntos como si fueran efectos.', '', '## Inventario exacto de las builds simuladas', '']
for pair in pairs:
    budget=pair['sharedJewelSlotBudget']
    build_lines += [f"### {pair['pair']} ({budget} ranuras de joyas por build)", '', build_text(pair['elemental'],pair['elemental']['jewelPlacementsMatched'],budget),'',build_text(pair['physical'],pair['physical']['jewelPlacementsMatched'],budget),'']
heavy=source_by['Raw/Heavy']
build_lines += ['### Raw/Heavy independiente','',f"**{heavy['bowName']} — {heavy['bowId']}**",'']
for piece in heavy['pieces']:
    build_lines.append(f"- {piece['slot']}: {piece['nameEn']} / {piece['nameEs']} — {piece['slots']} ranuras; receta local: {piece['recipeRows']} filas.")
for j in heavy['jewels']:
    build_lines.append(f"- Joya: {j['name_es']} ({j['size']}) → {j['equipment']}.")
build_lines += [f"- Talismán: ninguno. Habilidades activas: {', '.join(heavy['activeSkills'])}. Joyas: {heavy['usedSlots']}/{heavy['availableSlots']} ranuras.",'', 'La lista estructurada completa, con IDs, nombres, recetas, habilidades por pieza, y posiciones de joyas, está en `audit_v03/equal_slot_builds_verified.json` y `audit_v03/real_builds_verified.json`. El test de build recalcula las habilidades y comprueba cinco piezas, recetas locales y ranuras iguales por pareja.']

# Results.
res_lines=['# Resultados corregidos del balance v0.3','', '## Cómo leer las cifras','', 'Los resultados son daño esperado modelado, no lecturas de MHGU Recomp. Cada test compara la misma misión (×1,0), distancia física ×1,5, estado A y 60 liberaciones individuales; una secuencia consiste en disparo cargado C3 + Power Shot. El coating automático se optimiza dentro del modelo y se consume inicialmente a una unidad por liberación. No es DPS.', '', 'Escenario A apila todos los impactos en la zona de matchup seleccionada y es un techo. B recorre zonas anatómicas configurables de un monstruo, no trayectorias observadas. C promedia cinco matchups fijos (Khezu cabeza, Glavenus cabeza, Rajang cabeza, Seltas cuerpo, Rathian cabeza) y usa la misma zona para Raw y elemental; en cada uno los impactos recorren distintas partes por patrón. Los cinco no representan toda la lista de monstruos y las rutas no son mediciones.', '', '## Resultados por perfil', '', 'En A, el porcentaje es elemental v0.3 frente a Raw v0.3 sobre 60 liberaciones; en B se mantiene el mismo criterio con impactos distribuidos. En C se muestra cuántos de cinco matchups gana el elemental y la media de su diferencia porcentual.', '']
rows=[]
for p in sim['profiles']:
    e=p['scenarioA']['elemental'];r=p['scenarioA']['raw']
    rows.append([p['profile'],f"{e['original']['testDamage']:.0f}→{e['rebalance']['testDamage']:.0f}",f"{r['original']['testDamage']:.0f}→{r['rebalance']['testDamage']:.0f}",pct(p['scenarioA']['v03ElementalVsRaw60Pct']),pct(p['scenarioB']['v03ElementalVsRaw60Pct']),f"{sum(x['v03ElementalVsRaw60Pct']>0 for x in p['scenarioC'])}/5",pct(sum(x['v03ElementalVsRaw60Pct'] for x in p['scenarioC'])/5)])
res_lines += [md_table(['Perfil','Elem. A original→v0.3 (60)','Raw A original→v0.3 (60)','A: Elem/Raw v0.3','B: Elem/Raw v0.3','C gana','C media'],rows),'', '### Porcentaje de victorias por patrón y elemento', '', 'Victoria = el daño v0.3 elemental supera estrictamente al Raw por 60 liberaciones en el mismo matchup. C agrega cinco matchups por perfil.', '']
pattern_rows=[]
for shot in ('Rapid','Spread','Pierce'):
    group=[x for x in sim['profiles'] if x['profile'].startswith(shot+'/')]
    c_wins=sum(sum(y['v03ElementalVsRaw60Pct']>0 for y in x['scenarioC']) for x in group)
    pattern_rows.append([shot,f"{sum(x['scenarioA']['v03ElementalVsRaw60Pct']>0 for x in group)}/5 ({sum(x['scenarioA']['v03ElementalVsRaw60Pct']>0 for x in group)*20}%)",f"{sum(x['scenarioB']['v03ElementalVsRaw60Pct']>0 for x in group)}/5 ({sum(x['scenarioB']['v03ElementalVsRaw60Pct']>0 for x in group)*20}%)",f"{c_wins}/25 ({c_wins*4}%)"])
element_rows=[]
for elem in ('Fuego','Agua','Hielo','Trueno','Dragon'):
    group=[x for x in sim['profiles'] if x['profile'].endswith('/'+elem)]
    c_wins=sum(sum(y['v03ElementalVsRaw60Pct']>0 for y in x['scenarioC']) for x in group)
    element_rows.append([elem,f"{c_wins}/15 ({c_wins/15*100:.1f}%)"])
res_lines += [md_table(['Patrón','A techo','B distribuido','C generalista'],pattern_rows),'',md_table(['Elemento','Victorias en C, 15 matchups'],element_rows),'', '### Separación del daño por secuencia en escenario A v0.3', '', 'Daño por secuencia cargada + Power Shot, con coating seleccionado por el modelo. La pareja usa la zona indicada en `sim_results_verified.json`; Raw comparte esa zona.', '']
rows=[]
for p in sim['profiles']:
    e=p['scenarioA']['elemental']['rebalance'];r=p['scenarioA']['raw']['rebalance']
    rows.append([p['profile'],f"raw {e['comboRaw']:.1f}; elem. {e['comboElement']:.1f}; total {e['comboDamage']:.1f}",f"raw {r['comboRaw']:.1f}; elem. {r['comboElement']:.1f}; total {r['comboDamage']:.1f}",f"raw {e['testRaw']:.0f}; elem. {e['testElement']:.0f}; total {e['testDamage']:.0f}",e['coating'],f"{e['coatingCapacity']} usos"])
res_lines += [md_table(['Perfil','Elem. por secuencia (raw; elem.; total)','Raw por secuencia (raw; elem.; total)','Elem. 60 acciones (raw; elem.; total)','Coating E','Capacidad'],rows),'', '## Coatings: antes y después de agotarse','', 'El detalle por ataque en el JSON conserva daño con coating y sin coating. Escenario A usa el modelo base 1 unidad por liberación (Pow 50, Elem 20). La siguiente tabla compara tres hipótesis con selección de coating reevaluada: una unidad por liberación; una por secuencia de dos releases; y una por flecha/impacto. Esta última es una sensibilidad contable por impacto, no una mecánica confirmada.', '']
rows=[]
for p in sim['profiles']:
    e=p['scenarioA']['elemental']['coatingConsumptionSensitivity']['release']['rebalance']
    seq=p['scenarioA']['elemental']['coatingConsumptionSensitivity']['sequence']['rebalance']
    proj=p['scenarioA']['elemental']['coatingConsumptionSensitivity']['projectile']['rebalance']
    rows.append([p['profile'],f"{e['damage60']:.0f} ({e['actualCoating']})",f"{seq['damage60']:.0f}",f"{proj['damage60']:.0f}"])
res_lines += [md_table(['Perfil elemental','1 por liberación','1 por secuencia','1 por impacto'],rows),'', '## Hallazgos','', '- Con builds fabricables sin talismán e igual gasto de ranuras de joyas por pareja, 9/15 perfiles ganan a Raw en el techo A; en B las rutas configuradas pueden cambiar el resultado. El resultado no coincide con los 11/15 del informe preliminar porque cambiaron armas, fórmulas y build legal.', '- En los cinco matchups generalistas, 0/5 perfiles tienen media positiva; las victorias individuales son escasas. El cálculo evidencia que el perfil elemental puede especializarse en debilidades favorables, pero pierde al enfrentar resistencias elementales o builds Raw con mayor paquete físico activo.', '- Pierce es el bloque más fuerte en el techo A. Spread/Agua y Spread/Trueno también superan Raw allí. Rapid/Fuego, Rapid/Hielo, Rapid/Trueno, Spread/Fuego, Spread/Hielo y Spread/Dragón quedan por debajo en A; Rapid/Dragón está casi empatado (ver tabla, no redondear a un ganador universal).', '- Cambiar C4 puede alterar mucho la forma de la secuencia incluso en arcos Raw; no se atribuye ese cambio a multiplicador elemental. Las cifras por secuencia y 60 liberaciones incluyen el agotamiento de recubrimientos según el supuesto activo.', '- El escenario C es un set pequeño y deliberadamente mezclado: no modela resistencias por quest, status, daño de partes, break, movimiento, distancia variable ni trayectoria. El archivo JSON guarda por monster la comparación Raw/elemental con zona común.', '- No se llama DPS a los acumulados; falta medir cadence/stamina dentro del juego.']
raw_coating_rows=[]
for shot in ('Rapid','Spread','Pierce'):
    p=next(x for x in sim['profiles'] if x['profile'].startswith(shot+'/'))
    c=p['scenarioA']['raw']['coatingConsumptionSensitivity']
    raw_coating_rows.append([f'Raw/{shot}',c['release']['rebalance']['actualCoating'],*[f"{c[k]['rebalance']['damage60']:.0f}" for k in ('release','sequence','projectile')]])
hc=sim['rawHeavy']['scenarioA']['coatingConsumptionSensitivity']
raw_coating_rows.append(['Raw/Heavy',hc['release']['rebalance']['actualCoating'],*[f"{hc[k]['rebalance']['damage60']:.0f}" for k in ('release','sequence','projectile')]])
res_lines += ['', '### Sensibilidad de coating en builds Raw', '', 'Las builds emparejadas solo reciben Power Coating si el arco o las habilidades activas lo habilitan; en los perfiles sin coating el resultado no cambia entre supuestos.', md_table(['Perfil','Coating v0.3','1 por liberación','1 por secuencia','1 por impacto'],raw_coating_rows)]

heavy_sim=sim['rawHeavy']
ha=heavy_sim['scenarioA']; hb=heavy_sim['scenarioB']
es_num=lambda x:f'{x:,.0f}'.replace(',','.')
heavy_lines=['', '## Raw/Heavy independiente','', f"Raw/Heavy no tiene perfil elemental contraparte. En escenario A sus 60 liberaciones pasan de {es_num(ha['original']['testDamage'])} a {es_num(ha['rebalance']['testDamage'])} ({pct(ha['v03Delta60Pct'])}) con la variante v0.3; en escenario B pasan de {es_num(hb['original']['testDamage'])} a {es_num(hb['rebalance']['testDamage'])} ({pct(hb['v03Delta60Pct'])}) por el cambio del patrón C4.",'', 'Matchups C, original→v0.3 en 60 acciones:']
for entry in heavy_sim['scenarioC']:
    v=entry['result']; heavy_lines.append(f"- {entry['monster']}: {es_num(v['original']['testDamage'])}→{es_num(v['rebalance']['testDamage'])} ({pct(v['v03Delta60Pct'])}).")
heavy_lines.append('Se conserva como perfil físico independiente, no como una victoria elemental.')
res_lines += heavy_lines

# Sensitivity proposal.
sens_lines=['# Propuesta de balance v0.4 — sensibilidad, no implementación','', '## Decisión actual','', '**No recomiendo fijar todavía nuevos multiplicadores para v0.4.** La simulación v0.3 falla como verificación final por tres causas visibles: no hay talismanes en la DB local, las builds no activan las siete habilidades requeridas y no existe medición de los cambios de daño/consumo en MHGU Recomp. Este documento sí deja una prueba de sensibilidad reproducible para decidir qué variables medir primero; no cambia constantes definitivas ni datos de armas.', '', '## Diseño del barrido','', 'Se probó una variable a la vez contra los 15 perfiles y los mismos cinco matchups distribuidos de C (75 parejas). El resto de la parametría se conserva. Valores de raw: 0,65 / 0,70 / 0,75. Bandas elementales: calendario v0.3 y cada banda ±0,10. PowerShot elemental: ×1,00 / ×1,10. Shot Up elemental: ×1,00 / ×1,05. Regla C4: sin re-tipar / re-tipar a C3 conservando nivel. Es una prueba de sensibilidad, no una estimación de parámetros óptimos.', '', '## Resultado agregado de sensibilidad','']
rows=[]
for x in sens['results']:
    c=x['config'];rows.append([c.get('name',''),f"{c['rawFactor']:.2f}",f"{c['elementOffset']:+.2f}",f"{c['powerShotElement']:.2f}",f"{c['shotUpElement']:.2f}",'sí' if c['retypeC4'] else 'no',pct(x['meanAcross75MatchupsPct']),f"{x['profilesPositiveMean']}/15"])
sens_lines += [md_table(['Barrido','Raw esp.','Bandas elem. Δ','PS elem.','Shot Up elem.','Retipar C4','Media Elem/Raw (75)','Perfiles con media +'],rows),'', '## Interpretación y recomendación de pruebas','', 'En esta configuración de builds, la mayor mejora agregada de las variables unitarias fue Raw elemental ×0,75 (media −25,04% frente a −28,30% base); las bandas +0,10 dan −26,82%, y conservar C4 re-tipado mejora frente a dejarlo original. Ninguna variante eleva a más de 1/15 la cantidad de perfiles con media positiva. El paquete de siete habilidades aún no está representado, así que estos cambios no se deben convertir en números de parche.', '', '### Propuesta de trabajo v0.4', '', '1. Mantener los valores de v0.3 intactos en la implementación y tratar `Raw ×0,75` solo como candidato experimental de mayor prioridad; no generalizarlo como decisión final porque mejora también los perfiles fuertes y no resuelve resistencias elementales.', '2. Probar por separado la regla C4 (tipo de C3, nivel C4) en juego. Esta regla eleva el potencial de algunos arcos al producir un patrón más útil, incluso Raw; no requiere alterar valores de elemento.', '3. Medir físicamente las dos bonificaciones nuevas (Power Shot elemento ×1,10 y Shot Up elemento ×1,05). Si Recomp no las implementa como propuesta, retirarlas del escenario balanceado; las habilidades originales son físicas.', '4. Antes de una v0.4 numérica, importar la tabla de talismanes verificable, construir pares con efectos activos comparables y medir los 5 matchups de C en Recomp.', '', '## Riesgos / progreso LR-HR-G','', 'Las pruebas usan armas finales G y armaduras G; no informan progreso LR/HR. El rebalanceo de ramas enteras desde el valor elemental final puede cambiar niveles de progreso y umbrales: las bandas aplican a toda la rama, no solo al arco final. Hace falta repetir el barrido con arcos LR/HR y armaduras accesibles por rango. Los perfiles con debilidad elemental 0 o baja son una razón de diseño para que Raw siga existiendo; no se recomienda forzar 15/15 victorias elementales.', '', '## Pendientes de verificación','', '- Talismán: puntos, ranuras, rareza y legalidad real de combinación; hoy no hay tabla local.', '- Consumo de coating por lanzamiento, PowerShot y flecha; el sensitivity registra tres hipótesis y no las confunde con dato medido.', '- Recomp: lectura de raw/elemento final, MV y C4, redondeos, Critical Element, TrueShot Up, coating, daño por parte y multiplicador por quest.', '- Capturar cadencia/stamina si luego se desea comparar daño por tiempo. Hasta entonces el output es daño por secuencia y 60 liberaciones, jamás DPS.', '- Validar trayectorias de Spread/Pierce/Rapid con grabación o datos medidos; Escenario B/C son rutas configurables, no simulación geométrica.', '', '## Reproducción','', 'Desde la carpeta del simulador:', '', '```powershell', 'python scripts/reproduce_v03_pre_audit.py', 'python scripts/solve_real_builds.py', 'python scripts/match_build_slot_budgets.py', 'python scripts/generate_v03_audit_results.py', 'python scripts/sensitivity_v04.py', 'python -m unittest discover -s tests -v', '```', '', 'Los scripts de generación no sobrescriben artefactos. Se debe mover la salida anterior antes de volver a ejecutar un generador con guardia de escritura.']

for path,content in zip(OUTS,[audit,'\n'.join(build_lines)+'\n','\n'.join(res_lines)+'\n','\n'.join(sens_lines)+'\n']):path.write_text(content,encoding='utf-8')
print('Generated four new audit documents:')
for p in OUTS:print(p)
