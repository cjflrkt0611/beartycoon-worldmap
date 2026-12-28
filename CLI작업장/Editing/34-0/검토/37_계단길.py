"""가운데 고원 남서 파인 길: 계단 줄, 바닥 높이, 어디로 이어지는지"""
from 공통검 import *
b=(4770,4960,1890,2060,-30,215); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); V[n=='cave_air']=AIR
S=np.char.endswith(n.astype(str),'_stairs')|np.char.endswith(n.astype(str),'_slab')
l,k=ND.label(ND.binary_dilation(S,np.ones((3,3,3)),iterations=2)); l*=S
print('계단·반블록 덩이'); 
for i,s in enumerate(ND.find_objects(l),1):
    q=l[s]==i; m=int(q.sum())
    if m>=5: print(m,collections.Counter(n[s][q].tolist()).most_common(3),'x',s[2].start+O[0],s[2].stop-1+O[0],'y',s[0].start+O[1],s[0].stop-1+O[1],'z',s[1].start+O[2],s[1].stop-1+O[2])
g=hmap(V,O); 
print('길 가운데를 따라 (x,z,땅높이,블록), 왼벽·오른벽 높이')
for t in np.linspace(0,1,24):
    x=4822+t*(4896-4822); z=2006+t*(1955-2006); nx,nz=-.567,-.823
    y=int(g[int(round(z))-O[2],int(round(x))-O[0]]); a=[int(g[int(round(z+nz*w))-O[2],int(round(x+nx*w))-O[0]]) for w in(-14,-10,-7,7,10,14)]
    print((round(x),y,round(z)),str(n[y-O[1],int(round(z))-O[2],int(round(x))-O[0]]),a)
c0=(4865,None,1972); z,x=1972-O[2],4865-O[0]; y=int(g[z,x])-O[1]+1
D,st=walk(V,(y,z,x)); r=D>=0; print('길에서 닿는 칸',int(r.sum()),'높이',int(np.nonzero(r.any((1,2)))[0].min()+O[1]),int(np.nonzero(r.any((1,2)))[0].max()+O[1]))
lo=r[:140-O[1]]; p=np.argwhere(lo); print('y140 아래 닿는 칸',len(p), 'x',(p[:,2].min()+O[0],p[:,2].max()+O[0]) if len(p) else None,'z',(p[:,1].min()+O[2],p[:,1].max()+O[2]) if len(p) else None,'가장 낮은 자리',tuple(int(v) for v in (p[0][2]+O[0],p[0][0]+O[1],p[0][1]+O[2])) if len(p) else None)
