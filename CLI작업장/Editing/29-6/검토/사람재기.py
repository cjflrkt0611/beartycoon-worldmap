"""사람재기.py : 구역마다 걸어 닿음·새로 갇힘·못 닿는 새 방·밤 빛(블록 빛) 재기. 걷기는 발.py, 빛은 직접 퍼뜨림"""
from 발 import *
BX=dict(마을=(5040,5420,2920,3232,-24,70),바람서=(4310,4710,1750,2130,118,175),바람북서=(4580,4860,1330,1660,125,185),바람북동=(5260,5600,1340,1730,120,185),바람남동=(5240,5600,1930,2310,118,180),바람남=(4880,5270,2090,2400,100,170),황혼호수=(2640,2960,1420,1700,-60,60),황혼서=(1980,2160,890,1540,-20,50),황혼서남=(1980,2560,1700,2050,-20,50))
ST=dict(마을=(5150,-11,3200),바람서=(4470,143,1900),바람북서=(4660,155,1480),바람북동=(5400,150,1500),바람남동=(5380,146,2150),바람남=(5120,136,2230),황혼호수=(2700,0,1600),황혼서=(2100,5,1200),황혼서남=(2160,8,1884))
EMI=dict(lantern=15,soul_lantern=10,torch=14,wall_torch=14,glowstone=15,sea_lantern=15,shroomlight=15,jack_o_lantern=15,campfire=15,soul_campfire=10,lava=15,crying_obsidian=10,magma_block=3,end_rod=14,ochre_froglight=15,redstone_lamp=0,amethyst_cluster=5,firefly_bush=2)
def light(V):
    e=np.array([EMI.get(n,0) if not(n.endswith('campfire') and p.get('lit')=='false') else 0 for n,p in zip(io.REG.names,io.REG.props)]+[0],np.int8); q=(ctab()[V]==16); N=names(); q&=~np.isin(N,['glass','tinted_glass'])[V]&~np.char.endswith(N,'_leaves')[V]; L=e[V].copy(); src=L.copy()
    for t in range(14):
        m=np.maximum(np.maximum(ND.shift(L,(1,0,0),order=0),ND.shift(L,(-1,0,0),order=0)),np.maximum(np.maximum(ND.shift(L,(0,1,0),order=0),ND.shift(L,(0,-1,0),order=0)),np.maximum(ND.shift(L,(0,0,1),order=0),ND.shift(L,(0,0,-1),order=0))))-1; m[q]=0; L=np.maximum(src,np.maximum(L,m))
    return L
def run(k):
    b=BX[k]; O=(b[0],b[4],b[2]); t=time.time(); A,V=ld('전',*b),ld('후',*b); N=names(); ch=A!=V; R={}
    for w,U in(('전',A),('후',V)):
        Q=ctab()[U]; G,idx,P,h=graph(Q); s=nid(idx,O,ST[k],12); F,B=bfs(G,s),bfs(G.T.tocsr(),s); f,bk,sd=[np.zeros(U.shape,bool) for _ in range(3)]; f[tuple(P.T)]=F; bk[tuple(P.T)]=B; sd[tuple(P.T)]=1; R[w]=(f,bk,sd); print('  ',w,'시작',(P[s][[2,0,1]]+O).tolist(),'선 자리',len(P),'닿음',int(F.sum()),'닿고 못 돌아옴',int((F&~B).sum()))
    (f0,b0,s0),(f1,b1,s1)=R['전'],R['후']; nr=ND.binary_dilation(ch,iterations=2)
    def grp(m,t_,mn=1,top=10):
        l,n=ND.label(m,np.ones((3,3,3))); z=np.bincount(l.ravel()); L_=[]
        for i in np.argsort(-z[1:])[:top]+1 if n else []:
            if z[i]<mn: break
            p=np.argwhere(l==i); c=p[len(p)//2]; L_.append((int(z[i]),(int(c[2]+O[0]),int(c[0]+O[1]),int(c[1]+O[2])),str(N[V[c[0]-1,c[1],c[2]]])))
        print('  ',t_,'칸',int(m.sum()),'곳',n,L_)
    grp(f1&~b1&nr&~(f0&~b0),'새로 갇히는 자리'); grp(s1&~f1&nr&~s0,'새로 생긴 못 닿는 자리',4); grp(f0&b0&s1&~f1,'전에 다니다 이제 못 닿음'); grp(f0&b0&f1&~b1,'전에 되돌아오다 이제 못 돌아옴')
    L=light(V); man=tabn(lambda n,p:n.endswith(('_wool','_planks','bricks','_slab','_stairs','sandstone')) or n in('terracotta','orange_terracotta','sandstone','packed_mud'))[V]&ch; roof=np.zeros(V.shape,bool); 
    for dy in range(2,8): roof[:-dy]|=man[dy:]
    FU=ctab()[V]==16; sp=np.zeros(V.shape,bool); sp[1:]=FU[:-1]&(ctab()[V][1:]==0); sp&=f1; inn=sp&roof; print('   새 지붕 밑 닿는 자리',int(inn.sum()),'빛0',int((inn&(L==0)).sum()),'빛1~3',int((inn&(L>0)&(L<4)).sum())); grp(inn&(L==0),'지붕 밑 빛0')
    if k=='마을': m=np.zeros(V.shape,bool); m[:,3120-O[2]:3182-O[2],5126-O[0]:5212-O[0]]=1; q=sp&m; print('   골목 빛0 비율',f'{(q&(L==0)).sum()/q.sum():.0%}',int(q.sum()))
    y=sp&nr; print('   바뀐 둘레 빛0',f'{(y&(L==0)).sum()/max(1,y.sum()):.0%}',f'{time.time()-t:.0f}s')
if __name__=='__main__':
    for k in sys.argv[1:]: print('=====',k); run(k); sys.stdout.flush()

