import numpy as np, heapq, scipy.ndimage as ND; from PIL import Image, ImageDraw
d=np.load('_숲판.npz'); g,ab,wd,rd,wet=[d[k] for k in('gnd','above','wood','road','wet')]; Z,X=g.shape
ox,oz=1300,2670; hard=ab.copy(); 
# 자잘한 소품(3칸 이하)은 옮길 수 있으니 뺌, 나무는 뿌리만 벌점
l,k=ND.label(ab|wd,np.ones((3,3))); sz=np.bincount(l.ravel()); hard=(sz[l]>=9)&(l>0); hard|=wet
cl=ND.distance_transform_edt(~hard); gs=ND.gaussian_filter(g.astype(float),2)
cost=1+np.where(cl<2.2,400,np.where(cl<3.2,25,np.where(cl<4.2,6,0)))+rd*1.5+(sz[l]*(l>0)>0)*4
def run(S,T,avoid=None):
    D=np.full((Z,X),1e9); par={}; pq=[]
    for s in S: D[s]=0; heapq.heappush(pq,(0,s))
    while pq:
        c,u=heapq.heappop(pq)
        if c>D[u]: continue
        if T[u]:
            p=[u]
            while p[-1] in par: p.append(par[p[-1]])
            return c,p[::-1]
        for a in(-1,0,1):
            for b in(-1,0,1):
                v=(u[0]+a,u[1]+b)
                if (a or b) and 0<=v[0]<Z and 0<=v[1]<X:
                    up=max(0,gs[v]-gs[u]); n=c+np.hypot(a,b)*(cost[v]+up*30)
                    if n<D[v]: D[v]=n; par[v]=u; heapq.heappush(pq,(n,v))
lake=wet&(d['WT']==-14); lk,_=ND.label(lake); south=lk==lk[2820-oz,1400-ox]; res={}
for nm,xs in(('북가운데',range(1385,1400)),('북동',range(1415,1432)),):
    c,p=run([(2676-oz,x-ox) for x in xs],south&(np.arange(X)[None]<1425-ox)); res[nm]=p; print(nm,round(c),len(p),[(b+ox,a+oz,int(g[a,b]),round(float(cl[a,b]),1)) for a,b in p[::7]])
im=Image.open('../../Preview/33-0/_숲판.png').convert('RGB'); dr=ImageDraw.Draw(im)
for (nm,p),c in zip(res.items(),((255,255,0),(0,255,255))): dr.line([(b*7+3,a*7+3) for a,b in p],fill=c,width=5)
im.save('../../Preview/33-0/_물길안.png'); np.save('_물길.npy',np.array(res['북가운데']))
np.save('_물길동.npy',np.array(res['북동']))
