"""29-2 황혼의 숲 호수: 운석 조각·별지기 야영지·마른 구덩이(시안, 정본 쓰기 0) → 안_호수.npz"""
import sys,time; sys.path[:0]=['../29-0','../28-0','../26-0']
from 짓기 import *; from 마무리도구 import Nm,full,support,loose,connect,walk; t0=time.time()
d=np.load('지금_호수.npz'); A=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); B=Bd(A,O); V=B.V; H,Z,X=V.shape; M=np.load('../29-0/지도_황혼.npz'); mo=M['o']; art=ND.binary_dilation(M['art'][O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]>0,iterations=3); r=np.random.default_rng(292)
N=Nm(A); soft=N.isin(['air','water','short_grass','tall_grass','fern','large_fern','bush','leaf_litter','dead_bush','short_dry_grass','tall_dry_grass','azure_bluet','dandelion','poppy','firefly_bush','sugar_cane','snow'])|N.end(('_leaves','_wood','_log','_fence')); G=np.where((~soft).any(0),H-1-np.argmax((~soft)[::-1],0),0); G0=G.copy()
yy,zz,xx=np.mgrid[0:H,0:Z,0:X].astype(np.float32); n3=ND.gaussian_filter(r.standard_normal(V.shape).astype(np.float32),1.6); n3/=n3.std(); n2=ND.gaussian_filter(r.standard_normal((Z,X)),2.2); n2/=n2.std()
BS,SB,OB,CO,DP=[B.id(n) for n in('blackstone','smooth_basalt','obsidian','crying_obsidian','deepslate')]; MG=np.zeros(V.shape,bool)
def shard(x,z,R,up,lean,sink,seed,burn=True):
    """각진 운석 조각: 무른 면 여러 장으로 깎은 덩이. lean=(x,z) 기울기"""
    q=np.random.default_rng(seed); i,j=int(z)-O[2],int(x)-O[0]; g=int(np.median(G[i-2:i+3,j-2:j+3])); cy=g+up-sink; w=int(R*2.1)+3; s=np.s_[max(0,cy-w):min(H,cy+w),max(0,i-w):i+w+1,max(0,j-w):j+w+1]; a,b,c=yy[s]-cy,zz[s]-i,xx[s]-j; ax=np.array([1.,lean[1],lean[0]]); ax/=np.linalg.norm(ax); t=a*ax[0]+b*ax[1]+c*ax[2]; pa,pb,pc=a-t*ax[0],b-t*ax[1],c-t*ax[2]; f=np.full(a.shape,-9.,np.float32)
    for k in range(17):
        n=q.standard_normal(3); n/=np.linalg.norm(n); el=np.array([t*0.62*n[0]*ax[0],0,0],dtype=object); v=n[0]*(pa+.6*t*ax[0])+n[1]*(pb+.6*t*ax[1])+n[2]*(pc+.6*t*ax[2]); f=np.maximum(f,v/(R*q.uniform(.72,1.0)))
    m=(f+.05*n3[s]<1)&~art[s[1:]][None]; 
    if not m.any(): return
    core=f; vein=np.abs(ND.gaussian_filter(q.standard_normal(f.shape),3)); vein/=vein.std(); mat=np.where(n3[s]>1.15,SB,np.where(n3[s]<-1.2,DP,BS)); mat=np.where((vein<.16)|(f<.35),CO,np.where(vein<.36,OB,mat)); v=V[s]; v[m]=mat[m]; MG[s]|=m
    if burn:
        dd=np.hypot(zz[0]-i,xx[0]-j); q_=(dd<R*1.9+1.8*n2)&(dd>0); 
        for u,w_ in np.argwhere(q_&~art):
            k=G[u,w_]; nm=NM[V[k,u,w_]]
            if nm in('grass_block','dirt','stone','clay','gravel','andesite','coarse_dirt') and k+1<H and not MG[k+1,u,w_]:
                e=dd[u,w_]/(R*1.9); V[k,u,w_]=B.id('blackstone' if e<.62 and r.random()<.35 else 'tuff' if e<.75 and r.random()<.6 else 'coarse_dirt'); t_=V[k+1,u,w_]
                if NM[t_] not in('air','water') and soft[k+1,u,w_] and not N.end(('_leaves','_wood','_log','_fence'))[k+1,u,w_]: V[k+1,u,w_]=AIR
# 떨어진 줄: 북서에서 남동으로 비스듬히
shard(2806,1530,11,9,(-.42,-.32),0,3); shard(2787,1551,5,4,(-.5,.2),0,7); shard(2768,1536,4.2,3,(-.3,-.5),0,11); shard(2823,1553,4.5,6,(.2,-.5),0,13); shard(2742,1556,3.6,2,(-.5,-.3),1,17); shard(2760,1603,2.8,1,(.4,-.3),0,19); shard(2712,1552,2.3,1,(-.3,.3),0,23)
shard(2879,1608,6.5,4,(-.35,-.4),0,29); shard(2897,1617,3,2,(.4,.1),0,31); shard(2866,1622,2.5,1,(-.2,.5),0,37)
# 구덩이 바닥에서 퍼진 금: 굽은 가는 줄
for k in range(7):
    a=k*.9+r.random()*.5; x,z=2879.,1608.
    for t in range(26):
        a+=r.normal(0,.22); x+=np.cos(a); z+=np.sin(a); i,j=int(z)-O[2],int(x)-O[0]
        if t<5 or not(0<=i<Z and 0<=j<X) or art[i,j]: continue
        g=int(G[i,j]); 
        if NM[V[g,i,j]] in('stone','grass_block','dirt','tuff','andesite','coarse_dirt','blackstone','deepslate') and not MG[min(H-1,g+1),i,j]: V[g,i,j]=CO if r.random()<max(.12,.5-t/40) else OB
