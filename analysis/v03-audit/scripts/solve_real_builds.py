from __future__ import annotations
import json, sqlite3, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import damage_model as dm
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit_v03'/'real_builds_verified.json'
if OUT.exists(): raise FileExistsError(f'Refusing to overwrite {OUT}')
CAT=dm.load_catalogs()
WEAPON_BY_ID={r['id_nivel']:r for r in CAT['bows']}
GEAR=ROOT/'DB'/'mhgu_armaduras_joyas.sqlite'
con=sqlite3.connect(GEAR.resolve().as_uri()+'?mode=ro',uri=True); con.row_factory=sqlite3.Row
parts=['Head','Body','Arms','Waist','Legs']
part_request={'Head':'helmet','Body':'chest','Arms':'arms','Waist':'waist','Legs':'legs'}
armor_rows={int(r['id_armadura']):dict(r) for r in con.execute("select * from armaduras_artillero where equipable_artillero=1 and rango='G' and genero='Ambos' and tipo_cazador in ('Artillero','Ambos','Espadachin_Cabeza_Universal') and es_evento=0 and es_arena=0 and exclusivo_mhxx_jp=0")}
armor_skills={}
for row in con.execute('select id_armadura,id_arbol,puntos from armadura_puntos_habilidad'):
 armor_skills.setdefault(int(row['id_armadura']),{})[int(row['id_arbol'])]=int(row['puntos'])
jewel_rows={int(r['id_joya']):dict(r) for r in con.execute('select * from joyas')}
jewel_skills={}
for row in con.execute('select id_joya,id_arbol,puntos from joya_puntos_habilidad'):
 jewel_skills.setdefault(int(row['id_joya']),{})[int(row['id_arbol'])]=int(row['puntos'])
armor_recipes={int(r['id_armadura']):int(r['n']) for r in con.execute('select id_armadura,count(*) n from armadura_materiales group by id_armadura')}
jewel_recipes={int(r['id_joya']):int(r['n']) for r in con.execute('select id_joya,count(*) n from joya_recetas group by id_joya')}
con.close()
armors_by_part={p:[] for p in parts}
for aid,row in armor_rows.items():
 if row['parte_en'] in armors_by_part:
  armors_by_part[row['parte_en']].append(row)

# Explicit G final weapons and the same representative zones used by the prior report.
ELEMENTALS=[
 ('Rapid','Fuego',314,65,240,48),('Rapid','Agua',307,96,644,48),('Rapid','Hielo',239,113,877,48),('Rapid','Trueno',49,40,12,48),('Rapid','Dragon',674,67,266,48),
 ('Spread','Fuego',368,65,240,50),('Spread','Agua',724,96,644,50),('Spread','Hielo',696,113,877,50),('Spread','Trueno',197,40,12,50),('Spread','Dragon',665,67,266,50),
 ('Pierce','Fuego',578,65,240,49),('Pierce','Agua',254,96,644,49),('Pierce','Hielo',279,113,877,49),('Pierce','Trueno',33,40,12,49),('Pierce','Dragon',383,67,266,49),
]
RAW=[('Rapid',705,48),('Spread',691,50),('Pierce',657,49),('Heavy',108,51)]
TREE_ELEMENT={'Fuego':27,'Agua':28,'Trueno':29,'Hielo':30,'Dragon':31}
REQ_BASE={'Load Up':(67,10),'TrueShot Up':(68,10),'Weakness Exploit':(71,10)}
BEAM=900

def target_profile(kind, shot_tree, element=None):
 targets={shot_tree:10,67:10,68:10,71:10}
 if kind=='physical': targets.update({18:15,75:10,60:15})
 elif kind=='elemental': targets.update({TREE_ELEMENT[element]:15,74:10,61:15})
 return targets

def capped_vec(points,targets):
 return tuple(max(0,min(targets[t],points.get(t,0))) for t in targets)

