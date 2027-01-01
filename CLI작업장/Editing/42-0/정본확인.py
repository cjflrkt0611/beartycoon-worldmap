"""바뀐 열에 걸린 엔티티와, 가 볼 자리에 설 수 있는지 (정본 읽기만): 정본확인.py [자리]"""
from 물 import *
import struct; from concurrent.futures import ThreadPoolExecutor as TP
d=np.load('합_물가.npz')['c']; col={(int(a),int(b)) for a,b in np.unique(d[:,[0,2]],axis=0)}; E=collections.Counter(); ex=[]; ER=L.AR.parent/'entities'
for a,b in np.unique(d[:,[0,2]]>>9,axis=0).tolist():
    f=ER/f'r.{a}.{b}.mca'
    if not f.exists() or not f.stat().st_size: continue
    r=f.read_bytes()
    for i in range(1024):
        p=io.payload(r,i)
        if not p: continue
        R=io.parse(p)[1]
        for e in (R['Entities'][1][1] if 'Entities' in R else []):
            q=[struct.unpack('>d',v)[0] if isinstance(v,bytes) else float(v) for v in e['Pos'][1][1]]; id_=e['id'][1]; id_=id_.decode() if isinstance(id_,bytes) else str(id_)
            if (int(np.floor(q[0])),int(np.floor(q[2]))) in col: E[id_]+=1; ex.append((id_,[round(v,1) for v in q]))
AN='sheep cow pig chicken rabbit horse donkey goat fox wolf bat squid cod salmon fish'.split()
print('바뀐 열의 엔티티',dict(E)); print('동물 말고',[e for e in ex if not any(k in e[0] for k in AN)][:30])
if '자리' in sys.argv:
    T=re.findall(r'^\| (.+?) \| (`/tp.+) \|$',open('../../../review/claude/42-0_맵전체물가.md',encoding='utf8').read(),re.M)
    for t,s in T:
        for q in re.findall(r'/tp (-?\d+) (-?\d+) (-?\d+)',s):
            x,y,z=map(int,q); v=rdw(x,x+1,z,z+1,y-2,y+3)[:,0,0]; K=np.array(io.REG.keys); n=[k.split(':')[-1] for k in K[v]]; pas=TT['air']|TT['plant']; print('좋음' if pas[v[2]] and pas[v[3]] and not(pas|TT['fluid'])[v[1]] else '안 됨',t,(x,y,z),'딛는 것',n[1],'| 발',n[2])
