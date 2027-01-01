"""정본을 다시 읽어 관찰 자리에 설 수 있는지와, 바뀐 열에 걸린 엔티티를 본다"""
from 강 import *
import collections
nm=lambda k:k.split(':')[-1]; J=json.load(open('_자리.json')); P=[(t,tuple(p)) for t in J['자리'] for p in J['자리'][t]]+[('눈',p) for p in ((2712,90,3316),(3225,92,2978),(2733,None,3655),(2745,None,3592))]
for t,B in BOX.items():
    V=rdw(*B); K=np.array(io.REG.keys); pas=(TT['air']|TT['plant'])
    for s,(x,y,z) in P:
        if not(B[0]<=x<B[1] and B[2]<=z<B[3]) or (s=='나')!=(t=='나'): continue
        c=V[:,z-B[2],x-B[0]]; h=[i for i in range(1,len(c)-1) if not pas[c[i-1]] and not TT['fluid'][c[i-1]] and pas[c[i]] and pas[c[i+1]]]; hy=[i+B[4] for i in h]; n=min(hy,key=lambda a:abs(a-(y if y is not None else 0))); print(s,(x,y,z),'설 곳',n,'딛는 것',nm(K[c[n-B[4]-1]]))
d=np.load('합_강과못.npz')['c']; col={(int(a),int(b)) for a,b in np.unique(d[:,[0,2]],axis=0)}; E=collections.Counter(); ex=[]
ER=L.AR.parent/'entities'
for a,b in ((5,5),(5,6),(5,7),(6,5),(6,6),(7,6)):
    f=ER/f'r.{a}.{b}.mca'
    if not f.exists() or not f.stat().st_size: continue
    r=f.read_bytes()
    for i in range(1024):
        p=io.payload(r,i)
        if not p: continue
        R=io.parse(p)[1]
        for e in (R['Entities'][1][1] if 'Entities' in R else []):
            q=[__import__('struct').unpack('>d',v)[0] if isinstance(v,bytes) else float(v) for v in e['Pos'][1][1]]; id_=e['id'][1]; id_=id_.decode() if isinstance(id_,bytes) else str(id_)
            if (int(np.floor(q[0])),int(np.floor(q[2]))) in col: E[id_]+=1; ex.append((id_,[round(v,1) for v in q]))
print('바뀐 열에 있는 엔티티',dict(E)); print([e for e in ex if not any(k in e[0] for k in('sheep','cow','pig','chicken','rabbit','horse','item:'))][:20])
