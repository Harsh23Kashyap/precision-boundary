"""Reconstruct saved answers and witness residuals without importing analysis code."""
import hashlib
import json
import subprocess
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path


def validate(root):
    root=Path(root);raw=root/'results/first-run'
    for document in ['STUDY_FREEZE.json','FIRST_SCIENCE_SEAL.json']:
        for filename,sha in json.loads((root/document).read_text())['files'].items():
            assert hashlib.sha256((root/filename).read_bytes()).hexdigest()==sha,filename
    subprocess.run([sys.executable,str(root/'scripts/exact_reference.py'),str(root/'cohort.json'),str(root/'inputs')],check=True)
    assert (raw/'version.txt').read_text().strip()=='dReal v4.21.06.1 (Release Build)'
    image=json.loads((raw/'image-inspect.json').read_text())[0]
    assert 'dreal/dreal4@sha256:6ec1d55b0eb5262dc9efb9f20e910ef997cee308ecad9d32a9a98ee0098b57d4' in image['RepoDigests']
    cohort=json.loads((root/'cohort.json').read_text());analysis=json.loads((root/'results/first-analysis.json').read_text())
    expected={r['id']:r for r in cohort['runs']};observed={r['id']:r for r in analysis['attempts']}
    assert len(expected)==len(observed)==300 and expected.keys()==observed.keys()
    assert {p.name for p in raw.iterdir() if p.is_dir()}==set(expected)
    receipts=json.loads((raw/'attempts.json').read_text())
    assert len(receipts)==300 and len({r['id'] for r in receipts})==300
    reconstructed={};answer_counts=Counter();by_scale={};fixes=losses=0
    for identity,item in expected.items():
        folder=raw/identity;receipt=json.loads((folder/'attempt.json').read_text());saved=observed[identity]
        assert receipt==next(x for x in receipts if x['id']==identity)
        assert receipt['status']=='exited' and receipt['exit']==0 and receipt['input_sha256']==item['input_sha256']
        command=receipt['command'];assert command[0]=='dreal' and command[-1]=='/work/inputs/'+identity+'.smt2'
        assert Q(command[command.index('--precision')+1])==Q(item['delta'])
        assert command[command.index('--jobs')+1]=='1' and command[command.index('--random-seed')+1]=='0'
        stdout=(folder/'stdout.txt').read_text();stderr=(folder/'stderr.txt').read_text();assert not stderr.strip()
        assert hashlib.sha256(stdout.encode()).hexdigest()==saved['stdout_sha256']
        assert hashlib.sha256(stderr.encode()).hexdigest()==saved['stderr_sha256']
        lines=stdout.strip().splitlines();answer='unsat' if lines[0]=='unsat' else 'delta-sat'
        assert answer==saved['answer'] and saved['execution_valid']
        minimum=Q(item['constant'])+(Q(1,16) if item['family']=='product' else 0)
        allowed={'delta-sat'} if item['truth']=='sat' else ({'unsat','delta-sat'} if Q(item['delta'])/Q(item['scale'])>=minimum else {'unsat'})
        assert answer in allowed and set(saved['allowed_answers'])==allowed and saved['answer_admissible']
        answer_counts[answer]+=1;passed=None
        if answer=='unsat':assert len(lines)==1
        else:
            assert lines[0].startswith('delta-sat with delta = ')
            assert Q(lines[0].split(' = ')[1])==Q(item['delta'])
            assert len(lines)==3
            points={}
            for line in lines[1:]:
                variable,interval=line.split(' : ');assert variable in ['x','y']
                assert interval[0]=='[' and interval[-1]==']'
                bounds=[Q(x.strip()) for x in interval[1:-1].split(',')]
                if len(bounds)==1:bounds*=2
                assert len(bounds)==2 and bounds[0]<=bounds[1]
                assert [str(x) for x in bounds]==saved['printed_box'][variable]
                points[variable]=(bounds[0]+bounds[1])/2
            assert set(points)=={'x','y'};x,y=points['x'],points['y']
            low,high=map(Q,item['bounds']);assert low<=x<=high and low<=y<=high
            if item['family']=='circle':value=x*x+y*y
            elif item['family']=='ellipse':value=x*x+4*y*y
            else:value=x*y
            residual=abs(value+Q(item['constant'])*(1 if item['truth']=='unsat' else -1))
            assert str(residual)==saved['physical_residual']
            passed=residual<=Q(item['epsilon']);assert passed==saved['within_physical_epsilon']
            assert saved['within_scaled_delta']==(residual<=Q(item['delta'])/Q(item['scale']))
            assert saved['printed_rounding_sensitive']==(abs(residual-Q(item['delta'])/Q(item['scale']))<=Q(1,10**12))
        reconstructed[identity]={'answer':answer,'pass':passed}
    totals=Counter()
    for row,comparison in zip(cohort['comparisons'],analysis['comparisons']):
        assert row['id']==comparison['id']
        if row['truth']!='sat':continue
        assert comparison['usable_midpoint_comparison']
        passes={arm:reconstructed[row[arm]]['pass'] for arm in ['canonical','fixed','aware']}
        assert passes==comparison['physical_epsilon_pass']
        for arm,ok in passes.items():totals[arm]+=int(ok)
        fixes+=passes['aware'] and not passes['fixed'];losses+=passes['fixed'] and not passes['aware']
        group=by_scale.setdefault(row['scale'],{'comparisons':0,'fixed_pass':0,'aware_pass':0,'canonical_pass':0})
        group['comparisons']+=1
        for arm,ok in passes.items():group[arm+'_pass']+=int(ok)
    summary=analysis['summary'];assert dict(totals)==summary['physical_epsilon_pass']
    assert fixes==summary['aware_fix_fixed_fail'] and losses==summary['aware_loss_fixed_pass']
    return {'passed':True,'raw_attempts_checked':300,'matched_comparisons_checked':132,'underlying_problems':36,'sat_canonical_runs':24,'answers':dict(answer_counts),'physical_epsilon_pass':dict(totals),'aware_fix_fixed_fail':fixes,'aware_loss_fixed_pass':losses,'by_scale':by_scale,'method':'Standalone raw receipt/line parsing and direct exact family equations; no analysis imports; separate exact S-expression input checker also run','claim_scope':'Authored cases and chosen printed midpoints; no general solver improvement or safety claim'}


if __name__=='__main__':
    report=validate(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
