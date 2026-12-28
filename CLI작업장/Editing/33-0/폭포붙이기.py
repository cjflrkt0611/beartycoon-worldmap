"""숲마을 새 폭포를 절벽에 붙임: 깎은 자리를 전 돌로 되살리되, 물줄기 앞만 V꼴 틈으로 남김"""
from 도구 import *; b=(1300,1360,2710,2765,-30,70); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; T=TT
d=np.load('합_숲동선.npz',allow_pickle=True); K=np.asarray(ids(d['keys'])); c=d['c']; q=(c[:,0]>=1318)&(c[:,0]<=1338)&(c[:,2]>=2722)&(c[:,2]<=2754)&(c[:,1]>=-9)
c=c[q]; bf=K[d['b']][q]; rn=np.random.default_rng(8); n1=ND.gaussian_filter(rn.normal(0,1,V.shape),1.6); n1/=n1.std(); back=0
WZ=(2736,2739)                                    # 물줄기 z
for (x,y,z),i in zip(c.tolist(),bf.tolist()):
    k=(y-O[1],z-O[2],x-O[0])
    if not(T['air']|T['plant'])[V[k]] or T['air'][i] or T['fluid'][i] or T['plant'][i]: continue
    if nx(i) in('dirt','grass_block') and y<-4: continue
    dz=max(WZ[0]-z,z-WZ[1],0); front=x-1332                     # 물줄기에서 옆으로 얼마, 물 앞으로 얼마
    open_=front>0 and dz<=1.2+.75*front+n1[k]*.8 or front<=0 and False
    if y<-6 and x>=1332: continue                               # 못 둘레는 그대로
    if not open_: V[k]=i; back+=1
print('되살린 돌',back)
# 물 꼭대기: 바위 틈에서 나오게 (뒤와 위를 덮음)
rk=lambda x,y,z:['stone','andesite','stone','tuff'][int(abs(n1[y-O[1],z-O[2],x-O[0]])*3)%4]
for x in range(1322,1333):
    for z in range(2733,2743):
        dz=max(WZ[0]-z,z-WZ[1],0)
        for y in range(15,25):
            k=(y-O[1],z-O[2],x-O[0])
            if not(T['air']|T['plant'])[V[k]]: continue
            roof=22+ (1 if 2736<=z<=2738 else 0)-(1 if x>1329 else 0)-dz+n1[k]*.7-max(0,x-1329)*.9
            if x<=1326 and y<=roof or dz>0 and y<=roof-1 or dz==0 and x<=1330 and 21<=y<=roof: B.s(x,y,z,rk(x,y,z))
ch=V!=A; print('이음',connect(V,ch)); s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; fl=s26&(lb!=sz.argmax())&ch; print('뜬 칸',int(fl.sum())); V[fl]=AIR
a=(T['air']|T['plant'])[V]; u=np.unique(V); s0=np.isin(V,[i for i in u if io.REG.names[int(i)]=='water' and str(io.REG.props[int(i)].get('level'))=='0']); o=set()
for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
    r=np.zeros_like(a); r[:,1:-1,1:-1]=a[:,1+dz:V.shape[1]-1+dz,1+dx:V.shape[2]-1+dx]; o|={(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in np.argwhere(s0&r)}
print('옆이 트인 원천',sorted(p for p in o if p[0]<1345)); print('물 바뀜',int((T['fluid'][A]&(V!=A)).sum()),'나무',int((T['tree'][A]&(V!=A)).sum())); lst('합_고침_폭포',A,V,O)
E_=[('마을 쪽에서',(1354,-3,2741),(1330,8,2738),75),('옆에서',(1346,2,2726),(1330,8,2738),75),('위에서',(1344,34,2748),(1329,12,2738),70),('못 앞',(1343,-5,2734),(1331,12,2738),80)]
eyes(V,O,E_,'_폭포붙임.png')
