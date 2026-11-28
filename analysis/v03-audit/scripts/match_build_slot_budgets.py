from __future__ import annotations
import itertools, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import damage_model as dm
SRC=ROOT/'audit_v03'/'real_builds_verified.json'
OUT=ROOT/'audit_v03'/'equal_slot_builds_verified.json'
if OUT.exists(): raise FileExistsError(f'Refusing to overwrite {OUT}')
CAT=dm.load_catalogs()
profiles=json.loads(SRC.read_text(encoding='utf-8'))['profiles']
elementals={(p['shotType'],p['element']):p for p in profiles if p['kind']=='elemental'}
raw={p['shotType']:p for p in profiles if p['kind']=='physical'}
jewel_by={int(x['id_joya']):x for x in CAT['jewels']}
PARTS={'Head':'helmet','Body':'chest','Arms':'arms','Waist':'waist','Legs':'legs'}

def request(p, placements):
    return {'bowLevelId':p['bowId'],'armorIds':{PARTS[x['slot']]:x['id'] for x in p['pieces']},'jewels':placements}

def evaluate(p, placements):
    state=dm._build_state(request(p,placements),CAT)
    targets={int(k):int(v) for k,v in p['targets'].items()}
    active={int(x['treeId']) for x in state['activeSkills']}
    fulfilled=sum(t in active for t in targets)
    coverage=sum(min(max(0,state['skillPoints'].get(t,0)),v)/v for t,v in targets.items())
    return state,(fulfilled,coverage)

def matched(p,budget):
    placements=p['jewelPlacements']
    best=None
    for n in range(len(placements)+1):
        for ix in itertools.combinations(range(len(placements)),n):
            chosen=[placements[i] for i in ix]
            cost=sum(int(jewel_by[int(x['jewelId'])]['ranuras_requeridas'] or 0) for x in chosen)
            if cost>budget: continue
            state,skill_score=evaluate(p,chosen)
            score=(cost==budget,*skill_score,cost)
            if best is None or score>best[0]: best=(score,chosen,cost,state)
    if best is None: raise RuntimeError(f'No legal subset for {p["label"]} with budget {budget}')
    _,chosen,cost,state=best
    out={k:v for k,v in p.items() if k!='_equalized'}
    out.update({'pairBudget':budget,'usedSlotsMatched':cost,'unusedBudget':budget-cost,'jewelPlacementsMatched':chosen,'skillPointsMatched':state['skillPoints'],'activeSkillsMatched':[x['name'] for x in state['activeSkills']],'targetSkillsActiveMatched':{str(t):t in {int(s['treeId']) for s in state['activeSkills']} for t in map(int,p['targets'])}})
    return out

pairs=[]
for e in elementals.values():
    r=raw[e['shotType']]
    budget=min(int(e['usedSlots']),int(r['usedSlots']))
    pairs.append({'pair':f'{e["shotType"]}/{e["element"]} vs Raw/{e["shotType"]}','sharedJewelSlotBudget':budget,'elemental':matched(e,budget),'physical':matched(r,budget)})
OUT.write_text(json.dumps({'status':'matched_no_charm_decoration_slot_budget','method':'subsets of each legal no-charm armor+jewel solution; same five armor pieces; exact common jewel-slot spend when a subset fits; no talismans because the local DB has no talisman table','pairs':pairs},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}; {len(pairs)} pair-specific comparisons.')
for pair in pairs:
    for key in ('elemental','physical'):
        p=pair[key]
        print(pair['pair'],p['label'],p['usedSlotsMatched'],'/',pair['sharedJewelSlotBudget'],'active',sum(p['targetSkillsActiveMatched'].values()),'/',len(p['targets']))
