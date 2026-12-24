import subprocess,sys,os,threading
from concurrent.futures import ThreadPoolExecutor as TE
H=os.path.dirname(os.path.abspath(__file__)); T='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1/사당퍼즐시험.py'; env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
def go(k):
    r=subprocess.run([sys.executable,'-X','utf8',T,H+f'/h{k}',str(k),str(25800+k-1)],capture_output=True,text=True,encoding='utf8',env=env); L=(r.stdout+r.stderr[-600:]).splitlines()
    with open(H+'/all.txt','a',encoding='utf8') as f: f.write(f'── {k} 통과 {sum(l.startswith("통과") for l in L)}\n'+'\n'.join(l for l in L if l.startswith('실패') or '실패 목록' in l or 'Error' in l or '틱' in l)+'\n')
with TE(int(sys.argv[1])) as ex: list(ex.map(go,[int(v) for v in sys.argv[2].split(',')]))
