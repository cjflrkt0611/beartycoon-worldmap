import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(1310,1490,2670,2820,-30,64); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_숲동선']); n=names(N); nv=names(V); kk=np.array(io.REG.keys+['?']); ch=V!=N
w=n=='water'; so=np.array(['level=0' in k for k in io.REG.keys]+[False])[N]&w; air=TT['air'][N]|(TT['plant'][N]&~TT['fluid'][N]); near=ND.binary_dilation(ch,np.ones((3,3,3)))
bad=[]
for y,z,x in np.argwhere(so&near):
    if not(1<y<N.shape[0]-1 and 0<z<N.shape[1]-1 and 0<x<N.shape[2]-1): continue
    if air[y-1,z,x]: bad.append((P(O,(y,z,x)),'아래 빔'))
    for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
        if air[y,z+dz,x+dx] and not w[y-1,z+dz,x+dx]: bad.append((P(O,(y,z,x)),'옆 빔, 그 아래는',str(n[y-1,z+dz,x+dx])))
print('물줄기 밖으로 샐 원천',len(bad)); [print('  ',q) for q in bad[:25]]
# 폭포 단면
for y in (20,19,18,5,-6,-7,-8,-9):
    print(y,[''.join({'water':'~','air':'.'}.get(n[y-O[1],z-O[2],x-O[0]],'#') for x in range(1322,1340)) for z in range(2733,2743)])
s0=nv=='oak_fence'; q=(n=='oak_fence')&near; print('울타리 자리',[(P(O,p),bool(TT['air'][N[p[0]-1,p[1],p[2]]]),str(n[p[0]+1,p[1],p[2]])) for p in np.argwhere(q)][:20])
for (x,z) in ((1418,2736),(1416,2735),(1414,2737)):
    print((x,z),'전',[str(nv[y-O[1],z-O[2],x-O[0]]) for y in range(-9,0)],'후',[str(n[y-O[1],z-O[2],x-O[0]]) for y in range(-9,0)])
# 강 폭·깊이, 흐름 높이
W=(w&(np.arange(b[4],b[5])<0)[:,None,None]).any(0); h=np.where(W,(N.shape[0]-1-np.argmax((w&(np.arange(b[4],b[5])<0)[:,None,None])[::-1],0))+O[1],0)
for x in range(1326,1446,8):
    c=np.nonzero(W[:,x-O[0]]&(np.arange(b[2],b[3])>2725)&(np.arange(b[2],b[3])<2756))[0]; print('x',x,'강 폭',len(c),'z',(c.min()+O[2],c.max()+O[2]) if len(c) else '','물낯',sorted(set(h[c,x-O[0]].tolist())))
