"""Read terminal outcomes and evaluate printed midpoint residuals exactly."""
import hashlib
import json
import re
from fractions import Fraction as F
from pathlib import Path
from exact_reference import verify_input,evaluate,expected,allowed_answers


def analyze(project,artifact):
    project=Path(project);artifact=Path(artifact)
    terminal=json.loads((artifact/'TERMINAL.json').read_text());assert terminal['attempts']==terminal['expected']==300
    cohort=json.loads((project/'cohort.json').read_text());results={}
    for row in cohort['runs']:
        verify_input(row,project/'inputs'/(row['id']+'.smt2'))
        folder=artifact/row['id'];attempt=json.loads((folder/'attempt.json').read_text())
        assert attempt['input_sha256']==row['input_sha256'] and attempt['id']==row['id']
        stdout=(folder/'stdout.txt').read_text();stderr=(folder/'stderr.txt').read_text()
        matches=re.findall(r'(?m)^(unsat|delta-sat)(?: with delta = [^\n]+)?\s*$',stdout)
        valid=attempt['status']=='exited' and attempt['exit']==0 and len(matches)==1 and not stderr.strip()
        result=dict(row,execution_valid=valid,status=attempt['status'],exit=attempt['exit'],seconds=attempt['seconds'],answer=matches[0] if len(matches)==1 else None,allowed_answers=allowed_answers(row),stdout_sha256=hashlib.sha256(stdout.encode()).hexdigest(),stderr_sha256=hashlib.sha256(stderr.encode()).hexdigest())
        result['answer_admissible']=result['answer'] in result['allowed_answers'] if valid else None
        if valid and result['answer']=='delta-sat':
            bounds={}
            try:
                for variable,a,b in re.findall(r'(?m)^([xy])\s*:\s*\[\s*([^,\]]+)(?:,\s*([^\]]+))?\]\s*$',stdout):
                    lo=F(a);hi=F(b) if b else lo;assert lo<=hi;bounds[variable]=[lo,hi]
                assert set(bounds)=={'x','y'}
                x,y=[sum(bounds[v],F(0))/2 for v in ['x','y']]
                domain_lo,domain_hi=map(F,row['bounds']);assert domain_lo<=x<=domain_hi and domain_lo<=y<=domain_hi
                residual=abs(evaluate(expected(row),x,y));budget=F(row['delta'])/F(row['scale'])
                result.update(printed_box={v:[str(z) for z in bounds[v]] for v in ['x','y']},midpoint=[str(x),str(y)],physical_residual=str(residual),physical_budget=str(budget),within_physical_epsilon=residual<=F(row['epsilon']),within_scaled_delta=residual<=budget,printed_rounding_sensitive=abs(residual-budget)<=F(1,10**12),model_parsed=True)
            except (ValueError,AssertionError,ZeroDivisionError):result['model_parsed']=False
        results[row['id']]=result
    comparisons=[]
    for c in cohort['comparisons']:
        group={arm:results[c[arm]] for arm in ['canonical','fixed','aware']}
        usable=c['truth']=='sat' and all(r['execution_valid'] and r['answer']=='delta-sat' and r.get('model_parsed') for r in group.values())
        comparisons.append(dict(c,usable_midpoint_comparison=usable,physical_epsilon_pass={arm:r.get('within_physical_epsilon') for arm,r in group.items()},answers={arm:r['answer'] for arm,r in group.items()}))
    usable=[c for c in comparisons if c['usable_midpoint_comparison']]
    return {'scope':'Authored analytic cohort only; no solver algorithm or real-world safety improvement claim','attempts':list(results.values()),'comparisons':comparisons,'summary':{'planned_attempts':300,'execution_valid':sum(r['execution_valid'] for r in results.values()),'inadmissible_answer_flags':sum(r['answer_admissible'] is False for r in results.values()),'sat_comparison_total':96,'usable_sat_comparisons':len(usable),'physical_epsilon_pass':{arm:sum(c['physical_epsilon_pass'][arm] is True for c in usable) for arm in ['canonical','fixed','aware']},'aware_fix_fixed_fail':sum(c['physical_epsilon_pass']['aware'] and not c['physical_epsilon_pass']['fixed'] for c in usable),'aware_loss_fixed_pass':sum(not c['physical_epsilon_pass']['aware'] and c['physical_epsilon_pass']['fixed'] for c in usable)}}


if __name__=='__main__':
    import sys
    out=analyze(sys.argv[1],sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['summary'],indent=2))
