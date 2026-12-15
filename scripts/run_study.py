"""Run each frozen input exactly once; do not analyze scientific outputs here."""
import datetime
import hashlib
import json
import subprocess
import time
from fractions import Fraction
from pathlib import Path
root=Path('/work');out=root/'output';out.mkdir(exist_ok=True)
cohort=json.loads((root/'cohort.json').read_text())
version=subprocess.check_output(['dreal','--version'],universal_newlines=True)
(out/'version.txt').write_text(version)
if '4.21.06.1' not in version:raise RuntimeError('Unexpected runtime version')
records=[]
for row in cohort['runs']:
    path=root/'inputs'/(row['id']+'.smt2')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=row['input_sha256']:raise RuntimeError('Input drift')
    folder=out/row['id'];folder.mkdir()
    command=['dreal','--precision',str(float(Fraction(row['delta']))),'--produce-models','--jobs','1','--random-seed','0',str(path)]
    start=time.perf_counter();status='exited';exit_code=None
    with (folder/'stdout.txt').open('w') as stdout,(folder/'stderr.txt').open('w') as stderr:
        try:exit_code=subprocess.run(command,stdout=stdout,stderr=stderr,timeout=15).returncode
        except subprocess.TimeoutExpired:status='timeout'
        except Exception as error:status='launch_error';stderr.write(repr(error))
    record={'id':row['id'],'command':command,'status':status,'exit':exit_code,'seconds':time.perf_counter()-start,'input_sha256':row['input_sha256']}
    (folder/'attempt.json').write_text(json.dumps(record,indent=2)+'\n');records.append(record)
    print('Attempt terminal: '+row['id'],flush=True)
(out/'attempts.json').write_text(json.dumps(records,indent=2)+'\n')
(out/'TERMINAL.json').write_text(json.dumps({'attempts':len(records),'expected':300,'outcomes_analyzed':False,'utc':datetime.datetime.utcnow().isoformat()+'Z'},indent=2)+'\n')
