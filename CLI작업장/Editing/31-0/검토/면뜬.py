"""면(6방)으로만 이을 때 땅에 안 이어진 덩이: 모서리·꼭짓점으로만 매달린 것. 숲 상자. 면뜬_숲.json"""
import sys,json,collections; sys.path.insert(0,'../../26-0'); from 공통 import *
B=(600,1420,2500,3240,-40,260); V=C.load_box(Path(L.AR),*B); N=np.array(io.REG.names+['?']); n=len(N); T=C.tables(); g=lambda k:np.resize(T[k],n); S=np.ones((3,3,3),bool)
so=~(g('air')|g('fluid')|g('plant')); so[-1]=0; so&=~np.isin(N,['light','fire']); s=so[V]; l,k=ndi.label(s); an=np.zeros(k+1,bool); an[0]=1
for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
fl=~an[l]; m,q=ndi.label(fl,S); sz=np.bincount(m.ravel()); sl=ndi.find_objects(m); anc=s&~fl; out=[]   # 면뜬 덩이끼리는 26방으로 묶음
for i,s0 in enumerate(sl,1):
    w=tuple(slice(max(a.start-1,0),a.stop+1) for a in s0); x=m[w]==i; c26=int((x&ndi.binary_dilation(anc[w],S)).sum()); c=collections.Counter(N[V[w][x]].tolist())
    out.append(dict(n=int(sz[i]),lo=[s0[2].start+B[0],s0[0].start+B[4],s0[1].start+B[2]],size=[s0[j].stop-s0[j].start for j in(2,0,1)],kind=dict(c.most_common(5)),c26=c26))
json.dump(out,open('면뜬_숲.json','w',encoding='utf8'),ensure_ascii=False); print('덩이',len(out),'칸',sum(e['n'] for e in out)); g_=collections.Counter(); 
for e in out: g_[next(iter(e['kind']))]+=1
print(g_.most_common(20)); print('6칸 넘는 것',sum(e['n']>=6 for e in out)); [print(e['n'],e['lo'],e['size'],e['kind'],'모서리 닿은 칸',e['c26']) for e in sorted(out,key=lambda e:-e['n'])[:70]]
