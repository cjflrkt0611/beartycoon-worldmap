"""속 방 변경, 안팎 뚫림, 밤빛"""
from g2_그래프 import *
V=full(); O=full('겉_지금'); nm=io.REG.names; NM=np.array(nm+['?']); T=C.tables(); a1=T['air'][V]|T['plant'][V]; a0=T['air'][O]|T['plant'][O]; ch=V!=O; N=NM[V]; pr=io.REG.props
gz,gx=np.mgrid[-250:251,-250:251]; MM=np.maximum(abs(gx),abs(gz)); Wp=lambda p:(int(p[2])-250,int(p[0])-64,int(p[1])-250)
# 속 공기 = 남문 안(0,4,60)에서 이어지고 w<=97 인 빈 칸
def inside(a):
    b=a.copy()
    for y in range(-64,160): b[y+64]&=(MM<=(97 if y<26 else min(97,max(0,124-y))))
    lab,_=ndi.label(b); return lab==lab[4+64,250+60,250], lab
i0,l0=inside(a0); i1,l1=inside(a1); print('속 빈칸 전',i0.sum(),'후',i1.sum(),'다른 칸',(i0!=i1).sum()); q=np.argwhere(i0!=i1); print([Wp(p) for p in q[:10]],q.min(0)-[64,250,250] if len(q) else '',q.max(0)-[64,250,250] if len(q) else '')
# 옛 속(겉에서 3칸 넘게 안쪽)의 바뀐 칸
dep=np.zeros(V.shape,bool)
for y in range(-64,160): dep[y+64]=MM<=(96 if y<26 else min(96,124-y)-4)
q=ch&dep; print('겉에서 4칸 넘게 안쪽의 바뀐 칸',q.sum()); 
z=np.argwhere(q); 
if len(z): print('  y',sorted(Counter((z[:,0]-64).tolist()).items())); print('  예',[(Wp(p),NM[O[tuple(p)]],N[tuple(p)]) for p in z[:8]])
near=ndi.binary_dilation(i0,np.ones((3,3,3)))&ch; print('속 빈칸에 닿은 바뀐 칸',near.sum(),fold:=Counter((int(p[0])-64) for p in np.argwhere(near)).most_common(10)); print([ (Wp(p),NM[O[tuple(p)]],N[tuple(p)]) for p in np.argwhere(near)[:10]])
# 안팎 뚫림: 속 공기에서 문 말고 밖으로 새는지 (반블록·계단도 통과로 봄)
semi=a1|np.char.endswith(N,'_stairs')|np.char.endswith(N,'_slab'); inn=i1.copy(); d=ndi.binary_dilation(inn)&semi&~inn
for p in np.argwhere(d)[:400]:
    pass
L=[Wp(p) for p in np.argwhere(d)]; print('속 경계에서 열린 칸',len(L),Counter((max(abs(x),abs(z))) for x,y,z in L).most_common(8)); print([l for l in L if not(abs(l[0])<=6 and l[2]>90)][:12])
# 밤빛
EM={'lantern':15,'ochre_froglight':15,'pearlescent_froglight':15,'campfire':15,'soul_lantern':10,'soul_campfire':10,'end_rod':14,'amethyst_cluster':5}
J=np.s_[44:204,80:421,80:421]; v=V[J]; n=N[J]; E=np.zeros(v.shape,np.int8)
for k,e in EM.items(): E[n==k]=e
for i in np.unique(v[n=='candle']): E[v==i]=3*int(pr[i].get('candles',1)) if pr[i].get('lit')=='true' else 0
nonop=a1[J]|np.isin(n,['water','lily_pad','iron_chain','lantern','soul_lantern','end_rod','white_stained_glass','jungle_leaves','candle','campfire','soul_campfire'])
top=np.char.endswith(n,'_stairs')|np.char.endswith(n,'_slab')   # 빛은 계단·반블록 속으로는 들어가되 (어림) 통과 허용
def flood(op):
    L=E.copy()
    for _ in range(15):
        m=L.copy()
        for ax in range(3):
            s1=[slice(None)]*3; s2=[slice(None)]*3; s1[ax]=slice(1,None); s2[ax]=slice(None,-1); s1,s2=tuple(s1),tuple(s2); m[s1]=np.maximum(m[s1],L[s2]-1); m[s2]=np.maximum(m[s2],L[s1]-1)
        L=np.where(op|(E>0),np.maximum(m,E),0)
    return L
