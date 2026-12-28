from 도구 import *
k=sys.argv[1]
if k=='1': b=(4190,4420,1890,2060,-60,150); E=[('① 멀리 서쪽에서',(4240,20,1975),(4316,0,1974),75),('① 가까이',(4295,2,1974),(4318,-4,1974),85),('① 북서에서',(4280,12,1940),(4316,-4,1974),75),('① 남서에서',(4280,12,2010),(4316,-4,1974),75)]
else: b=(5270,5480,2160,2340,-60,150); E=[('② 멀리 남서',(5300,25,2310),(5346,2,2252),75),('② 가까이',(5335,4,2272),(5346,1,2252),85),('② 남쪽',(5350,20,2310),(5346,2,2252),75),('② 서쪽',(5300,14,2250),(5346,2,2252),75)]
V=rdw(*b); O=(b[0],b[4],b[2]); g=hmap(V,O); w=np.char.startswith(names(V),'water').any(0)
topmap(np.where(np.char.endswith(names(V),'_leaves'),AIR,V),O,f'_입구{k}위.png',6,20)
e2=[]
for t,e,l,f in E:
    gy=g[int(e[2])-O[2],int(e[0])-O[0]]; e2.append((t+f' y{gy}',(e[0],max(e[1],gy+2.7),e[2]),l,f))
eyes(V,O,e2,f'_입구{k}.png')
cx,cz=(4316,1974) if k=='1' else (5346,2252)
print('   ',' '.join(f'{x:>4}' for x in range(cx-60,cx+31,6)))
for z in range(cz-42,cz+61,6): print(z,' '.join((f'{int(g[z-O[2],x-O[0]]):>4}' if not w[z-O[2],x-O[0]] else f'~{int(g[z-O[2],x-O[0]]):>3}') if 0<=z-O[2]<g.shape[0] and 0<=x-O[0]<g.shape[1] else '   .' for x in range(cx-60,cx+31,6)))
