"""Project checked saved outcomes for a browser replay; never runs the solver."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for file in ['FIRST_SCIENCE_SEAL.json','SCIENCE_SEAL.json']:
 for name,sha in json.loads((root/file).read_text())['files'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
study=json.loads((root/'results/first-analysis.json').read_text());validation=json.loads((root/'results/independent-validation.json').read_text());assert validation['passed']
keys=['id','base','truth','family','parameter','constant','epsilon','bounds','arm','scale','delta','answer','allowed_answers','answer_admissible','execution_valid','printed_box','midpoint','physical_residual','physical_budget','within_physical_epsilon','within_scaled_delta','model_parsed']
projection={'summary':study['summary'],'validation':validation,'comparisons':study['comparisons'],'attempts':{r['id']:{k:r[k] for k in keys if k in r} for r in study['attempts']}}
raw=(json.dumps(projection,separators=(',',':'))+'\n').encode();(root/'site/study.json').write_bytes(raw);sha=hashlib.sha256(raw).hexdigest();(root/'site/data-hash.txt').write_text(sha+'\n')
print('Projected',len(projection['comparisons']),'comparisons and',len(projection['attempts']),'saved attempts; all science seals pass;',len(raw),'bytes')