def armor_set(targets, weapon_slots):
 tkeys=list(targets)
 states=[({},0,0,[])]
 for part in parts:
  next_states={}
  candidates=armors_by_part[part]
  for pts,slots,defense,ids in states:
   for item in candidates:
    p=pts.copy()
    for tree,val in armor_skills.get(int(item['id_armadura']),{}).items(): p[tree]=p.get(tree,0)+val
    s=slots+int(item['ranuras'] or 0)
    key=(capped_vec(p,targets),s)
    cand=(p,s,defense+int(item['defensa_max'] or 0),ids+[int(item['id_armadura'])])
    prev=next_states.get(key)
    # keep best defense on identical capped skill points and slot inventory
    if prev is None or cand[2]>prev[2]: next_states[key]=cand
  ranked=sorted(next_states.values(),key=lambda x:(sum(capped_vec(x[0],targets)),x[1],x[2]),reverse=True)
  states=ranked[:BEAM]
 return states

def add_jewels(armor_points, equipment_capacity, targets):
 points=armor_points.copy(); chosen=[]; capacity=sum(equipment_capacity.values()); remaining=capacity
 jewels=[]
 for jid,row in jewel_rows.items():
  size=int(row['ranuras_requeridas'] or 0)
  if size<=0 or size>max(equipment_capacity.values(),default=0) or not jewel_recipes.get(jid): continue
  skills=jewel_skills.get(jid,{})
  if not skills: continue
  jewels.append((jid,row,size,skills))
 # Always prioritize universal enabling skills first, then specialist damage skills.
 priority=list(targets)
 for tree in priority:
  while points.get(tree,0)<targets[tree]:
   deficit=targets[tree]-points.get(tree,0)
   opts=[]
   for jid,row,size,skills in jewels:
    gain=skills.get(tree,0)
    if gain<=0 or size>remaining: continue
    collateral=sum(min(max(0,targets[t]-points.get(t,0)),max(0,skills.get(t,0))) for t in targets if t!=tree)
    penalty=sum(max(0,-skills.get(t,0)) for t in targets if points.get(t,0)>=targets[t])
    score=(min(gain,deficit)+0.15*collateral-0.35*penalty)/size
    opts.append((score,-size,gain,jid,row,skills))
   if not opts: break
   _,negsize,gain,jid,row,skills=max(opts,key=lambda x:(x[0],x[1],x[2]))
   size=-negsize; remaining-=size; chosen.append({'id_joya':jid,'name_es':row['nombre_es'],'name_en':row['nombre_en'],'size':size})
   for t,v in skills.items(): points[t]=points.get(t,0)+v
 return points,chosen,capacity-remaining

def slot_placements(ids,weapon_slots,jewels):
 equip={'weapon':weapon_slots}
 for aid in ids:
  row=armor_rows[aid];equip[part_request[row['parte_en']]]=int(row['ranuras'] or 0)
 used={k:0 for k in equip}; placements=[]
 ordered=sorted(jewels,key=lambda j:(-j['size'],j['name_en']))
 def place(index):
  if index==len(ordered): return True
  jewel=ordered[index]; size=jewel['size']
  fit=[k for k in equip if equip[k]-used[k]>=size]
  fit.sort(key=lambda k:(equip[k]-used[k],k))
  seen=set()
  for key in fit:
   free=equip[key]-used[key]
   if free in seen: continue
   seen.add(free);used[key]+=size;placements.append({'jewelId':jewel['id_joya'],'equipment':key})
   if place(index+1): return True
   placements.pop();used[key]-=size
  return False
 if not place(0): return None
 return placements, equip, used

