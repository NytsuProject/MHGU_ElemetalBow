from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import damage_model as dm
DOC=ROOT/'docs'/'VALIDACION_BUILDS_V03.md'
MARK='## Apéndice: datos de arma y distribución de ranuras'
text=DOC.read_text(encoding='utf-8')
if MARK in text: raise FileExistsError('Appendix already exists; refusing to duplicate it.')
CAT=dm.load_catalogs(); bows={int(x['id_nivel']):x for x in CAT['bows']}
pairs=json.loads((ROOT/'audit_v03'/'equal_slot_builds_verified.json').read_text(encoding='utf-8'))['pairs']
profiles=json.loads((ROOT/'audit_v03'/'real_builds_verified.json').read_text(encoding='utf-8'))['profiles']
raw_by={x['label']:x for x in profiles if x['kind']=='physical'}
ids={x['elemental']['bowId'] for x in pairs}|{x['physical']['bowId'] for x in pairs}|{raw_by['Raw/Heavy']['bowId']}

def coats(b):return ', '.join(n for k,n in [('power_1','Power 1'),('power_2','Power 2'),('elemento_1','Elemental 1'),('elemento_2','Elemental 2')] if b[k]) or 'ninguno'
def shots(b):return ', '.join(f"C{i} {b[f'carga{i}_tipo']} {b[f'carga{i}_nivel']}" for i in range(1,5) if b.get(f'carga{i}_tipo'))
lines=['',MARK,'','Las secciones anteriores dan las cinco piezas y las joyas forjables. Esta tabla añade ficha del arco; la siguiente tabla muestra el uso/disponibilidad por equipo para cada loadout exacto que entró a la simulación.','', '| Perfil | Arco / rama / nivel | Raw | Elemento | Afinidad | Cargas | Naturales / requiere Carga+ | Ranuras | Coatings originales |','|---|---|---:|---|---:|---|---|---:|---|']
seen=set()
for pair in pairs:
 for kind,p in [('Elem',pair['elemental']),('Raw',pair['physical'])]:
  label=p['label']
  if label in seen:continue
  seen.add(label);b=bows[int(p['bowId'])]
  lines.append(f"| {label} | {b['nombre_en']} / {b['nombre_final_en']} / {b['nivel']} | {b['raw']} | {b['elemento']} {b['elemento_valor']} | {b['afinidad']}% | {shots(b)} | {b['num_cargas_naturales']} / {'sí' if b['requiere_load_up'] else 'no'} | {b['slots']} | {coats(b)} |")
b= bows[int(raw_by['Raw/Heavy']['bowId'])]
lines.append(f"| Raw/Heavy | {b['nombre_en']} / {b['nombre_final_en']} / {b['nivel']} | {b['raw']} | {b['elemento']} {b['elemento_valor']} | {b['afinidad']}% | {shots(b)} | {b['num_cargas_naturales']} / {'sí' if b['requiere_load_up'] else 'no'} | {b['slots']} | {coats(b)} |")
lines += ['', '### Ranuras disponibles/usadas en cada pareja','', '| Pareja | Loadout | Casco | Pecho | Brazos | Cintura | Piernas | Arma | Total disponible/usado |','|---|---|---|---|---|---|---|---|---|']
part_map={'helmet':'helmet','chest':'chest','arms':'arms','waist':'waist','legs':'legs','weapon':'weapon'}
for pair in pairs:
 for kind,p in [('Elemental',pair['elemental']),('Raw',pair['physical'])]:
  used={k:0 for k in p['slotsByEquipment']}
  for j in p['jewelPlacementsMatched']:used[j['equipment']]=used.get(j['equipment'],0)+int(next(x['ranuras_requeridas'] for x in CAT['jewels'] if int(x['id_joya'])==int(j['jewelId'])))
  cells=[]
  for part in ('helmet','chest','arms','waist','legs','weapon'):
   cap=int(p['slotsByEquipment'].get(part,0)); cells.append(f"{used.get(part,0)}/{cap}")
  total=sum(int(x) for x in p['slotsByEquipment'].values())
  lines.append(f"| {pair['pair']} | {kind} | "+' | '.join(cells)+f" | {total}/{p['usedSlotsMatched']} |")
lines += ['', 'En la columna de equipo, `usadas/disponibles`; talismán aporta 0/0 por ausencia de datos locales. La capacidad común de joyas es menor o igual que las ranuras disponibles y se iguala dentro de cada pareja. La tabla de habilidades activas de cada loadout está en el cuerpo del documento.','']
DOC.write_text(text+'\n'.join(lines),encoding='utf-8')
print(f'Appended weapon and exact slot audit to {DOC}')
