from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import damage_model as dm
OUT=ROOT/'audit_v03'/'sim_results_verified.json'
if OUT.exists(): raise FileExistsError(f'Refusing to overwrite {OUT}')
CAT=dm.load_catalogs()
PAIRS=json.loads((ROOT/'audit_v03'/'equal_slot_builds_verified.json').read_text(encoding='utf-8'))['pairs']
RAW_BUILDS={p['label']:p for p in json.loads((ROOT/'audit_v03'/'real_builds_verified.json').read_text(encoding='utf-8'))['profiles'] if p['kind']=='physical'}
ZONE={z['id_hitzona']:z for z in CAT['hitzones']}
BOW={w['id_nivel']:w for w in CAT['bows']}
PARTS={'Head':'helmet','Body':'chest','Arms':'arms','Waist':'waist','Legs':'legs'}
ELEMENTALS=[('Rapid','Fuego',314,65,240,48),('Rapid','Agua',307,96,644,48),('Rapid','Hielo',239,113,877,48),('Rapid','Trueno',49,40,12,48),('Rapid','Dragon',674,67,266,48),('Spread','Fuego',368,65,240,50),('Spread','Agua',724,96,644,50),('Spread','Hielo',696,113,877,50),('Spread','Trueno',197,40,12,50),('Spread','Dragon',665,67,266,50),('Pierce','Fuego',578,65,240,49),('Pierce','Agua',254,96,644,49),('Pierce','Hielo',279,113,877,49),('Pierce','Trueno',33,40,12,49),('Pierce','Dragon',383,67,266,49)]
ELEMENT_TREE={'Fuego':27,'Agua':28,'Trueno':29,'Hielo':30,'Dragon':31}
GEN_MONSTERS=[('Khezu',65,240),('Glavenus',96,635),('Rajang',113,877),('Seltas',40,12),('Rathian',67,266)]

def base_request(p,bow_id,monster,zone,placements):
    armor={PARTS[x['slot']]:x['id'] for x in p['pieces']}
    return {'bowLevelId':bow_id,'armorIds':armor,'jewels':placements,'monsterId':monster,'defaultHitzoneId':zone,'state':'A','charge':3,'combo':'power','coating':'auto','distanceMultiplier':1.5,'questMultiplier':1.0,'shotsPerTest':60}

def preferred_zone(ids,labels,default):
    rows=[ZONE[i] for i in ids if i in ZONE]
    for label in labels:
        matches=[r for r in rows if label in r['nombre_parte_es'].lower()]
        if matches:return int(matches[0]['id_hitzona'])
    return default

def route_ids(monster,shot,default):
    ids=[z['id_hitzona'] for z in CAT['hitzones'] if z['id_monstruo']==monster and z['estado_tabla']=='A']
    routes={'Rapid':['cabeza','cuello','cabeza','cuello','cabeza'],'Spread':['cabeza','cuello','cabeza','cuello','cabeza'],'Pierce':['cabeza','cuello','cuerpo','cola','cuerpo'],'Heavy':['cabeza']}
    chosen=[]
    for label in routes[shot]: chosen.append(preferred_zone(ids,[label],default))
    return chosen

def make_overrides(request,bow_id,monster,default,build):
    state=dm._build_state(request,CAT)
    max_charge=min(4,state['maxNaturalCharge']+(1 if state['effects']['loadUp'] else 0))
    out={}
    for variant in ('original','rebalance'):
        w=dm._variant_weapon(state['bow'],variant)
        seq=dm._sequence(w,3,max_charge,'power',variant)
        for i,a in enumerate(seq):
            # Repeat a plausible path through anatomy; this is a configurable exposure scenario, not an observed trajectory.
            route=route_ids(monster,a['shotType'],default)
            out[f'{variant}:{i}']=[route[j%len(route)] for j in range(len(a['mvs']))]
    return out

