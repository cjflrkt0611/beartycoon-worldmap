"""별채 둘레 상자 안의 엔티티와, 발밑이 비었는지(읽기만)"""
from 공전 import *
import pathlib,re,struct,subprocess
sv=pathlib.Path(L.AR).parent
while not (sv/'level.dat').exists() and sv.parent!=sv: sv=sv.parent
b=(1630,1935,4420,4812,-40,90); V=rdnow(*b); O=(b[0],b[4],b[2]); A=put(V.copy(),O,['다리밑흙','별채고침']+W5[::-1],'b'); ch=ND.binary_dilation((A!=V).any(0),np.ones((3,3))); E=TT['air']|TT['plant']
ps=sorted(sv.rglob('entities/r.3.8.mca'))+sorted(sv.rglob('entities/r.3.9.mca')); print([str(p.relative_to(sv)) for p in ps]); C=collections.Counter()
for p in ps:
    if 'overworld' not in str(p) and p.parent.parent!=sv: continue
    raw=p.read_bytes()
    for i in range(1024):
        if raw[i*4:i*4+4]==b'\0\0\0\0': continue
        k,r=io.parse(io.payload(raw,i)); es=r.get('Entities',r.get('entities')); 
        for g in (es[1][1] if es else []):
            po=[struct.unpack('>d',q)[0] if isinstance(q,(bytes,bytearray)) else float(q) for q in g['Pos'][1][1]]; x,y,z=po
            if not(b[0]<=x<b[1] and b[2]<=z<b[3]): continue
            j,h=int(z)-O[2],int(x)-O[0]; id_=str(g['id'][1]); yy=int(np.floor(y))-O[1]; bel=nx(V[yy-1,j,h]) if 0<yy<V.shape[0] else '?'; C[(id_,'바뀐 땅 위' if ch[j,h] else '그대로인 땅')]+=1
            if ch[j,h]: print(id_,[round(q,1) for q in po],'발밑',bel,'그 자리',nx(V[yy,j,h]) if 0<yy<V.shape[0] else '?')
print(dict(C))
f=sv/'datapacks/bt_shrine/data/bt_shrine/function'
for l in (f/'tick.mcfunction').read_text('utf8').splitlines():
    if '1776' in l or '1807' in l: print(l[:220])
for n in('one','f2'):
    t=(f/f's18/r7/{n}.mcfunction').read_text('utf8').splitlines(); print(n,[l[:160] for l in t if '1792' in l][:2])
print(subprocess.run(['grep','-rl','s18/r7/one',str(f)],capture_output=True,text=True,encoding='utf8').stdout.replace(str(sv),'')[:300])
