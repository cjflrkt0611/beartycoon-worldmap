"""31-3 숲 쪽 검토 지적 손질: 정본을 다시 읽어 → 합_숲손질.npz (정본 안 씀)"""
import sys,json; sys.path[:0]=['../28-0','../26-0','../../Source']; from 짓기 import *; from 마무리도구 import *; from pathlib import Path; import time,collections; T0=time.time(); tk=lambda q:print(f'[{time.time()-T0:.0f}초] {q}',flush=True)
import 공통 as CC
X0,Y0,Z0=700,-40,2560; A=CC.C.load_box(Path(CC.L.AR),X0,1470,Z0,3181,Y0,202); B=Bd(A.copy(),(X0,Y0,Z0)); V=B.V; tk(V.shape); TT=C.tables(); H=V.shape[0]
old,_=rd('_고목지금.npz'); new,_=rd('안_고목숲길.npz'); wd=np.array([n.endswith(('_log','_wood')) for n in io.REG.names]); hh,zz,xx=new.shape; NEW=np.zeros(V.shape,bool); NEW[:hh,:zz,:xx]=(new!=old)&wd[new]; NEW&=wd[V]
nx=lambda i:io.REG.names[int(i)]
opn=(TT['air']|TT['plant'])[V]|Nm(V).isin(['moss_carpet','leaf_litter','vine','oak_leaves','jungle_leaves','spruce_leaves']); soil=~opn&~(TT['fluid']|TT['tree'])[V]; tk('판')
l,n=ND.label(NEW,np.ones((3,3,3))); fix=0; trees=set()
for i,sl in enumerate(ND.find_objects(l),1):
    m=l[sl]==i
    if m.sum()<10: continue
    b=int(np.argmax(m.any((1,2)))); cs=np.argwhere(m[b:b+2]); touch=False
    for y,z,x in np.argwhere(m[:b+3]):
        q=(y+b*0+sl[0].start-1,z+sl[1].start,x+sl[2].start); touch|=bool(soil[q]) or bool(wd[V[q]] and not NEW[q])
    if touch: continue
    for y,z,x in cs:
        a,c,e=int(y+b+sl[0].start),int(z+sl[1].start),int(x+sl[2].start)
        if wd[V[a-1,c,e]]: continue
        k=a-1
        while k>0 and opn[k,c,e] and a-k<=5: k-=1
        if soil[k,c,e] and a-k<=4:
            for y2 in range(k+1,a): V[y2,c,e]=V[a,c,e]; fix+=1
            if nx(V[k,c,e])=='grass_block': V[k,c,e]=B.id('dirt')
            trees.add((e+X0,a+Y0,c+Z0))
tk('밑동'); print('밑동 이은 칸',fix,'나무 밑동 칸',len(trees),sorted(trees))
def g(x,y,z): return nx(V[y-Y0,z-Z0,x-X0])
def cut(x,y,z,want):
    q=g(x,y,z); print('지움' if want in q else '다름',(x,y,z),q); want in q and B.s(x,y,z,'air')
for p in((1393,3,2757),(1394,3,2757),(1416,6,2729),(1431,7,2761),(1432,7,2763)): cut(*p,'petals')
cut(1142,-7,2856,'litter')
bx=(slice(20,70),slice(2725-Z0,2775-Z0),slice(1370-X0,1420-X0)); w=Nm(V[bx]).end(('_leaves','_log','_wood')); lb,k=ND.label(w,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); q0=(3-Y0-20,2749-2725,1395-1370); s=lb[q0[0]-2:q0[0]+3,q0[1]-2:q0[1]+3,q0[2]-2:q0[2]+3]
for i in np.unique(s[s>0]):
    if sz[i]<=4: [cut(int(c+1370),int(a+20+Y0),int(b+2725),'leaves') for a,b,c in np.argwhere(lb==i)]
for p in((1165,3,2943),(825,4,2913)):                                   # 떨어진 가지를 가장 가까운 줄기에 잇기
    c0=np.array([p[1]-Y0,p[2]-Z0,p[0]-X0]); lo=np.maximum(c0-20,0); bx=tuple(slice(int(v),int(v)+41) for v in lo); l3,_n=ND.label(wd[V[bx]],np.ones((3,3,3))); z3=np.bincount(l3.ravel()); a=np.argwhere(l3>0); me=l3[tuple(a[((a+lo-c0)**2).sum(1).argmin()])]; mine=np.argwhere(l3==me)+lo; oth=np.argwhere((l3>0)&(l3!=me)&(z3[l3]>27))+lo
    D=((mine[:,None]-oth[None])**2).sum(2); i,j=np.unravel_index(D.argmin(),D.shape); u,v=mine[i],oth[j]; name=nx(V[tuple(u)]); cnt=0
    for t in np.linspace(0,1,40):
        y,z,x=map(int,np.round(u*(1-t)+v*t))
        if not wd[V[y,z,x]]: assert opn[y,z,x],nx(V[y,z,x]); B.s(x+X0,y+Y0,z+Z0,name,axis='y'); cnt+=1
    print('가지 잇기',len(mine),'칸짜리',(u+[Y0,Z0,X0]).tolist(),(v+[Y0,Z0,X0]).tolist(),name,cnt)
print('두그루 집',[(x,y,g(x,y,2709)) for x in(1416,1417,1418,1419) for y in(-4,-3,-2,-1)])
for x in(1417,1418):
    for y in(-3,-2): B.s(x,y,2709,'air')
OK=('air','short_grass','fern','large_fern','azure_bluet','oxeye_daisy','lily_of_the_valley','moss_carpet','leaf_litter','pink_petals','wildflowers')
def lamp2(x,z,a,b):
    y=int(np.flatnonzero(soil[:60,z-Z0,x-X0])[-1])+Y0; c=[g(x,y+h,z) for h in range(1,5)]+[g(x+a,y+h,z+b) for h in(3,4)]
    if not all(k in OK for k in c): print('등 못 놓음',(x,y,z),c); return
    if g(x,y,z)=='grass_block': B.s(x,y,z,'dirt')
    B.s(x,y+1,z,'stripped_oak_log',axis='y'); [B.s(x,y+h,z,'spruce_fence') for h in(2,3,4)]; B.s(x+a,y+4,z+b,'spruce_fence'); B.s(x+a,y+3,z+b,'lantern',hanging='true'); print('등',(x,y,z))
for q in((1018,2912,0,-1),(1027,2904,-1,0),(1012,2898,1,0),(1030,2894,-1,0),(1012,2886,1,0),(1030,2884,-1,0)): lamp2(*q)
ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch)); ch=V!=A; y,z,x=np.nonzero(ch); u,i=np.unique(np.r_[A[ch],V[ch]],return_inverse=True); k=len(y); np.savez_compressed('합_숲손질.npz',c=np.c_[x+X0,y+Y0,z+Z0].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); tk('끝'); print('바뀐 칸',k,collections.Counter(NM[V[ch]].tolist()).most_common(12))
