"""독립 검토 공용(읽기만): 충돌 상자, 실제 크기(폭 0.6·키 1.8) 걷기, 질감 그림."""
import sys, json, zipfile, io as _io, functools, collections
from pathlib import Path
WS=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(WS/'Source'),str(WS/'Editing/22-0')]
import numpy as np, b31_io as io, b94_lib as L, importlib.util
import 건물대조 as G
_s=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
BK=WS/'백업/15-1/22-8_계단_전/region'; OUT=Path(__file__).resolve().parent
LIST=[(d['x'],d['y'],d['z'],d['전'],d['후']) for d in json.load(open(WS/'Editing/22-8/계단_목록.json',encoding='utf8'))]
NOS=[4,5,10,8,9,23,141,49,54,55,133,136,142,143]; E=G.log_entries()
NAMES={4:'길드 회관',5:'탑 본채(5)',10:'탑 본채(10)',8:'탑 집',9:'연금술 연구소',23:'시계탑(23)',141:'시계탑(141)',49:'안뜰 집',54:'바람탑 집',55:'여관',133:'증류 연구소',136:'부품 상점',142:'연립주택(142)',143:'연립주택(143)'}
DV={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}
class World:
    def __init__(s,no,which,m=4):
        b=E[no]['box']; s.b=b; s.o=(b['x1']-m,b['y1']-2,b['z1']-m)
        s.V=C.load_box(BK if which=='전' else L.AR,b['x1']-m,b['x2']+m+1,b['z1']-m,b['z2']+m+1,b['y1']-2,b['y2']+4); s.sh=s.V.shape
    def i(s,x,y,z):
        X,Y,Z=x-s.o[0],y-s.o[1],z-s.o[2]
        return int(s.V[Y,Z,X]) if 0<=Y<s.sh[0] and 0<=Z<s.sh[1] and 0<=X<s.sh[2] else None
    def n(s,x,y,z): i=s.i(x,y,z); return 'air' if i is None else io.REG.names[i]
    def p(s,x,y,z): i=s.i(x,y,z); return {} if i is None else io.REG.props[i]
    def k(s,x,y,z): i=s.i(x,y,z); return None if i is None else io.REG.keys[i][10:]
def ch(y,z,x): return [(a,b,c) for a in y for b in z for c in x]
@functools.lru_cache(None)
def boxes(i):
    """(x0,y0,z0,x1,y1,z1) 목록. 문은 연 것으로 봄(빈칸)."""
    n=io.REG.names[i]; p=io.REG.props[i]; q=1/16
    if n.endswith('air') or C.PLANT(n) and n not in('snow','cactus','bamboo') or C.FLUID(n): return ()
    if n.endswith(('_door','fence_gate','torch','_button','_pressure_plate','_sign','_banner','rail','tripwire','_hook')) or n in('light','fire','cobweb','redstone_wire','lever','structure_void'): return ()
    if n.endswith('carpet'): return ((0,0,0,1,q,1),)
    if n=='snow':
        h=(int(p.get('layers',1))-1)/8; return ((0,0,0,1,h,1),) if h else ()
    if n.endswith('_slab'): return ((0,0,0,1,1,1),) if p['type']=='double' else ((0,.5,0,1,1,1),) if p['type']=='top' else ((0,0,0,1,.5,1),)
    if n.endswith('_stairs'):
        t=p['half']=='top'; dx,dz=DV[p['facing']]; sh=p.get('shape','straight'); base=(0,.5,0,1,1,1) if t else (0,0,0,1,.5,1); y0,y1=(0,.5) if t else (.5,1)
        lx,lz=dz,-dx                                             # 왼쪽
        out=[base]
        for a in(0,1):
            for b in(0,1):
                u=(a*2-1)*dx+(b*2-1)*dz>0; l=(a*2-1)*lx+(b*2-1)*lz>0
                f={'straight':u,'inner_left':u or l,'inner_right':u or not l,'outer_left':u and l,'outer_right':u and not l}[sh]
                if f: out.append((a/2,y0,b/2,a/2+.5,y1,b/2+.5))
        return tuple(out)
    def arms(w,h,post=True):
        o=[(.5-w,0,.5-w,.5+w,h,.5+w)]
        if p.get('north') not in(None,'false','none'): o.append((.5-w,0,0,.5+w,h,.5))
        if p.get('south') not in(None,'false','none'): o.append((.5-w,0,.5,.5+w,h,1))
        if p.get('west') not in(None,'false','none'): o.append((0,0,.5-w,.5,h,.5+w))
        if p.get('east') not in(None,'false','none'): o.append((.5,0,.5-w,1,h,.5+w))
        return tuple(o)
    if n.endswith('_fence'): return arms(.125,1.5)
    if n.endswith('_wall'): return arms(.25,1.5)
    if n.endswith(('_pane','bars')): return arms(q,1)
    if n=='ladder' or n.endswith('trapdoor') and p.get('open')=='true':
        w=3*q; f=p['facing']; return ({'north':(0,0,1-w,1,1,1),'south':(0,0,0,1,1,w),'west':(1-w,0,0,1,1,1),'east':(0,0,0,w,1,1)}[f],)
    if n.endswith('trapdoor'): return ((0,13*q,0,1,1,1),) if p.get('half')=='top' else ((0,0,0,1,3*q,1),)
    if n.endswith('_bed'): return ((0,0,0,1,9*q,1),)
    if 'chest' in n: return ((q,0,q,1-q,14*q,1-q),)
    if n.endswith('lantern') and n not in('sea_lantern','jack_o_lantern'): return ((5*q,q if p.get('hanging')=='true' else 0,5*q,11*q,9*q,11*q),)
    if n.endswith('chain') or n in('end_rod','lightning_rod'): 
        a=p.get('axis','y'); w=1.5*q; return ({'y':(.5-w,0,.5-w,.5+w,1,.5+w),'x':(0,.5-w,.5-w,1,.5+w,.5+w),'z':(.5-w,.5-w,0,.5+w,.5+w,1)}[a],)
    if n.startswith('potted') or n=='flower_pot': return ((5*q,0,5*q,11*q,6*q,11*q),)
    if n.endswith('candle'): return ((6*q,0,6*q,10*q,6*q,10*q),)
    if n in('dirt_path','farmland'): return ((0,0,0,1,15*q,1),)
    if n in('stonecutter','enchanting_table'): return ((0,0,0,1,9*q if n=='stonecutter' else .75,1),)
    if n=='campfire' or n=='soul_campfire': return ((0,0,0,1,7*q,1),)
    return ((0,0,0,1,1,1),)
