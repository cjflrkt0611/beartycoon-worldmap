"""_언덕_후2.npy(새 판)를 _언덕.npy(원래)와 _언덕_후.npy(지금 정본)에 견줌"""
import json,sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; import collections
K=json.load(open('_언덕_이름.json')); T_=ids(K); nm=NM[T_]; X0,Z0,YY=2560,2540,-64; s_=slice(-34+64,140+64); A=np.array(np.load('_언덕.npy',mmap_mode='r')[s_]); N=np.array(np.load('_언덕_후2.npy',mmap_mode='r')[s_]); TT=C.tables(); H,Z,X=A.shape; y0=-34
OP=(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[T_]; TREE=TT['tree'][T_]; LOG=np.array([n.endswith(('_log','_wood')) for n in nm]); PLT=TT['plant'][T_]
gh=lambda V:(lambda so:np.where(so.any(0),H-1-np.argmax(so[::-1],0),0).astype(int))(~OP[V]); g,h=gh(A),gh(N); d=np.load('_언덕고침_판2.npz'); d=np.load('_언덕손질_판.npz'); slit=d['slit']; bl=d['bl']; dbl=ND.distance_transform_edt(~bl)
def steps(h):
    m=np.zeros(h.shape,bool)
    for a,b in(((slice(1,None),slice(None)),(slice(None,-1),slice(None))),((slice(None),slice(1,None)),(slice(None),slice(None,-1)))):
        for u,v in((a,b),(b,a)): c=(np.abs(g[u]-g[v])<=1)&(h[u]-h[v]>=3); w=m[u]; w|=c
    return m
m=steps(h); near=m&(dbl<=16); print('실제 새 턱(전 1칸 이하 → 3칸 이상)',int(m.sum()),'건물 16칸 안',int(near.sum()),'틈 메움 밖',int((m&~slit).sum()),[(int(j+X0),int(g[i,j]+y0),int(h[i,j]+y0),int(i+Z0)) for i,j in np.argwhere(near|(m&~slit))[:14]])
logc=LOG[N]; lc=logc.any(0); q=np.argwhere(ND.binary_dilation(logc.any(0))); 
l,n=ND.label(ND.binary_dilation(lc),np.ones((3,3))); hole=[]
for i,sl in enumerate(ND.find_objects(l),1):
    sl=tuple(slice(max(q.start-1,0),q.stop+1) for q in sl); mm=l[sl]==i; r_=ND.binary_dilation(mm,np.ones((3,3)))&~mm; 
    if r_.any() and (h[sl]!=g[sl]).any():
        dd=np.median(h[sl][r_])-np.median(h[sl][mm]); d0=np.median(g[sl][r_])-np.median(g[sl][mm])
        if dd-d0>=2: a,b=np.argwhere(mm)[0]; hole.append((float(dd),int(b+sl[1].start+X0),int(a+sl[0].start+Z0)))
print('구멍 속 나무',len(hole),hole[:10])
ch=A!=N; up=np.zeros(ch.shape,bool); up[1:]=ch[:-1]|ch[1:]; pl=PLT[N]&(up|ch); soil=np.isin(nm,['grass_block','dirt','podzol','coarse_dirt','rooted_dirt','moss_block','farmland','mud','snow_block']); bad=pl[1:]&~(soil[N[:-1]]|PLT[N[:-1]]|TREE[N[:-1]]); w=nm[N[1:][bad]]; print('받침 이상한 풀',collections.Counter(w.tolist()).most_common(6))
two=np.array([n in('tall_grass','large_fern','sunflower','lilac','rose_bush','peony') for n in nm]); t=two[N]&(up|ch); up_=np.zeros(ch.shape,bool); up_[:-1]=N[1:]==0; k2=np.array([K[i] for i in range(len(K))]); lowr=np.array([('half=lower' in q) for q in K]); L=t&lowr[N]; U=t&~lowr[N]; b1=L[:-1]&~two[N[1:]]; b2=U[1:]&~two[N[:-1]]; print('반쪽 두 칸 풀',int(b1.sum()),int(b2.sum()))
lf=LOG[N][1:]&~LOG[N][:-1]&OP[N[:-1]]&~LOG[A][1:]; print('밑 뜬 새 줄기',int(lf.sum())); print('줄기 칸 변화',int((LOG[A]&(A!=N)).sum()),'물 변화',collections.Counter(nm[A[(np.isin(nm,['water'])[A])&ch]].tolist()))
W=np.array(np.load('_언덕_후.npy',mmap_mode='r')[s_]); dd=W!=N; print('지금 정본과 다른 칸',int(dd.sum()),'열',int(dd.any(0).sum())); q=dd&~ch; print('원래로 되돌아가는 칸',int(q.sum()))
for x,z in((3032,3699),(2841,3568),(2973,2917),(2842,3569)):
    c=N[:,z-Z0,x-X0]; print((x,z),[ (y+y0,nm[c[y]]) for y in range(1,H) if (OP[c[y]]!=OP[c[y-1]])][:8],'둘레 땅',(h[z-Z0-2:z-Z0+3,x-X0-2:x-X0+3]+y0).tolist())
