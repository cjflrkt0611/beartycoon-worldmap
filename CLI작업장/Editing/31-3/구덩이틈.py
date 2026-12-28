"""산들바람 언덕: ① 사방이 막힌 꺼진 땅(싱크홀) ② 벽의 좁은 틈(긁힌 자국). 정본 읽기만"""
import sys,json,time,heapq; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; import collections; t=time.time(); V=np.load('_언덕.npy',mmap_mode='r'); T_=ids(json.load(open('_언덕_이름.json'))); nm=NM[T_]; X0,Z0,Y0=2560,2540,-64; TT=C.tables()
ART=np.array([n.endswith(('_planks','_stairs','_slab','_wall','_fence','_wool','_concrete','_bricks','_tiles','_trapdoor','_door','_carpet','_glass','_pane','_log','_wood','_lantern','_terracotta_','_fence_gate')) or n in('barrel','lantern','farmland','wheat','hay_block','cobblestone_wall','glass','bricks','campfire','iron_bars','ladder','smooth_stone','quartz_block','dark_prismarine','prismarine') for n in nm])
so=~(TT['air'][T_]|TT['plant'][T_]|TT['fluid'][T_]|TT['tree'][T_])[V]; H=len(so); g=np.where(so.any(0),H-1-np.argmax(so[::-1],0),0)+Y0; fl=(TT['fluid'][T_][V]); wt=np.where(fl.any(0),H-1-np.argmax(fl[::-1],0),-999)+Y0; top=nm[V[g-Y0,np.arange(g.shape[0])[:,None],np.arange(g.shape[1])[None]]]
art=ND.binary_dilation(ND.binary_closing(ART[V[60:]].any(0),iterations=2),iterations=1); print('재기',round(time.time()-t,1))
s=np.where(wt>g,wt,g).astype(np.int32)
from scipy.ndimage import grey_erosion
# 채우기(우선순위 물채움)
h=s; f=np.full(h.shape,10**6,np.int32); q=[]; Zn,Xn=h.shape
for i in range(Zn):
    for j in(0,Xn-1): f[i,j]=h[i,j]; q.append((int(h[i,j]),i,j))
for j in range(Xn):
    for i in(0,Zn-1): f[i,j]=h[i,j]; q.append((int(h[i,j]),i,j))
heapq.heapify(q)
while q:
    v,i,j=heapq.heappop(q)
    if v>f[i,j]: continue
    for a,b in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
        if 0<=a<Zn and 0<=b<Xn and f[a,b]==10**6: f[a,b]=max(v,h[a,b]); heapq.heappush(q,(int(f[a,b]),a,b))
HZ_=np.load('_언덕고침_판.npz')['HZ']; dep=np.where(HZ_,f-h,0); print('채움',round(time.time()-t,1)); lab,n=ND.label((dep>=1)&(wt<=g)); R=[]
for i,sl in enumerate(ND.find_objects(lab),1):
    m=lab[sl]==i; d=int(dep[sl][m].max()); k=int(m.sum())
    if d>=2: ij=np.argwhere(m&(dep[sl]==d))[0]; z,x=int(ij[0]+sl[0].start+Z0),int(ij[1]+sl[1].start+X0); R.append(dict(깊이=d,칸=k,x=x,z=z,y=int(g[z-Z0,x-X0]),건물=bool(art[sl][m].mean()>.3),재질=str(top[z-Z0,x-X0]),상자=[int(sl[1].start+X0),int(sl[1].stop-1+X0),int(sl[0].start+Z0),int(sl[0].stop-1+Z0)]))
R.sort(key=lambda r:-r['깊이']*1000-r['칸']); json.dump(R,open('_구덩이.json','w'),ensure_ascii=False); np.savez_compressed('_언덕높이.npz',g=g.astype(np.int16),wt=wt.astype(np.int16),art=art,dep=dep.astype(np.int16)); N=[r for r in R if not r['건물']]; print('깊이 2칸↑ 구덩이',len(R),'건물 아닌 것',len(N),collections.Counter(min(r['깊이'],8) for r in N))
for r in N[:45]: print(r)
