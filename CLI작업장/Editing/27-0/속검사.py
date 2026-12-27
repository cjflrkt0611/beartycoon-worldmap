"""새 구조 검사: 걸음·밝기·받침·블록 엔티티·못 빠지는 곳. 속검사.py [npz 이름]"""
import sys; sys.path.insert(0,'../26-0'); from 걸음 import *
import collections
ED2=Path(__file__).resolve().parent; f=sys.argv[1] if len(sys.argv)>1 else '새_피라미드안'; d=np.load(ED2/f'{f}.npz'); V=ids(d['keys'])[d['v']]; a0=np.load(ED2/'지금2_피라미드.npz'); A=ids(a0['keys'])[a0['v']]; H,K=feet(V); NM=np.array(io.REG.names+['?']); N=NM[V]; T=C.tables()
rel=lambda s:(int(s[2]-170),int(s[0]-64),int(s[1]-170))
def near(x,y,z,r=2):
    q=[(abs(a)+abs(c)+abs(e),(y+64+e,z+170+a,x+170+c)) for a in range(-r,r+1) for c in range(-r,r+1) for e in (-1,0,1) if H[y+64+e,z+170+a,x+170+c]>=0]; return min(q)[1] if q else None
S0=near(0,3,130); D,_=dist(H,K,[S0])
PT={'수호자의 전당':(0,3,60),'빛의 우물':(0,3,14),'서 전당':(-50,3,0),'성소':(0,3,-60),'동 전당':(50,3,0),'동 어귀':(83,3,16),'서 어귀':(-83,3,16),'북 어귀':(24,3,-82),'발코니 남':(0,23,24),'항아리 방':(-33,23,33),'곡식 방':(33,23,33),'왕비의 관':(-33,23,-32),'공물 방':(33,23,-33),'서 대회랑':(-35,23,-22),'동 대회랑':(35,23,-22),'왕의 방':(0,63,12),'제단 앞':(-1,63,-7),'숨은 계단 어귀':(-12,63,-18),'별의 방':(-5,83,5)}
print({k:(lambda s:None if s is None else D.get(s))(near(*p)) for k,p in PT.items()})
ab=lambda a,c:dist(H,K,[near(*PT[a])])[0].get(near(*PT[c])); print('서 전당',ab('서 전당','서 어귀'),'동 전당',ab('동 전당','동 어귀'),'서어귀→발코니',ab('서 어귀','발코니 남'),'발코니→왕의 방',ab('발코니 남','왕의 방'),'왕의 방→별의 방',ab('왕의 방','별의 방'))
# 되돌아 나올 수 없는 곳: 닿는 칸에서 시작으로 못 가는 칸(사다리·물 뺌)
rev=collections.defaultdict(list); inn=[c for c in D if c[0]-64>=-12 and max(abs(c[1]-170),abs(c[2]-170))<=100]
print('닿는 칸',len(D),'안쪽',len(inn))
# 밝기
EM={'lantern':15,'soul_lantern':10,'ochre_froglight':15,'pearlescent_froglight':15,'verdant_froglight':15,'sea_lantern':15,'campfire':15,'soul_campfire':10,'glowstone':15,'shroomlight':15,'torch':14,'wall_torch':14,'soul_torch':10,'amethyst_cluster':5}
sl=np.s_[50:160,68:273,68:273]; v=V[sl]; n=N[sl]; opq=np.zeros(len(NM),bool); 
for i,a in enumerate(io.REG.names):
    opq[i]=not(T['air'][i] or T['plant'][i] or T['fluid'][i] or a.endswith(('_slab','_stairs','_wall','_fence','_bars','_chain','lantern','candle','campfire','_pot','ladder','cluster','chest','cobweb','glass','_pane','_door','leaves','skull','_carpet')) and a!='sea_lantern')
O=opq[v]; Lg=np.zeros(v.shape,np.int8)
for k,e in EM.items(): Lg[n==k]=e
cn=n=='candle'; prop=[io.REG.props[i] for i in range(len(io.REG.names))]
for p in np.argwhere(cn): Lg[tuple(p)]=3*int(prop[v[tuple(p)]]['candles'])
for l in range(15,1,-1):
    m=Lg==l; g=np.zeros_like(m)
    for ax in range(3):
        for s_ in(1,-1): q=np.roll(m,s_,ax); g|=q
    g&=~O&(Lg<l-1); Lg[g]=l-1
dk=[c for c in inn if c[0]-50<110 and all(0<=c[i]-68<205 for i in(1,2)) and Lg[c[0]-49,c[1]-68,c[2]-68]==0]; print('빛 0인 닿는 칸',len(dk),collections.Counter((rel(c)[0]//12*12,rel(c)[1],rel(c)[2]//12*12) for c in dk).most_common(16)); dk=[c for c in dk if max(abs(rel(c)[0]),abs(rel(c)[2]))<88]; print('건물 안',len(dk),collections.Counter((rel(c)[0]//8*8,rel(c)[1],rel(c)[2]//8*8) for c in dk).most_common(40))
import json; json.dump([rel(c) for c in dk],open(ED2/'_어두운칸.json','w'))
# 받침 없는 것
ch=V!=A; bad=[]
for y,z,x in np.argwhere(ch&np.isin(N,['lantern','soul_lantern','iron_chain'])):
    if N[y,z,x]!='iron_chain' and io.REG.props[V[y,z,x]].get('hanging')=='false':
        if not opq[V[y-1,z,x]]: bad.append((N[y,z,x],)+rel((y,z,x)))
        continue
    if N[y+1,z,x]!='iron_chain' and not opq[V[y+1,z,x]] and not N[y+1,z,x].endswith(('slab','stairs')): bad.append((N[y,z,x],)+rel((y,z,x)))
for y,z,x in np.argwhere(ch&np.isin(N,['candle','decorated_pot','campfire','soul_campfire','amethyst_cluster'])):
    if not opq[V[y-1,z,x]] and N[y-1,z,x]!='smooth_sandstone_slab': bad.append((N[y,z,x],)+rel((y,z,x)))
print('받침 없음',len(bad),bad[:8])
be=ch&np.isin(N,['campfire','soul_campfire','decorated_pot','chest']); print('블록 엔티티 필요',collections.Counter(N[be].tolist()))
W=T['fluid'][V]&ch; w=np.argwhere(W); lk=[rel(p) for p in w for a,b,c in((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)) if T['air'][V[p[0]+a,p[1]+b,p[2]+c]]]; print('새는 물',len(lk))
s0=ndi.label(~T['air'][V])[0]; c=np.bincount(s0.ravel()); c[0]=0; big=c.argmax(); fl=(s0!=big)&(s0>0)&ch; print('떠 있는 덩어리 칸',int(fl.sum()),[ (N[tuple(p)],)+rel(p) for p in np.argwhere(fl)[:6]])
