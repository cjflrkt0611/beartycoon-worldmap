import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(1660,1940,4670,4970,-28,130); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_학원땅_가']); h=hmap(N,O)
E=[('동쪽',(1932,None,4820),(1810,25,4815),75),('북동',(1925,None,4690),(1810,25,4800),75),('남쪽',(1790,None,4962),(1790,25,4840),75),('북쪽',(1840,None,4678),(1805,25,4780),80)]
E=[(t,(e[0],int(h[e[2]-O[2],e[0]-O[0]])+4,e[2]),l,f) for t,e,l,f in E]
eyes(V,O,[('전 '+e[0],)+e[1:] for e in E],'_검토A_6전.png'); eyes(N,O,[('후 '+e[0],)+e[1:] for e in E],'_검토A_6후.png')
topmap(N,O,'_검토A_6위.png',scale=3,grid=40)
E=[('서쪽',(1668,None,4800),(1780,20,4800),75),('남서',(1680,None,4945),(1770,20,4850),75),('밑동 동',(1905,None,4800),(1860,10,4800),85),('밑동 남',(1780,None,4935),(1785,8,4890),85)]
E=[(t,(e[0],int(h[e[2]-O[2],e[0]-O[0]])+4,e[2]),l,f) for t,e,l,f in E]; eyes(N,O,E,'_검토A_6후2.png')
# 곧은 판 찾기: 바뀐 바위 겉에서 같은 x(또는 z) 면이 넓게 이어진 것
so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[N]; ch=(V!=N); air=~so
for ax,nm_ in((2,'x'),(1,'z')):
    for sgn in(1,-1):
        f=so&ch&np.roll(air,-sgn,ax); best=[]
        for i in range(2,f.shape[ax]-2):
            P2=np.take(f,i,ax); o=ND.binary_opening(P2,np.ones((8,8)))
            if o.any(): l,k=ND.label(o); s=np.bincount(l.ravel())[1:]; j=int(s.argmax()); q=np.argwhere(l==j+1); best.append((int(s.max()),nm_,i+(O[0] if ax==2 else O[2]),'y',int(q[:,0].min()+O[1]),int(q[:,0].max()+O[1]),'가로',int(q[:,1].min()+(O[2] if ax==2 else O[0])),int(q[:,1].max()+(O[2] if ax==2 else O[0]))))
        best.sort(reverse=True); print('곧은 면(8×8 이상)',nm_,sgn,len(best),best[:4])
f=so&ch&np.roll(air,-1,0); 
fl=[(int(ND.binary_opening(f[y],np.ones((9,9))).sum()),y+O[1]) for y in range(2,f.shape[0]-2)]; fl=[q for q in fl if q[0]]; print('넓은 평평한 윗면(9×9 이상)',sorted(fl,reverse=True)[:6])
