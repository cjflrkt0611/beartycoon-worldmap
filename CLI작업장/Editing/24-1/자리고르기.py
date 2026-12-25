"""서른다섯 사당의 자리 후보: 사당마다 어울리는 지역 상자 안에서, 지은 것과 멀고(빈 땅) 평평하고 마른 곳, 사당끼리 가장 멀리(담금질). 읽기만. → %TEMP%/rev42/자리.json"""
import os,json,numpy as np
z=np.load(os.environ['TEMP']+'/rev42/빈땅.npz',allow_pickle=True); d,r,wd,tr=z['d'],z['r'],z['wd'],z['tr']; H={}
# 사당: (상자 x0,x1,z0,z1 목록, 지은 것까지 바라는 거리, 나무 허용)
B={3:([(600,1500,160,480)],130,.03),4:([(560,1250,1500,1960)],120,.03),31:([(300,900,600,1300)],120,.03),34:([(1450,1950,1150,1850)],130,.03),
11:([(3520,3900,700,1250)],100,.03),12:([(4100,4500,450,900),(4550,5000,500,800)],100,.03),35:([(3950,4450,1180,1480)],130,.03),
8:([(4120,4400,1550,2250)],90,.04),30:([(4600,5500,2400,2620)],130,.03),
5:([(5350,5700,3000,3350)],90,.03),6:([(4550,4800,3250,3500),(4500,4760,3700,3950),(4500,4900,2950,3150)],90,.03),7:([(4900,5500,3850,4150)],90,.03),24:([(4180,4500,3000,3700)],110,.03),29:([(5600,5850,3400,4000)],110,.03),
10:([(2900,3480,700,930)],110,.03),23:([(3470,3640,1250,1950)],90,.06),
28:([(2820,3480,1980,2300)],90,.03),27:([(3480,3880,1980,2500)],130,.03),33:([(1700,2260,2080,2600)],110,.03),26:([(2080,2420,2800,3150)],100,.04),
25:([(3680,3960,3450,3800)],130,.03),18:([(2150,2700,3650,3950)],100,.04),32:([(650,1350,3520,3800)],100,.06),19:([(2230,2480,4100,4700)],120,.04),20:([(1750,2200,4950,5200)],130,.05),
9:([(2880,3260,4240,4640)],40,.12),22:([(3520,3960,4180,4620)],40,.12),13:([(2880,3360,4880,5300)],40,.12),14:([(3620,4060,4900,5260)],40,.12)}
OK={3:'pale',4:'pale',31:'pale',34:'pale',35:'snowy',24:'badlands desert',5:'badlands desert',7:'badlands desert',29:'badlands desert',6:'desert',23:'russet maple amber olive',33:'plains meadow forest'}; bn=[str(q).split(':')[-1] for q in z['bn']]; bio=z['bio']
FX={1:(3231,3332),2:(2963,2568),15:(982,2069),16:(684,3124),17:(1174,2701),21:(2477,1953)}; rng=np.random.default_rng(3); C={}
for k,(bs,D,T) in B.items():
    m=np.zeros(d.shape,bool)
    for x0,x1,z0,z1 in bs: m[z0//4:z1//4,x0//4:x1//4]=True
    if k in OK: m&=np.isin(bio,[i for i,n in enumerate(bn) if any(w in n for w in OK[k].split())])
    for q in (1,.8,.6,.45,.3):
        g=m&(d>=D*q)&(r<=(7 if q>.7 else 10))&(wd>=24)&(tr<=T)
        if g.sum()>=12: break
    P=np.argwhere(g); C[k]=np.c_[P[:,1]*4+2,P[:,0]*4+2,np.minimum(d[g],220)]; H[k]=q; 
    if len(P)==0: print('없음',k)
K=[k for k in C if len(C[k])]
def cost(S): 
    A=np.array([S[k][:2] for k in S]+list(FX.values()),float); D=np.hypot(*(A[:,None]-A[None]).transpose(2,0,1)); np.fill_diagonal(D,1e9); n=D.min(1)
    return (np.clip(620-n,0,None)**2).sum()/900-sum(S[k][2] for k in S)*.25
best=None
for t in range(4):
    S={k:C[k][rng.integers(len(C[k]))] for k in K}; c=cost(S); T=80
    for i in range(16000):
        k=K[rng.integers(len(K))]; o=S[k]; S[k]=C[k][rng.integers(len(C[k]))]; n=cost(S)
        if n<c or rng.random()<np.exp((c-n)/T): c=n
        else: S[k]=o
        T=max(T*.9994,.05)
    if best is None or c<best[0]: best=(c,dict(S))
    print(t,round(c))
S=best[1]; A={**{k:tuple(int(v) for v in S[k][:2]) for k in S},**FX}
for k in sorted(A): n=min((np.hypot(A[k][0]-A[q][0],A[k][1]-A[q][1]),q) for q in A if q!=k); x,zz=A[k]; print(k,x,zz,'지은것',round(d[zz//4,x//4]),'가까운',round(n[0]),n[1],'후보',len(C.get(k,[])),'완화',H.get(k))
json.dump(A,open(os.environ['TEMP']+'/rev42/자리.json','w'))
