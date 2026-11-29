from __future__ import annotations
import hashlib, json, platform, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import damage_model_pre_audit_snapshot as dm
OUT = ROOT / 'audit_v03' / 'pre_audit_reproduction.json'
if OUT.exists():
    raise FileExistsError(f'Refusing to overwrite {OUT}')
CAT = dm.load_catalogs()
ELEMENTALS = [
 ('Rapid','Fuego',314,65,240,48),('Rapid','Agua',307,96,644,48),('Rapid','Hielo',239,113,877,48),('Rapid','Trueno',49,40,12,48),('Rapid','Dragon',343,67,266,48),
 ('Spread','Fuego',222,65,240,50),('Spread','Agua',85,96,644,50),('Spread','Hielo',696,113,877,50),('Spread','Trueno',197,40,12,50),('Spread','Dragon',665,67,266,50),
 ('Pierce','Fuego',121,65,240,49),('Pierce','Agua',254,96,644,49),('Pierce','Hielo',279,113,877,49),('Pierce','Trueno',33,40,12,49),('Pierce','Dragon',383,67,266,49),
]
RAW = [('Rapid',705,48),('Spread',691,50),('Pierce',657,49),('Heavy',108,51)]
ZONE_BY_ID = {z['id_hitzona']: z for z in CAT['hitzones']}
EXPECTED = [
 (443.5,501.5,12667.5,14525.0),(412,491,11930,14110),(421,442,12167.5,12730),(518.5,557,15105,16060),(412.5,520.25,11786.25,15037.5),
 (522,598,15007.5,17327.5),(458,603,13352.5,17315),(428.8,544.6,12342,15718),(535,675,15395,19475),(464.5,639.5,13535,18410),
 (512.5,512.5,14700,14787.5),(390,532.5,11400,15287.5),(394.4,514.5,11368.5,14787.5),(547,671,14290,19255),(420.5,600,12117.5,17225),
]
EXPECTED_RAW = [(448.75,425.75,12718,12062),(466,588.5,13200,16665),(441.25,441.25,12493.75,12493.75),(395,406.5,11190,11515)]

def skill_points(rows):
    return [{'treeId': t, 'points': p} for t,p in rows]
def request(bow, monster, zone, tree, build):
    common=[(tree,10),(67,10),(68,10),(71,10)]
    if build=='elemental':
        spec={'Fuego':27,'Agua':28,'Trueno':29,'Hielo':30,'Dragon':31}[bow['elemento']]
        points=common+[(spec,15),(74,10),(61,15)]
    else:
        points=common+[(18,15),(75,10),(60,15)]
    return {'bowLevelId':bow['id_nivel'],'monsterId':monster,'defaultHitzoneId':zone,'state':'A','charge':3,'combo':'power','coating':'auto','distanceMultiplier':1.5,'questMultiplier':1.0,'shotsPerTest':60,'charmPoints':skill_points(points)}

def sha(path):
    h=hashlib.sha256();
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

bow_by_id={x['id_nivel']:x for x in CAT['bows']}
rows=[]
for idx,(shot,elem,bid,monster,zone,tree) in enumerate(ELEMENTALS):
    bow=bow_by_id[bid]
    r=dm.simulate(request(bow,monster,zone,tree,'elemental'),CAT)
    values=(r['original']['comboDamage'],r['rebalance']['comboDamage'],r['original']['testDamage'],r['rebalance']['testDamage'])
    expected=EXPECTED[idx]
    if tuple(round(v,1) for v in values)!=tuple(round(v,1) for v in expected):
        raise AssertionError(f'{shot}/{elem}: got {values}, expected {expected}')
    rows.append({'category':'elemental','shot':shot,'element':elem,'bowId':bid,'bow':bow['nombre_en'],'monsterId':monster,'hitzoneId':zone,'originalSequence':values[0],'v03Sequence':values[1],'original60Shots':values[2],'v0360Shots':values[3],'reportedRoundedMatch':True})
for idx,(shot,bid,tree) in enumerate(RAW):
    bow=bow_by_id[bid]
    r=dm.simulate(request(bow,128,1059,tree,'physical'),CAT)
    values=(r['original']['comboDamage'],r['rebalance']['comboDamage'],r['original']['testDamage'],r['rebalance']['testDamage'])
    expected=EXPECTED_RAW[idx]
    if tuple(round(v,1) for v in values)!=tuple(round(v,1) for v in expected):
        raise AssertionError(f'Raw {shot}: got {values}, expected {expected}')
    rows.append({'category':'physical','shot':shot,'element':'none','bowId':bid,'bow':bow['nombre_en'],'monsterId':128,'hitzoneId':1059,'originalSequence':values[0],'v03Sequence':values[1],'original60Shots':values[2],'v0360Shots':values[3],'reportedRoundedMatch':True})
inputs=[ROOT/'damage_model_pre_audit_snapshot.py',ROOT/'DB'/'mhgu_elemental_bow.sqlite',ROOT/'DB'/'mhgu_armaduras_joyas.sqlite',ROOT/'simulacion_v03_builds_equivalentes.md']
result={'status':'reproduced_numeric_values_from_report','scriptVersion':'reconstructed-v03-repro-1','reproductionNote':'The prior one-off run script was absent. This script reconstructs its settings; all 19 displayed sequence and 60-shot values match the prior report to its displayed 0.1 precision. This is not evidence that its mechanics/build are correct.','buildInputNote':'The report used 80 manually supplied skill points, not a legal equipment loadout.','runUtc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'files':{str(p.relative_to(ROOT)):sha(p) for p in inputs},'profiles':rows}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}; {len(rows)} profiles reproduced.')