# 별지기 야영지
cx,cz=2736,1594; tops=lambda x,z:int(G[z-O[2],x-O[0]])+O[1]
def pad(x0,x1,z0,z1,y):
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            i,j=z-O[2],x-O[0]; g=int(G[i,j]); k=y-O[1]
            if k>g: V[g:k,i,j]=B.id('dirt')
            V[k,i,j]=B.id('coarse_dirt' if n2[i,j]>.4 else 'packed_mud' if n2[i,j]<-.6 else 'grass_block',**({} if n2[i,j]>.4 or n2[i,j]<-.6 else {'snowy':'false'})); V[k+1:k+7,i,j]=AIR; G[i,j]=k
def tent(x,z,f,c1,c2,l=6):
    y=tops(x,z); q=Fr(B,x,y,z,f)
    for v in range(l):
        for u in range(-3,4): 
            a,b=q.w(u,v); i,j=b-O[2],a-O[0]; g=int(G[i,j]); k=y-O[1]; V[min(g,k):k+1,i,j]=B.id('coarse_dirt') ; V[k+1:k+6,i,j]=AIR
        for h in range(1,5):
            u=4-h
            for s in(-1,1): q.p(s*u,v,h,c1 if v%3 else c2)
        q.p(0,v,4,'stripped_spruce_log',axis='z' if f in('north','south') else 'x')
    for h in(1,2,3): q.p(0,l-1,h,c1); 
    for u in(-1,1): [q.p(u,l-1,h,c1) for h in(1,2)]
    q.p(-2,l-1,1,c1); q.p(2,l-1,1,c1)
    for v in(2,3,4): q.p(-1,v,1,'brown_carpet'); 
    q.p(1,4,1,'barrel',facing='up',open='false'); q.p(1,3,1,'lantern')
tent(2728,1586,'south','blue_wool','cyan_wool'); tent(2747,1590,'west','blue_wool','white_wool',5)
y=tops(cx,cz); G2=lambda x,z:tops(x,z)
B.s(cx,y,cz,'campfire'); 
for a,b,ax in((-3,-1,'z'),(-3,0,'z'),(3,1,'z'),(3,2,'z'),(-1,3,'x'),(0,3,'x')): B.s(cx+a,G2(cx+a,cz+b)+1,cz+b,'stripped_spruce_log',axis=ax)
B.s(cx,y+0,cz,'cobblestone'); B.s(cx,y+1,cz,'campfire')
# 천체 망원경: 돌 받침, 세 다리, 비스듬한 통
tx,tz=2741,1577; ty=max(tops(tx+a,tz+b) for a in range(-3,4) for b in range(-3,4))
for a in range(-4,5):
    for b in range(-4,5):
        e=np.hypot(a,b)
        if e<4.3:
            i,j=tz+b-O[2],tx+a-O[0]; g=int(G[i,j]); k=ty-O[1]; V[g:k+1,i,j]=B.id('cobblestone'); V[k,i,j]=B.id('polished_blackstone' if 2.5<e<3.4 else 'polished_deepslate' if e<4.3 and (a*b==0 or abs(a)==abs(b)) else 'deepslate_tiles'); V[k+1:k+8,i,j]=AIR; G[i,j]=k
for h in(1,2): B.s(tx,ty+h,tz,'polished_blackstone_wall',up='true')
for (a,h,n) in((-2,3,'copper'),(-1,3,'t'),(0,3,'t'),(0,4,'t'),(1,4,'t'),(2,4,'t'),(2,5,'t'),(3,5,'copper'),(4,5,'g')):
    n={'copper':'waxed_exposed_copper','t':'stripped_dark_oak_log','g':'tinted_glass'}[n]; B.s(tx+a,ty+h,tz,n,**({'axis':'x'} if 'log' in n else {}))
B.s(tx-3,ty+1,tz+1,'cartography_table'); B.s(tx-3,ty+1,tz-1,'lectern',facing='west',has_book='false',powered='false'); B.s(tx-1,ty+1,tz-3,'spruce_stairs',facing='north')
for a,b in((-3,3),(3,-3)): B.s(tx+a,ty+1,tz+b,'polished_blackstone_wall',up='true'); B.s(tx+a,ty+2,tz+b,'lantern')
for x,z in((2731,1599),(2743,1597),(2735,1584)): y_=G2(x,z); B.s(x,y_+1,z,'spruce_fence'); B.s(x,y_+2,z,'spruce_fence'); B.s(x,y_+3,z,'lantern')
ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch),'조각',loose(V,V!=A,most=40)); D=V!=A; print('바뀐 칸',int(D.sum()),'운석 칸',int(MG.sum()),'사람 손 자리 건드림',int((D.any(0)&(M['art'][O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]>0)).sum()),'물 줄어든 칸',int((N.isin(['water'])&~Nm(V).isin(['water'])).sum()))
save('안_호수.npz',B)
# 걷기: 야영지에서 망원경·물가 운석·구덩이 운석 옆까지
W_,st=walk(V,(tops(cx,cz-2)+1-O[1],cz-2-O[2],cx-O[0]))
for t,x,z in(('망원경',2737,1577),('천막',2728,1585),('물가 운석',2736,1556),('구덩이 운석',2879,1608)): q=W_[:,max(0,z-O[2]-9):z-O[2]+10,max(0,x-O[0]-9):x-O[0]+10]; print(t,'걸어서 닿는 자리',int((q>=0).sum()),end=' / ')
print(round(time.time()-t0,1),'초')