L1=flood(nonop)          # 엄격: 계단·반블록은 막음
g=G(crop(V)); m=np.load(H_/'_걸음.npz'); a=g.P; idx=np.nonzero(m['J'])[0]; P=a[idx]; Y=P[:,0]+Y0; X=P[:,2]-R; Z=P[:,1]-R; mm=np.maximum(abs(X),abs(Z)); ok=(mm<=165)
lv=np.where(ok,L1[np.clip(Y+1+20,0,159),np.clip(Z+170,0,340),np.clip(X+170,0,340)],99)
for t,sel in(('앞 계단·바깥 모래(w137~160,Y<3)',(Y<3)&(mm>=137)&(mm<=160)),('주랑 Y3',(Y==3)&(mm>=99)&(mm<=136)),('탑 계단',(Y>3)&(Y<25)&(mm>=126)&(mm<=136)&(np.minimum(abs(X),abs(Z))<=20)),('넓은 단 Y25~26',(Y>=25)&(Y<=26)&(mm>=101)&(mm<=136)),('소벽 위 Y32~33',(Y==32)),('큰 계단(u<=8)',(Y>25)&(Y<75)&(np.minimum(abs(X),abs(Z))<=8)&(mm>=60)),('비탈 아래',(Y>32)&(Y<=47)),('Y54 단',Y==54),('Y75 단·사당',(Y==75)),('좁은 계단·윗비탈',(Y>75)&(Y<102)),('꼭대기 Y102~104',(Y>=102)&(Y<=104))):
    k=sel&ok; print(t,'설 자리',int(k.sum()),'빛0',int((lv[k]==0).sum()),f'{(lv[k]==0).mean()*100:.1f}%' if k.any() else '', '예',[(int(X[j]),int(Y[j]),int(Z[j])) for j in np.nonzero(k&(lv==0))[0][:5]])
print('--- 계단·반블록·잎·물 뺀 꽉 찬 바닥(몹이 날 수 있음) 빛0, 걸음 상관없이 전부')
Pa=g.P; Y=Pa[:,0]+Y0; X=Pa[:,2]-R; Z=Pa[:,1]-R; mm=np.maximum(abs(X),abs(Z)); mi=np.minimum(abs(X),abs(Z)); ok=mm<=160; nn=N[Y+64,Z+250,X+250]; fullb=~(np.char.endswith(nn,'_stairs')|np.char.endswith(nn,'_slab')|np.isin(nn,['jungle_leaves','water','lily_pad'])); lv=np.where(ok,L1[np.clip(Y+21,0,159),np.clip(Z+170,0,340),np.clip(X+170,0,340)],99)
sky=(mm>=99)|(Y>=26)
for t,s in (('앞 계단 띠 w137~153 Y-12~2',(mm>=137)&(mm<=153)&(Y>=-12)&(Y<3)),('Y3~5 (주랑·곰 받침)',(Y>=3)&(Y<=5)&(mm>=99)&(mm<=153)),('Y6~24 (곰·탑 턱)',(Y>5)&(Y<25)&(mm>=99)),('Y25~26',(Y>=25)&(Y<=26)&(mm>=100)),('Y27~53',(Y>26)&(Y<54)),('Y54~101',(Y>53)&(Y<102)&(mm>30)),('Y102~',(Y>=102))):
    k=s&fullb&ok&(lv==0); c=Counter((int(a),int(b),int(d)) for a,b,d in zip(Y[k],mm[k],mi[k])); print(t,'빛0',int(k.sum()),'/',int((s&fullb&ok).sum()),c.most_common(10))
