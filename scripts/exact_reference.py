"""Independent exact polynomial input/witness checks; no generator imports."""
import hashlib
import json
import re
from fractions import Fraction as F
from pathlib import Path


def parse(text):
    tokens=re.findall(r'\(|\)|[^\s()]+',text);position=0
    def read():
        nonlocal position
        token=tokens[position];position+=1
        if token!='(':return token
        result=[]
        while tokens[position]!=')':result.append(read())
        position+=1
        return result
    commands=[]
    while position<len(tokens):commands.append(read())
    return commands


def add(a,b):
    result=dict(a)
    for power,value in b.items():result[power]=result.get(power,F(0))+value
    return {p:c for p,c in result.items() if c}


def multiply(a,b):
    result={}
    for (i,j),x in a.items():
        for (k,l),y in b.items():result[(i+k,j+l)]=result.get((i+k,j+l),F(0))+x*y
    return {p:c for p,c in result.items() if c}


def polynomial(term):
    if isinstance(term,str):
        if term=='x':return {(1,0):F(1)}
        if term=='y':return {(0,1):F(1)}
        n=F(term);return {(0,0):n} if n else {}
    op,*args=term
    if op=='+':
        out={}
        for t in args:out=add(out,polynomial(t))
        return out
    if op=='-':
        if len(args)==1:return {p:-c for p,c in polynomial(args[0]).items()}
        assert len(args)==2
        return add(polynomial(args[0]),{p:-c for p,c in polynomial(args[1]).items()})
    if op=='*':
        out={(0,0):F(1)}
        for t in args:out=multiply(out,polynomial(t))
        return out
    if op=='/':
        assert len(args)==2
        denominator=polynomial(args[1]);assert set(denominator)=={(0,0)}
        return {p:c/denominator[(0,0)] for p,c in polynomial(args[0]).items()}
    raise ValueError('Unsupported polynomial term:'+op)


def expected(row):
    family=row['family'];constant=F(row['constant'])
    shape={(1,1):F(1)} if family=='product' else {(2,0):F(1),(0,2):F(4) if family=='ellipse' else F(1)}
    shape[(0,0)]=constant if row['truth']=='unsat' else -constant
    return shape


def evaluate(poly,x,y):return sum((c*x**i*y**j for (i,j),c in poly.items()),F(0))


def verify_input(row,path):
    raw=Path(path).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['input_sha256']
    commands=parse(raw.decode());assert commands[0]==['set-logic','QF_NRA']
    assert commands[1:3]==[['declare-fun','x',[],'Real'],['declare-fun','y',[],'Real']]
    lo,hi=map(F,row['bounds'])
    assert (lo,hi)==((F(1,4),F(4)) if row['family']=='product' else (F(-3),F(3)))
    for command,variable in zip(commands[3:5],['x','y']):
        assert command[0]=='assert';conjunction=command[1];assert conjunction[0]=='and'
        a,b=conjunction[1:];assert a[0]=='<=' and a[2]==variable and b[0]=='<=' and b[1]==variable
        assert polynomial(a[1])==({(0,0):lo} if lo else {})
        assert polynomial(b[2])==({(0,0):hi} if hi else {})
    assert commands[5][0]=='assert' and commands[5][1][0]=='='
    lhs,rhs=commands[5][1][1:];actual=add(polynomial(lhs),{p:-c for p,c in polynomial(rhs).items()})
    target={p:c*F(row['scale']) for p,c in expected(row).items()}
    assert actual==target,(row['id'],actual,target)
    assert commands[6:]==[['check-sat'],['exit']]
    if row['truth']=='sat':
        x,y=map(F,row['exact_witness']);assert lo<=x<=hi and lo<=y<=hi
        assert evaluate(expected(row),x,y)==0
    else:
        minimum=F(row['constant'])+(lo*lo if row['family']=='product' else F(0))
        assert minimum>0
    return True


def exact_range(row):
    lo,hi=map(F,row['bounds']);constant=F(row['constant'])
    low,high=(lo*lo,hi*hi) if row['family']=='product' else (F(0),F(45) if row['family']=='ellipse' else F(18))
    sign=1 if row['truth']=='unsat' else -1
    return low+sign*constant,high+sign*constant


def allowed_answers(row):
    lo,hi=exact_range(row);budget=F(row['delta'])/F(row['scale'])
    exact_sat=lo<=0<=hi
    weakened_sat=lo<=budget and hi>=-budget
    return (['unsat'] if not exact_sat else [])+(['delta-sat'] if weakened_sat else [])


if __name__=='__main__':
    import sys
    cohort=json.loads(Path(sys.argv[1]).read_text());root=Path(sys.argv[2])
    for row in cohort['runs']:verify_input(row,root/(row['id']+'.smt2'));assert allowed_answers(row)
    print('Independent exact encoding, bounds, witness/range checks passed for',len(cohort['runs']),'inputs; no solver executed')
