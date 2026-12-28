from 자동 import *
w=sys.argv[1]; bx,s,e,mid=dict(a=((4230,4480,1860,2060,-24,170),(4250,1975),(4423,140,1898),(4336,74,1958)),b=((5270,5560,2110,2330,-24,170),(5312,2318),(5482,144,2153),(5438,34,2260)))[w]
V,A,ch,I,aa=two('바람벽',*bx); O=(bx[0],bx[4],bx[2])
def cl(W): W=W.copy(); W[LN(W)=='cave_air']=AIR; return W
def st(W,x,z,ymax=60):
    k=[y for y in range(1,W.shape[0]-2) if TT['air'][W[y,z,x]] and TT['air'][W[y+1,z,x]] and not (TT['air']|TT['fluid']|TT['plant'])[W[y-1,z,x]]]; return min(k,key=lambda y:abs(y+O[1]-(-5)))
R={}
for t,W in(('전',A),('후',V)):
    W=cl(W); x,z=s[0]-O[0],s[1]-O[2]; W[:, z-1:z+2, x-1:x+2][(TT['plant'])[W[:, z-1:z+2, x-1:x+2]]]=AIR; y=st(W,x,z); D,S=walk(W,(y,z,x)); R[t]=D
    def near(p,r=4):
        q=D[max(p[1]-O[1]-4,0):p[1]-O[1]+5,p[2]-O[2]-r:p[2]-O[2]+r+1,p[0]-O[0]-r:p[0]-O[0]+r+1]; q=q[q>=0]; return int(q.min()) if q.size else -1
    print(w,t,'시작',(s[0],y+O[1],s[1]),'닿은 칸',int((D>=0).sum()),'고원 출구까지',near(e),'폭포 출구까지',near(mid,6),'높이별',{h:int((D[h-O[1]:h-O[1]+20]>=0).sum()) for h in range(-20,160,20)})
l=(R['전']>=0)&(R['후']<0)&(A==V); g=ND.binary_dilation(l,iterations=2); lb,n=ND.label(g); lb=lb*l; sz=np.bincount(lb.ravel()); 
for i in np.argsort(-sz[1:])[:8]+1:
    if sz[i]>=8: q=np.argwhere(lb==i); print('  전에 걷고 지금 못 가는',int(sz[i]),P3(q.min(0),O),P3(q.max(0),O),cnt(names(A[np.maximum(q[:,0]-1,0),q[:,1],q[:,2]]),3))
