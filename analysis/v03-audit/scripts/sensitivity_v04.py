from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import damage_model as dm
OUT=ROOT/'audit_v03'/'sensitivity_v04.json'
if OUT.exists(): raise FileExistsError(f'Refusing to overwrite {OUT}')
CAT=dm.load_catalogs()
PAIRS=json.loads((ROOT/'audit_v03'/'equal_slot_builds_verified.json').read_text(encoding='utf-8'))['pairs']
BASE_RESULTS=json.loads((ROOT/'audit_v03'/'sim_results_verified.json').read_text(encoding='utf-8'))['profiles']
BASE_BY={x['profile']:x for x in BASE_RESULTS}
ZONES={z['id_hitzona']:z for z in CAT['hitzones']}
PARTS={'Head':'helmet','Body':'chest','Arms':'arms','Waist':'waist','Legs':'legs'}
ORIGINAL_VARIANT=dm._variant_weapon
ORIGINAL_SHOT_RECORD=dm._shot_record

CONFIGS=[
 {'name':'base_v03','rawFactor':0.70,'elementOffset':0.0,'powerShotElement':1.10,'shotUpElement':1.05,'retypeC4':True},
 {'name':'raw_factor_065','rawFactor':0.65}, {'name':'raw_factor_075','rawFactor':0.75},
 {'name':'element_bands_minus_010','elementOffset':-0.10}, {'name':'element_bands_plus_010','elementOffset':0.10},
 {'name':'power_shot_element_off','powerShotElement':1.0},
 {'name':'power_shot_element_110','powerShotElement':1.10},
 {'name':'shot_up_element_off','shotUpElement':1.0},
 {'name':'shot_up_element_105','shotUpElement':1.05},
 {'name':'fourth_charge_retype_off','retypeC4':False},
 {'name':'fourth_charge_retype_on','retypeC4':True},
]
BASE={'rawFactor':0.70,'elementOffset':0.0,'powerShotElement':1.10,'shotUpElement':1.05,'retypeC4':True}

def set_config(cfg):
    p={**BASE,**cfg}
    def variant_weapon(bow,variant):
        result=ORIGINAL_VARIANT(bow,variant)
        if variant=='rebalance' and result.get('rebalanceClass')=='elemental':
            end=int(bow.get('elemento_valor_final') or 0)
            factor=2.0 if end<=20 else 1.75 if end<=30 else 1.50 if end<=40 else 1.30
            result['raw']=dm._round_half_up(int(bow['raw'] or 0)*p['rawFactor'])
            result['elemento_valor']=dm._round_half_up(int(bow['elemento_valor'] or 0)*max(0.0,factor+p['elementOffset']))
            result['powerShotElementMultiplier']=p['powerShotElement']
            result['shotUpElementMultiplier']=p['shotUpElement']
        return result
    def shot_record(bow,charge,variant):
        if variant=='rebalance' and charge==4 and not p['retypeC4']:
            return ORIGINAL_SHOT_RECORD(bow,charge,'original')
        return ORIGINAL_SHOT_RECORD(bow,charge,variant)
    dm._variant_weapon=variant_weapon
    dm._shot_record=shot_record

def route_for(monster,shot,default):
    available=[z for z in CAT['hitzones'] if z['id_monstruo']==monster and z['estado_tabla']=='A']
    plans={'Rapid':['cabeza','cuello','cabeza','cuello','cabeza'],'Spread':['cabeza','cuello','cabeza','cuello','cabeza'],'Pierce':['cabeza','cuello','cuerpo','cola','cuerpo'],'Heavy':['cabeza']}
    ids=[]
    for term in plans[shot]:
        found=next((z['id_hitzona'] for z in available if term in z['nombre_parte_es'].lower()),default)
        ids.append(found)
    return ids

def request_for(p,monster,zone):
    r={'bowLevelId':p['bowId'],'armorIds':{PARTS[x['slot']]:x['id'] for x in p['pieces']},'jewels':p['jewelPlacementsMatched'],'monsterId':monster,'defaultHitzoneId':zone,'state':'A','charge':3,'combo':'power','coating':'auto','distanceMultiplier':1.5,'questMultiplier':1.0,'shotsPerTest':60}
    state=dm._build_state(r,CAT)
    maxcharge=min(4,state['maxNaturalCharge']+(1 if state['effects']['loadUp'] else 0))
    plan={}
    for variant in ('original','rebalance'):
        weapon=dm._variant_weapon(state['bow'],variant)
        seq=dm._sequence(weapon,3,maxcharge,'power',variant)
        for i,attack in enumerate(seq):
            route=route_for(monster,attack['shotType'],zone)
            plan[f'{variant}:{i}']=[route[k%len(route)] for k in range(len(attack['mvs']))]
    r['zoneOverrides']=plan
    return r

raw_ref={p['profile']:[x for x in p['scenarioC']] for p in BASE_RESULTS}
result=[]
for cfg in CONFIGS:
    set_config(cfg)
    sums={}; wins={}; matchup_rows=[]
    for pair in PAIRS:
        e=pair['elemental']; label=e['label']; pcts=[]; win=0
        baseline=BASE_BY[label]
        for base_match in baseline['scenarioC']:
            monster=base_match['elemental']['monsterId']; zone=base_match['elemental']['zoneId']
            req=request_for(e,monster,zone)
            sim=dm.simulate(req,CAT)
            raw60=base_match['raw']['rebalance']['testDamage']
            elem60=sim['rebalance']['testDamage']
            pct=round((elem60/raw60-1)*100,2) if raw60 else 0.0
            pcts.append(pct); win+=pct>0
            matchup_rows.append({'profile':label,'monsterId':monster,'elementalVsRaw60Pct':pct})
        sums[label]=round(sum(pcts)/len(pcts),2);wins[label]=int(win)
    result.append({'config':{**BASE,**cfg},'profileMeanGeneralistDeltaPct':sums,'winsOutOf5':wins,'meanAcross75MatchupsPct':round(sum(x['elementalVsRaw60Pct'] for x in matchup_rows)/len(matchup_rows),2),'profilesPositiveMean':sum(x>0 for x in sums.values()),'matchupCount':len(matchup_rows)})

dm._variant_weapon=ORIGINAL_VARIANT
dm._shot_record=ORIGINAL_SHOT_RECORD
OUT.write_text(json.dumps({'status':'one_factor_sensitivity_sweep_not_balance_recommendation','method':'One factor at a time against the same 15 locally matched build pairs and five fixed distributed monster-zone matchups; other v0.3 settings unchanged; coating capacity counted per release; no talismans','testedFactors':{'rawFactor':'0.65, 0.70, 0.75','elementBands':'each current band plus/minus 0.10','powerShotElement':'1.00 vs 1.10','shotUpElement':'1.00 vs 1.05','fourthCharge':'inherit C3 type vs original C4 pattern'},'results':result},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}; {len(result)} sensitivity configurations × 75 matchups.')
for row in result:print(row['config']['name'] if 'name' in row['config'] else 'configuration',row['meanAcross75MatchupsPct'],row['profilesPositiveMean'],'/15 positive means')
