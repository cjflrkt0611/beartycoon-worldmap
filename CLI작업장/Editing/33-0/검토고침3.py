from 도구 import *
b=(1405,1450,2720,2755,-25,20); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); print(B.g(1417,-3,2735),[B.g(*p) for p in((1433,-12,2736),(1434,-12,2737),(1437,-14,2741))],[B.g(x,y-1,z) for x,y,z in((1433,-12,2736),(1434,-12,2737),(1437,-14,2741))])
B.s(1417,-3,2735,'air'); [B.s(*p,'mossy_cobblestone') for p in((1433,-12,2736),(1434,-12,2737),(1437,-14,2741))]
V=B.V; s=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,k=ND.label(s,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; print('작은 덩이',[(int(v),[int(q) for q in (np.argwhere(lb==i)[0][::-1]+[O[0],O[2],O[1]])]) for i,v in enumerate(sz) if 0<v<30])
lst('합_고침3_숲',A,V,O)
b=(4310,4345,1960,1995,-15,20); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); c=0
for x in range(4326,4329):
    for y in range(-6,-2):
        if B.g(x,y,1977)=='glow_lichen': B.s(x,y,1977,'air'); c+=1
print('이끼',c); lst('합_고침3_굴',A,B.V,O)