def detailed_variant(v):
    attacks=[]
    for a in v['attacks']:
        attacks.append({'label':a['label'],'shotType':a['shotType'],'shotLevel':a['shotLevel'],'charge':a['charge'],'mvs':a['mvs'],'raw':a['raw'],'element':a['element'],'total':a['total'],'uncoatedRaw':a['uncoatedRaw'],'uncoatedElement':a['uncoatedElement'],'uncoatedTotal':a['uncoatedTotal'],'hitzones':[x['hitzoneId'] for x in a['hits']]})
    return {'weapon':v['weapon'],'comboRaw':v['comboRaw'],'comboElement':v['comboElement'],'comboDamage':v['comboDamage'],'coating':v['coating'],'coatingCapacity':v['coatingCapacity'],'testRaw':v['testRaw'],'testElement':v['testElement'],'testDamage':v['testDamage'],'attacks':attacks}

def build_mode_damage(v,mode,uses=60):
    attacks=v['attacks']; n=len(attacks); capacity=int(v['coatingCapacity']) if v['coating']!='none' else 0
    total=0.0;units=capacity
    if mode=='release':
        for i in range(uses):
            a=attacks[i%n];total += a['total'] if v['coating']!='none' and i<capacity else a['uncoatedTotal']
    elif mode=='sequence':
        for i in range(uses):
            a=attacks[i%n];total += a['total'] if v['coating']!='none' and (i//n)<capacity else a['uncoatedTotal']
    elif mode=='projectile':
        for i in range(uses):
            a=attacks[i%n]
            coated=a['hits'];bare=a['uncoatedHits']
            for j in range(len(bare)):
                if v['coating']!='none' and units>0: total+=coated[j]['totalExpected'];units-=1
                else: total+=bare[j]['totalExpected']
    return round(total,3)

def best_alt_coating(request,variant,mode):
    candidates=[]
    for coating in ('none','power1','power2','element1','element2'):
        rr=dm.simulate({**request,'coating':coating},CAT)[variant]
        dmg=build_mode_damage(rr,mode)
        candidates.append((dmg,rr['coating']=='none',coating,rr))
    dmg,_,requested,rr=max(candidates,key=lambda x:(x[0],x[1]))
    return {'damage60':dmg,'requestedMode':requested,'actualCoating':rr['coating'],'capacityUnits':rr['coatingCapacity'] if rr['coating']!='none' else 0}

def simulate_profile(p,bow_id,monster,zone,placements,distributed=False):
    req=base_request(p,bow_id,monster,zone,placements)
    if distributed:req['zoneOverrides']=make_overrides(req,bow_id,monster,zone,p)
    result=dm.simulate(req,CAT)
    out={'monsterId':monster,'zoneId':zone,'scenario':'distributed' if distributed else 'all_impacts_same_zone','original':detailed_variant(result['original']),'rebalance':detailed_variant(result['rebalance']),'v03DeltaSequencePct':result['delta']['percent'],'v03Delta60Pct':result['delta']['testPercent']}
    if not distributed:
        out['coatingConsumptionSensitivity']={mode:{variant:best_alt_coating(req,variant,mode) for variant in ('original','rebalance')} for mode in ('release','sequence','projectile')}
    return out

all_results=[]
for pair in PAIRS:
    e,r=pair['elemental'],pair['physical']
    shot,element=e['shotType'],e['element']
    target=next(row for row in ELEMENTALS if row[0]==shot and row[1]==element)
    _,_,bid,monster,zone,tree=target
    eplace=e['jewelPlacementsMatched'];rplace=r['jewelPlacementsMatched']
    optimal_e=simulate_profile(e,bid,monster,zone,eplace)
    optimal_r=simulate_profile(r,r['bowId'],monster,zone,rplace)
    distributed_e=simulate_profile(e,bid,monster,zone,eplace,True)
    distributed_r=simulate_profile(r,r['bowId'],monster,zone,rplace,True)
    general=[]
    for name,mid,zid in GEN_MONSTERS:
        ee=simulate_profile(e,bid,mid,zid,eplace,True)
        rr=simulate_profile(r,r['bowId'],mid,zid,rplace,True)
        general.append({'monster':name,'elemental':ee,'raw':rr,'v03ElementalVsRawComboPct':round((ee['rebalance']['comboDamage']/rr['rebalance']['comboDamage']-1)*100,2) if rr['rebalance']['comboDamage'] else None,'v03ElementalVsRaw60Pct':round((ee['rebalance']['testDamage']/rr['rebalance']['testDamage']-1)*100,2) if rr['rebalance']['testDamage'] else None})
    all_results.append({'profile':e['label'],'bowId':bid,'bowName':BOW[bid]['nombre_en'],'pairBudgetSlots':pair['sharedJewelSlotBudget'],'elementalActiveSkills':e['activeSkillsMatched'],'rawActiveSkills':r['activeSkillsMatched'],'matchedJewelsElemental':eplace,'matchedJewelsRaw':rplace,'scenarioA':{'elemental':optimal_e,'raw':optimal_r,'v03ElementalVsRawComboPct':round((optimal_e['rebalance']['comboDamage']/optimal_r['rebalance']['comboDamage']-1)*100,2) if optimal_r['rebalance']['comboDamage'] else None,'v03ElementalVsRaw60Pct':round((optimal_e['rebalance']['testDamage']/optimal_r['rebalance']['testDamage']-1)*100,2) if optimal_r['rebalance']['testDamage'] else None},'scenarioB':{'elemental':distributed_e,'raw':distributed_r,'v03ElementalVsRawComboPct':round((distributed_e['rebalance']['comboDamage']/distributed_r['rebalance']['comboDamage']-1)*100,2) if distributed_r['rebalance']['comboDamage'] else None,'v03ElementalVsRaw60Pct':round((distributed_e['rebalance']['testDamage']/distributed_r['rebalance']['testDamage']-1)*100,2) if distributed_r['rebalance']['testDamage'] else None},'scenarioC':general})

# Raw/Heavy has no elemental counterpart; retain it as an independent original-v0.3 reference.
heavy=RAW_BUILDS['Raw/Heavy']; hz=1059; mid=128
heavy_result={'profile':'Raw/Heavy','bowId':heavy['bowId'],'bowName':heavy['bowName'],'scenarioA':simulate_profile(heavy,heavy['bowId'],mid,hz,heavy['jewelPlacements']),'scenarioB':simulate_profile(heavy,heavy['bowId'],mid,hz,heavy['jewelPlacements'],True),'scenarioC':[]}
for name,cmid,zid in GEN_MONSTERS:
    heavy_result['scenarioC'].append({'monster':name,'result':simulate_profile(heavy,heavy['bowId'],cmid,zid,heavy['jewelPlacements'],True)})

# Summary values: five same-zone matchups in the generalist scenario for every profile.
summary=[]
for p in all_results:
    wins=sum(1 for x in p['scenarioC'] if x['v03ElementalVsRaw60Pct']>0)
    summary.append({'profile':p['profile'],'scenarioA60Pct':p['scenarioA']['v03ElementalVsRaw60Pct'],'scenarioB60Pct':p['scenarioB']['v03ElementalVsRaw60Pct'],'scenarioC60Wins':wins,'scenarioC60Of5':5,'scenarioCMean60Pct':round(sum(x['v03ElementalVsRaw60Pct'] for x in p['scenarioC'])/5,2)})
OUT.write_text(json.dumps({'status':'simulated_projections_not_recomp_measurements','formulaVersion':'MHGU bow component model 0.2 audit','buildCondition':'five locally catalogued G-rank armor pieces, recipe-backed jewels, no charms; Raw/element pairs spend the same jewelry slot count by pair; target skill activation remains unequal and incomplete','conditions':{'charge':3,'combo':'one charged release + Power Shot release','missionMultiplier':1.0,'distanceMultiplier':1.5,'testActions':60,'actionDefinition':'individual bow releases; Power Shot is one release/action','state':'A','coatingMode':'auto under one-use-per-release baseline'},'scenarios':{'A':'all impacts on same selected matchup zone (upper bound; Raw uses the same zone)','B':'configurable anatomical route over different zones on the same monster; route is not measured trajectory','C':'five fixed monster-zone matchups, same physical zone for Raw and elemental; pattern route distributed'},'profiles':all_results,'rawHeavy':heavy_result,'summary':summary},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}; 15 paired profiles × A/B + five generalist matchups, and Raw/Heavy.')
for s in summary: print(s['profile'], 'A',s['scenarioA60Pct'],'B',s['scenarioB60Pct'],'C',s['scenarioC60Wins'],'/5 mean',s['scenarioCMean60Pct'])
