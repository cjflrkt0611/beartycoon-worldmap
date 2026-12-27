"""못 닿는 굴집을 빼고 다시 짓기를 모두 닿을 때까지"""
import subprocess,sys,json,re,os; E={**os.environ,'PYTHONUTF8':'1','PYTHONHASHSEED':'0'}
open('_굴집뺄것.json','w').write('[]')
for t in range(9):
    a=subprocess.run([sys.executable,'동굴자연.py'],capture_output=True,text=True,encoding='utf8',env=E); assert a.returncode==0,a.stderr[-1500:]
    b=subprocess.run([sys.executable,'동굴검사.py'],capture_output=True,text=True,encoding='utf8',env=E); 
    l=[q for q in b.stdout.splitlines() if q.startswith('굴집')]; m=re.findall(r'\(\[(\d+), (\d+), (\d+)\], (\d+)\)',l[0]) if l else None; print(t,l,len(m) if m is not None else b.stderr[-800:],flush=True)
    if not m: break
    B=json.load(open('_굴집뺄것.json')); B+=[[int(q) for q in k[:3]] for k in m]; json.dump(B,open('_굴집뺄것.json','w'))
print(a.stdout[-900:]); print(b.stdout)
