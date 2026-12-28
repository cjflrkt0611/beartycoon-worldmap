"""직접 만든 걷기: 선 자리(받침 블록+위 2칸 빔), 오르기 1.25, 내려가기 3칸, 사다리·물. 발 높이는 1/16칸 단위"""
from 공검 import *; import scipy.sparse as SP; from scipy.sparse.csgraph import breadth_first_order as BFO,dijkstra
PASS=set('air cave_air short_grass tall_grass fern large_fern bush firefly_bush dead_bush short_dry_grass tall_dry_grass leaf_litter wildflowers pink_petals snow vine sugar_cane sweet_berry_bush seagrass tall_seagrass kelp kelp_plant glow_lichen cobweb hanging_roots torch wall_torch soul_torch redstone_wire tripwire light wheat carrots potatoes beetroots dandelion allium azure_bluet cornflower oxeye_daisy poppy lily_of_the_valley lilac peony rose_bush sunflower brown_mushroom red_mushroom rail lever ladder water moss_carpet structure_void cocoa cave_vines cave_vines_plant'.split())
def cls(n,p):
    """0 지나감, 1..24 윗면 높이(1/16), 99 막힘(용암·선인장), 40 사다리, 41 물"""
    if n in('ladder',) : return 40
    if n=='water': return 41
    if n in PASS or n.endswith(('_carpet','_sign','_banner','_button','_pressure_plate','_tulip','_sapling')): return 0
    if n.endswith(('_door','_fence_gate')): return 0
    if n in('lava','cactus','campfire','magma_block','fire'): return 99
    if n.endswith('_trapdoor'): return 0 if p.get('open')=='true' else (3 if p.get('half')=='bottom' else 16)
    if n.endswith('_slab') and p.get('type')=='bottom': return 8
    if n.endswith(('_fence','_wall')): return 24
    if n.endswith('_bed'): return 9
    if n in('farmland','dirt_path'): return 15
    if n in('lantern','soul_lantern'): return 9
    if n=='iron_chain': return 24
    return 16
def ctab(): return np.array([cls(n,p) for n,p in zip(io.REG.names,io.REG.props)]+[0],np.uint8)
def load_c(w,b,st=256):
    x0,x1,z0,z1,y0,y1=b; Q=np.zeros((y1-y0,z1-z0,x1-x0),np.uint8)
    for z in range(z0,z1,st):
        for x in range(x0,x1,st): V=ld(w,x,min(x1,x+st),z,min(z1,z+st),y0,y1); Q[:,z-z0:z-z0+V.shape[1],x-x0:x-x0+V.shape[2]]=ctab()[V]
    return Q
def graph(Q,up=1.25,down=3.0):
    H,Z,X=Q.shape; P=(Q==0)|(Q>=40)&(Q<50); sup=(Q>0)&(Q<=24); st=np.zeros(Q.shape,bool); st[1:-2]=sup[:-3]&P[1:-2]&P[2:-1]&((Q[:-3]<=16)|P[3:]); li=P&((Q==40)|(Q==41)); li[:-1]&=P[1:]; li[-1]=0; st|=li
    y,z,x=np.nonzero(st); h=y.astype(np.float32); s=~li[y,z,x]|((y>0)&sup[np.maximum(y-1,0),z,x]); h[s]=y[s]-1+Q[y[s]-1,z[s],x[s]]/16
    idx=np.full(Q.shape,-1,np.int32); n=len(y); idx[y,z,x]=np.arange(n)
    # 위로 막힘 없는 끝(처음 막힌 칸)
    ce=np.empty(Q.shape,np.int16); cur=np.full((Z,X),H+9,np.int16)
    for k in range(H-1,-1,-1): cur=np.where(P[k],cur,k); ce[k]=cur
    A=[];B=[]; cn=ce[y,z,x]
    for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
        z2,x2=z+dz,x+dx; ok=(z2>=0)&(z2<Z)&(x2>=0)&(x2<X)
        for dy in range(-4,3):
            y2=y+dy; m=ok&(y2>=0)&(y2<H); a=np.nonzero(m)[0]; j=idx[y2[a],z2[a],x2[a]]; q=j>=0; a,j=a[q],j[q]; dh=h[j]-h[a]; g=(dh<=up)&(dh>=-down)&np.where(dh>0,cn[a]>=h[j]+1.8-1e-3,cn[j]>=h[a]+1.8-1e-3); A.append(a[g]);B.append(j[g])
    lq=li[y,z,x]; a=np.nonzero(lq&(y+1<H))[0]; j=idx[y[a]+1,z[a],x[a]]; q=j>=0; A+= [a[q],j[q]]; B+=[j[q],a[q]]
    A,B=np.concatenate(A),np.concatenate(B); G=SP.csr_matrix((np.ones(len(A),np.int8),(A,B)),shape=(n,n)); return G,idx,np.c_[y,z,x],h
def bfs(G,s): o=np.zeros(G.shape[0],bool); o[BFO(G,s,directed=True,return_predecessors=False)]=1; return o
def nid(idx,O,p,r=4):
    x,y,z=[int(q-o) for q,o in zip(p,O)]; best=None
    for a in range(max(0,y-r),y+r+1):
        for b in range(z-r,z+r+1):
            for c in range(x-r,x+r+1):
                if 0<=a<idx.shape[0] and 0<=b<idx.shape[1] and 0<=c<idx.shape[2] and idx[a,b,c]>=0:
                    e=abs(a-y)+abs(b-z)+abs(c-x)
                    if best is None or e<best[0]: best=(e,int(idx[a,b,c]))
    return best[1] if best else -1
