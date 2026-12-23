#!/usr/bin/env python3
"""Sequential mission runner; steps are explicit executable argv lists."""
import argparse, json, subprocess, fcntl, pathlib, sys
import mission_state as state
p=argparse.ArgumentParser(); p.add_argument('manifest'); p.add_argument('database'); p.add_argument('--status',action='store_true'); a=p.parse_args()
m=json.loads(pathlib.Path(a.manifest).read_text()); db=pathlib.Path(a.database); db.parent.mkdir(parents=True,exist_ok=True)
with open(str(db)+'.lock','a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    state.register(db,m['mission'],[s['name'] for s in m['steps']])
    if not a.status:
        for row,step in zip(state.status(db,m['mission']),m['steps']):
            if row['state']=='done': continue
            if not step.get('argv'):
                print('Pending implementation:',step['name'],file=sys.stderr); break
            result=subprocess.run(step['argv'],cwd=step.get('cwd'),capture_output=True,text=True)
            evidence={'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr}
            if result.returncode:
                pathlib.Path(str(db)+'.failure.json').write_text(json.dumps({'step':step['name'],**evidence},ensure_ascii=False)); print(json.dumps(evidence)); sys.exit(result.returncode)
            state.checkpoint(db,m['mission'],row['ordinal'],evidence)
    print(json.dumps(state.status(db,m['mission']),ensure_ascii=False,indent=2))