class Walk:
    """위치 격자 0.25칸. step=0.6 이면 점프 없이, 1.2 면 점프 허용."""
    def __init__(s,w): s.w=w; s.c={}; 
    def near(s,ix,iz,y0,y1):
        k=(ix,iz)
        if k not in s.c:
            X,Z=ix/4,iz/4; d={}
            for bx in range(int(np.floor(X-.3)),int(np.floor(X+.2999))+1):
                for bz in range(int(np.floor(Z-.3)),int(np.floor(Z+.2999))+1):
                    for Y in range(s.w.sh[0]):
                        i=s.w.i(bx,Y+s.w.o[1],bz)
                        if i is None: d[None]=1; break
                        for b in boxes(i):
                            if bx+b[0]<X+.2999 and bx+b[3]>X-.2999 and bz+b[2]<Z+.2999 and bz+b[5]>Z-.2999: d[(Y+s.w.o[1]+b[1],Y+s.w.o[1]+b[4])]=1
            s.c[k]=None if None in d else sorted(d)
        return s.c[k]
    def floors(s,ix,iz,lo,hi):
        B=s.near(ix,iz,0,0)
        if B is None: return []
        t=sorted({b[1] for b in B if lo-1e-6<=b[1]<=hi+1e-6},reverse=True)
        return [h for h in t if s.free(B,h)]
    def free(s,B,h,H=1.8): return not any(a<h+H-1e-6 and b>h+1e-6 for a,b in B)
    def go(s,ix,iz,h,jx,jz,step=.6):
        """한 걸음. 반환 (새 높이) 또는 None, 떨어지면 ('추락',높이)"""
        B=s.near(jx,jz,0,0); A=s.near(ix,iz,0,0)
        if B is None: return None
        if s.free(B,h):
            f=max([b for a,b in B if b<=h+1e-6],default=-999); return f if h-f<=step+1e-6 else ('추락',f)
        for f in sorted({b for a,b in B if h<b<=h+step+1e-6}):
            if s.free(B,f) and s.free(A,f): return f
        return None
    def bfs(s,st,step=.6):
        S={st}; Q=collections.deque([st]); fall={}
        while Q:
            x,z,h=Q.popleft()
            for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
                r=s.go(x,z,h,x+dx,z+dz,step)
                if r is None: continue
                if isinstance(r,tuple): fall[(x+dx,z+dz,h)]=h-r[1]; continue
                t=(x+dx,z+dz,r)
                if t not in S: S.add(t); Q.append(t)
        return S,fall
