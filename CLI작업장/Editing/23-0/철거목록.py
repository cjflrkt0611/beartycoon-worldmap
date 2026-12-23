"""던전 N 철거 목록: 공사 기록(옛 → 새)을 거슬러 맨 처음 칸 값으로. 기록 밖 찌꺼기도 찾음. 읽기만 → 철거_N.npz(p,전,후,keys), 남는 다름 요약"""
import sys,json,collections; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(WS/'Source')]
import numpy as np, b31_io as io
N=int(sys.argv[1]); E=WS/'Editing/16-0'; sx,sz=(96,-92) if N==7 else (0,0)
def ps(s):
    n,_,q=s.strip().partition('['); return io.REG.get(n,**dict(t.split('=') for t in q[:-1].split(','))) if q else io.REG.get(n)
F={1:['던전옮김/옮김1_칸.json','던전모음/제단_칸.json'],2:['던전옮김/옮김2_칸.json'],3:[],4:['던전4/던전4_칸.json'],5:['던전5/던전5_칸.json'],6:['던전6/던전6_칸.json'],7:['던전7호/던전7호_칸.json']}[N]+[f'던전새/{N}/던전새{N}_칸.json']
d=np.load(WS/f'Editing/23-0/대조_{N}.npz'); K=[str(k) for k in d['keys']]; g=np.array([ps(k) for k in K]); A=g[d['A']]; P=g[d['P']]; o=d['o']
first={}; last={}; mem={}
for f in F:
    r=json.load(open(E/f,encoding='utf8')); r=r['칸'] if isinstance(r,dict) else r; k=0
    for c in r:
        q=(c['x']+sx,c['y']-80,c['z']+sz)
        if N==3 and c['x']>4100: continue
        if not all(o[i]<=q[i]<o[i]+A.shape[(2,0,1)[i]] for i in range(3)): k+=1; continue
        for t in('전','후'):
            if c[t] not in mem: mem[c[t]]=ps(c[t])
        first.setdefault(q,mem[c['전']]); last[q]=mem[c['후']]
    print(N,f,len(r),'상자 밖',k,'예',r[0])
q=np.array(list(first)); ix=(q[:,1]-o[1],q[:,2]-o[2],q[:,0]-o[0]); v0=np.array(list(first.values())); v1=np.array([last[tuple(t)] for t in q.tolist()]); T=A.copy(); T[ix]=v0; M=np.zeros(A.shape,bool); M[ix]=1
nm=np.array(io.REG.names); cur=A[ix]
REGOK=np.ones(A.shape,bool)
for a in range(A.shape[2]):
    for b in range(0,1):
        pass
rx=(np.arange(A.shape[2])+o[0]-sx)>>9; rz=(np.arange(A.shape[1])+o[2]-sz)>>9
B={1:'옮김1',2:'옮김2',3:'새3',4:'4',5:'5',6:'6',7:'7호'}[N]; have={p.name for p in (WS/f'백업/16-0/16-0_던전{B}_전/region').glob('*')}
for j,b in enumerate(rz):
    for i,a in enumerate(rx):
        if f'r.{a}.{b}.mca' not in have: REGOK[:,j,i]=0
print(' 합친 칸',len(q),'되돌릴 칸',int((cur!=v0).sum()),'지금≠마지막 기록',int((cur!=v1).sum()),collections.Counter(zip(nm[v1[cur!=v1]].tolist(),nm[cur[cur!=v1]].tolist())).most_common(12))
z=REGOK[ix]&(P[ix]!=v0); print(' 백업과 첫 기록 다름',int(z.sum()),collections.Counter(zip(nm[P[ix][z]].tolist(),nm[v0[z]].tolist())).most_common(12))
O=REGOK&~M&(P!=A); w=np.argwhere(O); print(' 기록 밖 다름',len(w),collections.Counter(zip(nm[P[O]].tolist(),nm[A[O]].tolist())).most_common(16)); 
if len(w): print('  y',sorted(collections.Counter(((w[:,0]+o[1])//8*8).tolist()).items()),'x',w[:,2].min()+o[0],w[:,2].max()+o[0],'z',w[:,1].min()+o[2],w[:,1].max()+o[2])
np.savez_compressed(WS/f'Editing/23-0/철거_{N}.npz',T=T,A=A,M=M,O=O,P=P,o=o,keys=np.array(io.REG.keys))
