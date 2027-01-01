from 읽기 import *
from scipy import ndimage as ND
from collections import Counter
p=P('1'); s=np.s_[:,2680-p.O[2]:2790-p.O[2],3320-p.O[0]:3380-p.O[0]]; N=p.N[s]; w=p.T(WT)[N]; fl=p.T(lambda n,q:n=='water' and q.get('level')!='0')[N]; l,n=ND.label(w); q=np.bincount(l.ravel()); q[0]=0
for i in np.argsort(-q)[:4]:
    e=np.argwhere(l==i); print(int(q[i]),'Y',e[:,0].min()+p.O[1],e[:,0].max()+p.O[1],'x',e[:,2].min()+3320,e[:,2].max()+3320,'z',e[:,1].min()+2680,e[:,1].max()+2680)
pas=p.T(lambda n,q:n in AIR or PL(n) or WT(n,q)); 
for k in KEYS:
    p=P(k); N=p.N; w=p.T(WT); fl=p.T(lambda n,q:n=='water' and q.get('level')!='0'); src=w&~fl; pas=p.T(lambda n,q:n in AIR or PL(n)) ; ch=ND.binary_dilation(p.N!=p.V)
    f=fl[N]&ch; b=np.zeros_like(f); b[1:]=f[1:]&~w[N][:-1]; print(k,'흐르는 물 밑이 물이 아님',int(b.sum()),[(p.xyz([a])[0],p.nm[N[a[0]-1,a[1],a[2]]]) for a in np.argwhere(b)[:5]])
    lv1=p.T(lambda n,q:n=='water' and q.get('level')=='1')[N]&ch; sd=np.zeros_like(lv1); S_=src[N]
    for ax,d in((1,1),(1,-1),(2,1),(2,-1)): sd|=np.roll(S_,d,ax)
    print('   어귀(level1) 곁에 샘물 없음',int((lv1&~sd).sum()))
    fall=p.T(lambda n,q:n=='water' and q.get('level')=='8')[N]&ch; up=np.zeros_like(fall); up[:-1]=w[N][1:]; print('   떨어지는 물 위가 물 아님(공중에서 시작)',int((fall&~up).sum()),p.xyz(np.argwhere(fall&~up))[:4])
