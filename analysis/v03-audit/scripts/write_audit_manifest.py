from __future__ import annotations
import hashlib, json, platform, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'audit_v03'/'input_manifest_final_v3.json'
if OUT.exists(): raise FileExistsError(f'Refusing to overwrite {OUT}')
files=[
 'damage_model.py','damage_model_pre_audit_snapshot.py','simulacion_v03_builds_equivalentes.md',
 'DB/mhgu_elemental_bow.sqlite','DB/mhgu_armaduras_joyas.sqlite',
 'scripts/reproduce_v03_pre_audit.py','scripts/solve_real_builds.py','scripts/match_build_slot_budgets.py',
 'scripts/generate_v03_audit_results.py','scripts/sensitivity_v04.py','scripts/write_audit_docs.py','scripts/append_build_validation_details.py','tests/test_damage_model_audit.py','audit_v03/test_results.txt',
 'audit_v03/pre_audit_reproduction.json','audit_v03/real_builds_verified.json','audit_v03/equal_slot_builds_verified.json','audit_v03/input_manifest_final_v2.json',
 'audit_v03/sim_results_verified.json','audit_v03/sensitivity_v04.json',
 'docs/AUDITORIA_SIMULACION_V03.md','docs/VALIDACION_BUILDS_V03.md','docs/RESULTADOS_BALANCE_V03.md','docs/PROPUESTA_BALANCE_V04.md'
]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()
missing=[x for x in files if not (ROOT/x).is_file()]
if missing: raise FileNotFoundError(missing)
manifest={'runUtc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'scriptVersions':{'reproduce_v03_pre_audit.py':'reconstructed-v03-repro-1','solve_real_builds.py':'real-builds-greedy-beam-v2-verified-jewel-placements','match_build_slot_budgets.py':'pairwise-exact-jewel-slots-v1','generate_v03_audit_results.py':'scenarios-A-B-C-coating-sensitivity-v1','sensitivity_v04.py':'one-factor-75-matchups-v1','write_audit_docs.py':'four-audit-docs-v1'},'sha256':{x:sha(ROOT/x) for x in files},'constraints':'Both SQLite catalogs read-only; game data path untouched; GitHub repository read-only; no commit or push.'}
OUT.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'Wrote {OUT}; hashed {len(files)} input, script, test, and output files.')
