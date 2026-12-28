import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(1310,1490,2670,2820,-30,64); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_숲동선']); n=names(N); nv=names(V)
topmap(V,O,'_검토A_8위전.png',scale=6,grid=20); topmap(N,O,'_검토A_8위후.png',scale=6,grid=20)
kk=np.array(io.REG.keys+['?'])
w=n=='water'; l,k=ND.label(w,np.ones((3,3,3))); z=ND.sum(w,l,range(1,k+1)); 
for i in np.argsort(-z)[:8]:
    s=ND.find_objects(l)[i]; print('물 덩이',int(z[i]),'x',s[2].start+O[0],s[2].stop-1+O[0],'y',s[0].start+O[1],s[0].stop-1+O[1],'z',s[1].start+O[2],s[1].stop-1+O[2])
import collections; ch=V!=N; print('새 물 상태',collections.Counter(kk[N[w&ch]].tolist()))
def look(x,y,z,r=1):
    for yy in range(y+1,y-2,-1): print(yy,[[(nv[yy-O[1],zz-O[2],xx-O[0]]+'>' if nv[yy-O[1],zz-O[2],xx-O[0]]!=n[yy-O[1],zz-O[2],xx-O[0]] else '')+kk[N[yy-O[1],zz-O[2],xx-O[0]]].replace('minecraft:','')[:22] for xx in range(x-r,x+r+1)] for zz in range(z-r,z+r+1)])
print('샘1'); look(1438,-14,2741); print('샘2'); look(1432,-12,2736)
air=TT['air'][N]; pl=TT['plant'][N]&~TT['fluid'][N]; so=np.array(['level=0' in k for k in io.REG.keys]+[False])[N]&w
q=np.zeros_like(w); 
for ax,s in((0,1),(1,1),(1,-1),(2,1),(2,-1)): q|=np.roll(air|pl,s,ax)
g=np.argwhere(so&q); print('샐 원천',len(g),[P(O,p) for p in g])
f=np.argwhere(w&~so&q); print('흐름 칸 옆 빔',len(f),'x',f[:,2].min()+O[0],f[:,2].max()+O[0],'y',f[:,0].min()+O[1],f[:,0].max()+O[1],'z',f[:,1].min()+O[2],f[:,1].max()+O[2])
for p in [(1418,-5,2736),(1416,-5,2735),(1414,-5,2737),(1395,-8,2743)]: print('뜬',p); look(*p)
