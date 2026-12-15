"""Prospective authored polynomial cohort; no solver calls or outcome selection."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


def smt(q):
    q=F(q)
    if q<0:return f'(- {smt(-q)})'
    return str(q.numerator) if q.denominator==1 else f'(/ {q.numerator} {q.denominator})'


def generate(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    runs=[];comparisons=[]
    for truth in ['sat','unsat']:
        tolerances=[F(1,100),F(1,10000)] if truth=='sat' else [F(1,100)]
        scales=[F(1,1000),F(1,10),F(10),F(1000)] if truth=='sat' else [F(1,1000),F(1),F(1000)]
        for family in ['circle','ellipse','product']:
            for parameter in [F(1,2),F(1),F(3,2),F(2)]:
                for epsilon in tolerances:
                    base=f'{truth}-{family}-p{parameter.numerator}_{parameter.denominator}-e{epsilon.denominator}'
                    bounds=[F(1,4),F(4)] if family=='product' else [F(-3),F(3)]
                    power=f'(* x y)' if family=='product' else ('(+ (* x x) (* 4 (* y y)))' if family=='ellipse' else '(+ (* x x) (* y y))')
                    constant=parameter if family=='product' or truth=='unsat' else parameter**2
                    residual=f'({"-" if truth=="sat" else "+"} {power} {smt(constant)})'
                    meta={'base':base,'truth':truth,'family':family,'parameter':str(parameter),'constant':str(constant),'epsilon':str(epsilon),'bounds':[str(x) for x in bounds],
                          'exact_witness':[str(parameter),str(F(1) if family=='product' else F(0))] if truth=='sat' else None}
                    def add(identity,scale,delta,arm):
                        equation=residual if scale==1 else f'(* {smt(scale)} {residual})'
                        content='\n'.join(['(set-logic QF_NRA)','(declare-fun x () Real)','(declare-fun y () Real)',
                            *[f'(assert (and (<= {smt(bounds[0])} {v}) (<= {v} {smt(bounds[1])})))' for v in ['x','y']],
                            f'(assert (= {equation} 0))','(check-sat)','(exit)',''])
                        (root/(identity+'.smt2')).write_text(content)
                        runs.append(dict(meta,id=identity,arm=arm,scale=str(scale),delta=str(delta),input_sha256=hashlib.sha256(content.encode()).hexdigest()))
                    canonical=base+'-canonical';add(canonical,F(1),epsilon,'canonical')
                    for scale in scales:
                        suffix=f's{scale.numerator}_{scale.denominator}'
                        fixed=base+'-'+suffix+'-fixed';aware=base+'-'+suffix+'-aware'
                        add(fixed,scale,epsilon,'fixed');add(aware,scale,scale*epsilon,'aware')
                        comparisons.append({'id':base+'-'+suffix,'base':base,'truth':truth,'scale':str(scale),'canonical':canonical,'fixed':fixed,'aware':aware})
    assert len(runs)==300 and len(comparisons)==132
    return {'cohort':'authored analytic polynomial constraints, not natural applications','runs':runs,'comparisons':comparisons}


if __name__=='__main__':
    import sys
    manifest=generate(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(manifest,indent=2)+'\n')
    print(len(manifest['runs']),'planned first attempts;',len(manifest['comparisons']),'matched comparisons')