# ---- 질감 그림
JAR=next((Path(p) for p in sorted((L.AW.parents[1]/'versions').glob('26.2*/*.jar'))),None)
Z=zipfile.ZipFile(JAR) if JAR else None; NL=set(Z.namelist()) if Z else set()
@functools.lru_cache(None)
def tex(n,top):
    from PIL import Image
    b=n.replace('waxed_','')
    for a,r in(('_stairs',''),('_slab',''),('_wall',''),('_fence_gate','_planks'),('_fence','_planks'),('_carpet','_wool'),('_pane',''),('_wood','_log'),('_bed','_wool')):
        if b.endswith(a): b=b[:-len(a)]+r; break
    al={'smooth_sandstone':'sandstone_top','smooth_red_sandstone':'red_sandstone_top','chest':'oak_planks','grass_block':'grass_block_top','snow':'snow','lantern':'lantern','iron_bars':'iron_bars'}
    c=([b+'_top'] if top else [])+[al.get(b,b),b+'s',b+'_planks',b+'_block',b+'_side',b+'_front',b+'_bottom',b+'_side1',b+'_block_side']
    for q in c:
        f=f'assets/minecraft/textures/block/{q}.png'
        if f in NL:
            im=np.array(Image.open(_io.BytesIO(Z.read(f))).convert('RGBA'))[:16,:16]; a=im[...,3:]>0; m=im[...,:3][a[...,0]].mean(0) if a.any() else np.array([150,150,150]); return np.where(a,im[...,:3],m).astype(np.float32)
    return np.full((16,16,3),C.color_of(n),np.float32)
def render(w,eye,look,name=None,size=(640,440),fov=80,cut=None,maxd=40):
    """cut: (축,부호,값) 이면 그 너머만 그림(단면)."""
    from PIL import Image
    R=8; ids=[int(i) for i in np.unique(w.V)]; m={}; H,ZN,XN=w.sh
    if not hasattr(w,'vox'):
        g=np.zeros((H*R,ZN*R,XN*R),bool)
        for i in ids:
            bs=list(boxes(i)); n=io.REG.names[i]
            if not bs and (n.endswith(('_door','_sign','_banner','torch','fence_gate'))): 
                f=io.REG.props[i].get('facing','south'); dx,dz=DV[f]; bs=[(0,0,0,1,1,.2) if dz else (0,0,0,.2,1,1)] if 'door' in n else [(.4,0,.4,.6,.7,.6)]
            t=np.zeros((R,R,R),bool)
            for b in bs: a=[int(np.floor(v*R+.01)) for v in b[:3]]; c=[max(int(np.ceil(v*R-.01)),a_+1) for v,a_ in zip(b[3:],a)]; t[a[1]:min(c[1],R),a[2]:c[2],a[0]:c[0]]=1
            if t.any():
                for Y,Zz,X in np.argwhere(w.V==i): g[Y*R:Y*R+R,Zz*R:Zz*R+R,X*R:X*R+R]|=t
        w.vox=g
    W,Hh=size; e=np.array(eye,float)-np.array(w.o); l=np.array(look,float)-np.array(w.o); f=l-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov/2))
    px=(np.arange(W)+.5)/W*2-1; py=1-(np.arange(Hh)+.5)/Hh*2; D=(f+px[None,:,None]*t*r+py[:,None,None]*t*Hh/W*u); D/=np.linalg.norm(D,axis=2,keepdims=True); D=D.reshape(-1,3)
    N=len(D); col=np.tile(np.array([150,190,235],np.float32),(N,1)); act=np.arange(N); st=.06; pv=np.floor(np.tile(e*R,(N,1))).astype(int)
    for s in np.arange(st,maxd,st):
        P=e+D[act]*s; c=np.floor(P*R).astype(int); ok=((c>=0)&(c<np.array([XN,H,ZN])*R)).all(1); h=np.zeros(len(act),bool); h[ok]=w.vox[c[ok,1],c[ok,2],c[ok,0]]
        if cut: ax,sg,v=cut; h&=(P[:,ax]+w.o[ax]-v)*sg>0
        if h.any():
            k=np.nonzero(h)[0]; b=c[k]//R; ii=w.V[b[:,1],b[:,2],b[:,0]]; d=c[k]!=pv[act[k]]; face=np.where(d[:,1],1,np.where(d[:,0],0,2)); pf=P[k]-np.floor(P[k])
            for i in np.unique(ii):
                for fa in range(3):
                    q=np.nonzero((ii==i)&(face==fa))[0]
                    if not len(q): continue
                    T=tex(io.REG.names[i],fa==1); uu=pf[q][:,0 if fa!=0 else 2]; vv=pf[q][:,2] if fa==1 else 1-pf[q][:,1]
                    col[act[k[q]]]=T[np.clip((vv*16).astype(int),0,15),np.clip((uu*16).astype(int),0,15)]*(1.0,.62,.8)[(1,0,2).index(fa)]*max(.55,1-s/60)
            pv[act]=c; act=act[~h]
        else: pv[act]=c
        if not len(act): break
    im=Image.fromarray(np.clip(col,0,255).astype(np.uint8).reshape(Hh,W,3))
    if name: im.save(OUT/name)
    return im