def solve(label,kind,shot,element,bow_id,shot_tree):
 targets=target_profile(kind,shot_tree,element)
 bow=WEAPON_BY_ID[bow_id]
 candidates=armor_set(targets,int(bow['slots'] or 0))
 best=None
 for armor_points,armor_slots,defense,ids in candidates:
  equip={'weapon':int(bow['slots'] or 0)}
  for aid in ids:
   row=armor_rows[aid];equip[part_request[row['parte_en']]]=int(row['ranuras'] or 0)
  capacity=armor_slots+int(bow['slots'] or 0)
  points,jewels,used=add_jewels(armor_points,equip,targets)
  placement=slot_placements(ids,int(bow['slots'] or 0),jewels)
  if placement is None: continue
  placements,equip_slots,used_by=placement
  active=dm._activated_skills(points,CAT['activeSkills'])
  active_trees={int(s['treeId']) for s in active}
  fulfilled=sum(1 for tree in targets if tree in active_trees)
  coverage=sum(min(max(0,points.get(t,0)),req)/req for t,req in targets.items())
  score=(fulfilled,coverage,-used,defense)
  if best is None or score>best[0]: best=(score,ids,points,jewels,placements,equip_slots,used_by,active,targets,defense,capacity)
 if best is None: raise RuntimeError(f'No legal gear set placement for {label}')
 _,ids,points,jewels,placements,equip_slots,used_by,active,targets,defense,capacity=best
 pieces=[]
 for aid in ids:
  row=armor_rows[aid]
  pieces.append({'slot':row['parte_en'],'id':aid,'nameEs':row['nombre_es'],'nameEn':row['nombre_en'],'slots':int(row['ranuras'] or 0),'skills':armor_skills.get(aid,{}),'recipeRows':armor_recipes.get(aid,0),'rank':row['rango'],'event':row['es_evento'],'gender':row['genero']})
 jewel_out=[]
 for place in placements:
  jid=int(place['jewelId']); row=jewel_rows[jid]
  jewel_out.append({'id_joya':jid,'name_es':row['nombre_es'],'name_en':row['nombre_en'],
                    'size':int(row['ranuras_requeridas'] or 0),'equipment':place['equipment'],
                    'recipeRows':jewel_recipes.get(jid,0),'skills':jewel_skills.get(jid,{})})
 active_names=[s['name'] for s in active]
 target_active={str(t):t in {int(s['treeId']) for s in active} for t in targets}
 return {'label':label,'kind':kind,'shotType':shot,'element':element,'bowId':bow_id,'bowName':bow['nombre_en'],'weaponSlots':int(bow['slots'] or 0),'pieces':pieces,'jewels':jewel_out,'jewelPlacements':placements,'availableSlots':capacity,'usedSlots':sum(j['size'] for j in jewels),'unusedSlots':capacity-sum(j['size'] for j in jewels),'slotsByEquipment':equip_slots,'usedByEquipment':used_by,'skillPoints':points,'targets':targets,'targetSkillsActive':target_active,'activeSkills':active_names,'defenseMax':defense,'craftData':'5 G-rank, gender-neutral, non-event and non-arena armor pieces; selected jewel recipes present in local DB; talisman intentionally omitted because local DB has no talisman table.'}

results=[]
for shot,element,bid,monster,zone,tree in ELEMENTALS:
 label=f'{shot}/{element}'
 results.append(solve(label,'elemental',shot,element,bid,tree))
for shot,bid,tree in RAW:
 results.append(solve(f'Raw/{shot}','physical',shot,None,bid,tree))
# Pairwise capacity audit: a fair exact budget must not exceed the smaller build's available slots.
bykey={(r['shotType'],r['element']):r for r in results if r['kind']=='elemental'}
rawby={r['shotType']:r for r in results if r['kind']=='physical'}
for r in results:
 if r['kind']=='elemental':
  p=rawby[r['shotType']]
  r['pairedWith']=p['label'];r['pairedSharedSlotCeiling']=min(r['availableSlots'],p['availableSlots']);r['pairSlotDifference']=r['availableSlots']-p['availableSlots']
con.close()
OUT.write_text(json.dumps({'status':'built_from_local_catalog_without_talismans','optimizer':'beam900+greedy_recipes_v1','talismanTablePresent':False,'armorRowsConsidered':sum(map(len,armors_by_part.values())),'eligibleJewelsWithRecipes':sum(1 for jid in jewel_rows if jewel_recipes.get(jid,0)>0),'profiles':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}; generated {len(results)} no-charm builds from local catalog.')
print('Profiles fully activating all 7 target skills:',sum(all(r['targetSkillsActive'].values()) for r in results),'/',len(results))
for r in results:
 print(r['label'],'active',sum(r['targetSkillsActive'].values()),'/7','slots',r['usedSlots'],'/',r['availableSlots'],'pieces',', '.join(p['nameEn'] for p in r['pieces']))
