from 도구 import *; b=(1315,1460,2680,2810,-40,60); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O)
for x in(1325,1326):
    for z in range(2734,2742):
        for y in range(15,21):
            if B.g(x,y,z)=='air' and any(B.g(x+k,yy,z)=='water' or True for k in(1,) for yy in(19,)): B.s(x,y,z,['stone','andesite','stone','tuff'][(x*3+y*5+z*7)%4])
for x,y,z in((1416,-5,2735),(1414,-5,2737),(1418,-5,2736),(1418,-4,2736)): print(B.g(x,y,z)); B.s(x,y,z,'air')
V=B.V; ch=V!=A; print('바뀜',int(ch.sum())); n=names(V); w=n=='water'; a=(TT['air']|TT['plant'])[V]
# 원천 물의 옆이 트인 칸 (새 물길 둘레)
src=np.array([str(io.REG.props[int(i)].get('level','')) for i in np.unique(V)]); u=np.unique(V); s0=np.isin(V,u[(src=='0')&(np.array([io.REG.names[int(i)] for i in u])=='water')])
o=[]; 
for d,(dz,dx) in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
    q=np.zeros_like(a); q[:,1:-1,1:-1]=a[:,1+dz:V.shape[1]-1+dz,1+dx:V.shape[2]-1+dx]; o+=[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in np.argwhere(s0&q)]
print('옆이 트인 원천',len(set(o)),sorted(set(o))[:40])
lst('합_고침_숲물',A,V,O)
