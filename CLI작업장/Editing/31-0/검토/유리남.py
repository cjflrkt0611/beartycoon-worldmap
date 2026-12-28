"""숲 상자에 지금 남은 유리·발광석 장식 덩이마다: 닿은 면 수, 닿은 것, 전(솎기 전)과 비교. 유리남.json"""
import sys,json,collections; sys.path.insert(0,'../../26-0'); from 공통 import *
B=(600,1420,2500,3240,-40,200); S=np.ones((3,3,3),bool); V=C.load_box(Path(L.AR),*B); A=C.load_box(Path('../솎기전'),*B); N=np.array(io.REG.names+['?']); n=len(N); T=C.tables(); g=lambda k:np.resize(T[k],n)
gl=np.array([a.endswith('stained_glass') for a in N]); li=np.isin(N,['glowstone','ochre_froglight','pearlescent_froglight','verdant_froglight','sea_lantern','shroomlight']); lf=np.array([a.endswith('_leaves') for a in N]); wd=np.array([a.endswith(('_log','_wood')) for a in N]); so=~(g('air')|g('fluid')|g('plant')); so[-1]=0
D=(gl|li)[V]; l,k=ndi.label(D,S); sz=np.bincount(l.ravel()); sl=ndi.find_objects(l); G=gl[V]; O=(so&~gl&~li)[V]; out=[]
def faces(m,o):
    c=0
    for ax in range(3):
        a=np.swapaxes(m,0,ax); b=np.swapaxes(o,0,ax); c+=int((a[1:]&b[:-1]).sum()+(a[:-1]&b[1:]).sum())
    return c
for i,s0 in enumerate(sl,1):
    s=tuple(slice(max(a.start-1,0),a.stop+1) for a in s0); m=l[s]==i
    if not (m&G[s]).any(): continue
    o=O[s]; oa=(so&~gl&~li)[A[s]]; r=ndi.binary_dilation(m)&~m; w=V[s]; r26=ndi.binary_dilation(m,S)&~m
    c6=int((m&ndi.binary_dilation(o)).sum()); k6=N[w[r&o]]
    out.append(dict(n=int(sz[i]),lo=[s0[2].start+B[0],s0[0].start+B[4],s0[1].start+B[2]],size=[s0[j].stop-s0[j].start for j in(2,0,1)],main=collections.Counter(N[w[m]].tolist()).most_common(1)[0][0],f=faces(m,o),f0=faces(m,oa),c26=int((m&ndi.binary_dilation(o,S)).sum()),leaf=int(lf[w[r26&o]].sum()),wood=int(wd[w[r26&o]].sum()),etc=dict(collections.Counter([x for x in N[w[r26&o]].tolist() if not x.endswith(('_leaves','_log','_wood'))]).most_common(4)),leaf0=int(lf[A[s]][r26&oa].sum())))
json.dump(out,open('유리남.json','w',encoding='utf8'),ensure_ascii=False); print('남은 유리 덩이',len(out),'칸',sum(e['n'] for e in out))
q=[e for e in out if e['n']>=8]; q.sort(key=lambda e:e['f']/e['n']); print('8칸 이상',len(q))
for e in q[:75]: print(e['n'],e['lo'],e['size'],e['main'],'면',e['f0'],'→',e['f'],'대각',e['c26'],'잎',e['leaf0'],'→',e['leaf'],'줄기',e['wood'],e['etc'])
q=[e for e in out if e['n']<8 and e['f']<=1]; print('작은데 닿은 면 1 이하',len(q)); [print(e['n'],e['lo'],e['main'],'면',e['f0'],'→',e['f'],'대각',e['c26'],'잎',e['leaf0'],'→',e['leaf'],'줄기',e['wood'],e['etc']) for e in q[:60]]
