"""로비 건물 단장(메모리에서만). dress(w,b,안,지붕,덧창) → 새 배열. 뼈대·방·문·창 자리는 그대로, 겉 재료와 덧붙임만.
가 = 밝은 회벽 + 짙은 나무 뼈대 + 건물마다 지붕색 + 덧창·창턱 화분·탑 띠   나 = 지금의 짙은 나무 유지 + 석재 결·덧창·탑 띠만"""
import sys,zlib; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'22-8/검토')]
from lib import *; from scipy import ndimage as ND
R=lambda n,**k:io.REG.get(n,**k)
ROOF={'벽돌':('brick','bricks'),'청록':('dark_prismarine','dark_prismarine'),'녹청':('waxed_oxidized_cut_copper','waxed_oxidized_cut_copper'),'너와':('spruce','spruce_planks'),'진흙':('mud_brick','mud_bricks'),'석판':None}
def noise(sh,seed,s=2.2):
    n=ND.gaussian_filter(np.random.default_rng(seed).random(sh),s); return ND.uniform_filter(n,1).argsort(axis=None).argsort().reshape(sh)/n.size
def dress(w,b,mode='가',roof='벽돌',shut='spruce',seed=7):
    V=w.V.copy(); nm=np.array(io.REG.names); N=nm[V]; H,Z,X=V.shape; ox,oy,oz=w.o
    inb=np.zeros(V.shape,bool); inb[:,b['z1']-oz:b['z2']-oz+1,b['x1']-ox:b['x2']-ox+1]=1
    BM=('dark_oak','spruce','deepslate','stone_brick','glass_pane','lantern','ladder','campfire'); bm=np.array([any(s in n for s in BM) and 'leaves' not in n for n in nm]); bld=bm[V]&inb
    lb,k=ND.label(bld,np.ones((3,3,3))); big=np.argmax(np.bincount(lb.ravel())[1:])+1; bld=lb==big              # 가장 큰 덩어리 = 건물
    solid=~np.array([n.endswith('air') or C.PLANT(n) or 'leaves' in n for n in nm])[V]; seal=ND.binary_dilation(solid,np.ones((3,3,3))); lb,k=ND.label(~seal); out=ND.binary_dilation(lb==lb[-1,0,0],iterations=3,mask=~solid)   # 작은 틈(1~2칸)은 막힌 것으로 보고 바깥만
    face=np.zeros(V.shape,bool); D={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}
    sh=lambda a,dz,dx:np.roll(a,(dz,dx),(1,2))
    for dx,dz in D.values(): face|=sh(out,-dz,-dx)
    face_up=face|np.roll(out,-1,0)
    plank=(N=='dark_oak_planks')&bld; frame=(N=='stripped_spruce_log')&bld; g=int(np.nonzero(bld.sum((1,2))>40)[0][0]); eave=int(np.nonzero(((N=='deepslate_tile_stairs')&bld).sum((1,2))>12)[0].max())
    pane0=(N=='glass_pane')&bld; wall=plank&face; q=noise(V.shape,seed); q2=noise(V.shape,seed+1)
    P=[dict(p) for p in io.REG.props]
    def swap(mask,f):
        for i in np.unique(V[mask]): V[mask&(w.V==i)]=f(io.REG.names[i],dict(P[i]))
    # 박공(지붕 면 사이 세모 벽): 양옆에 지붕 재료가 가까운 높은 벽
    rf=np.isin(N,['deepslate_tiles','deepslate_tile_stairs','deepslate_tile_slab'])&bld; ry=np.where(rf.any(0),np.argmax(rf,0),999); near=ND.minimum_filter(ry,7); gab=np.zeros(V.shape,bool)
    for y in range(H): gab[y]=(y>near)&(y>g+7)
    tall=wall|frame|pane0; run=np.zeros(V.shape,int)
    for y in range(1,H): run[y]=np.where(tall[y],run[y-1]+1,0)
    for y in range(H-2,-1,-1): run[y]=np.where(tall[y]&tall[y+1],run[y+1],run[y])
    drum=ND.binary_dilation((run>=16).any(0),iterations=2); gab[:]=0   # 박공도 회벽으로 통일(독립 검토: 고르는 식이 얼룩을 만듦)
    if mode=='가':
        m=wall&~gab&(ND.uniform_filter(bld.astype(float),(0,3,3))>.12); V[m]=R('white_terracotta'); V[wall&gab]=R('spruce_planks')
        swap(frame,lambda n,p:R('stripped_dark_oak_log',**p))
        if ROOF[roof]:
            a,full=ROOF[roof]; swap((np.char.startswith(N.astype(str),'deepslate_tile')&bld),lambda n,p:R(full) if n=='deepslate_tiles' else (R('spruce_fence',**{k:('false' if k!='waterlogged' else p[k]) for k in('north','south','east','west','waterlogged')}) if a=='spruce' else R({'brick':'brick_wall','mud_brick':'mud_brick_wall'}.get(a,'prismarine_wall'),**p)) if n.endswith('_wall') else R(a+n[len('deepslate_tile'):],**p))
        up=np.zeros(V.shape,bool); up[g+7:]=1; ed=up&bld&np.isin(N,['stone_brick_stairs','stone_brick_slab'])&ND.binary_dilation(rf,iterations=4)
        vr=np.zeros(V.shape,int); fb=(N=='stone_bricks')&bld
        for y in range(1,H): vr[y]=np.where(fb[y],vr[y-1]+1,0)
        for y in range(H-2,-1,-1): vr[y]=np.where(fb[y]&fb[y+1],vr[y+1],vr[y])
        chim=np.zeros(V.shape,bool)                                   # 굴뚝: 모닥불 바로 밑으로 이어진 돌 기둥
        for y,z,x in np.argwhere(N=='campfire'):
            St=lambda yy,a,c: any(t in N[yy,a,c] for t in('stone_brick','cobblestone','andesite'))
            t=next((yy for yy in range(y-1,y-4,-1) if St(yy,z,x)),None)
            if t is None: continue
            for a,c in((z,x),(z+1,x),(z-1,x),(z,x+1),(z,x-1),(z+1,x+1),(z+1,x-1),(z-1,x+1),(z-1,x-1)):
                if St(t,a,c): chim[max(t-14,0):t+1,a,c]=1
        V[fb&up&(vr<6)&~chim&ND.binary_dilation(rf,iterations=4)]=R('dark_oak_planks')
        swap(ed,lambda n,p:R('dark_oak'+n[len('stone_brick'):],**p))
    else:
        pass
    sb=(N=='stone_bricks')&bld&(V==w.V); low=np.zeros(V.shape,bool); low[:g+4]=1
    sb0=sb; sb=sb&face   # 이끼·금은 바깥 면만
    V[sb&low&(q2>.80)]=R('mossy_stone_bricks'); V[sb&(q2<.13)]=R('cracked_stone_bricks'); sb=sb0
    # 덧창·창턱
    pane=(N=='glass_pane')&bld; add={}; W=lambda y,z,x:0<=y<H and 0<=z<Z and 0<=x<X; done=0
    for d,(dx,dz) in D.items():
        tx,tz=(1,0) if dz else (0,1)
        cols={}
        for y,z,x in np.argwhere(pane&sh(out,-dz,-dx)): cols.setdefault((z,x),[]).append(int(y))
        for (z,x),ys in cols.items():
            ys.sort(); runs=[]; 
            for y in ys:
                if runs and runs[-1][-1]==y-1: runs[-1].append(y)
                else: runs.append([y])
            for r in runs:
                if len(r)>3: continue
                wide=[0,0]
                for s,sg in enumerate((-1,1)):
                    a,c=z+sg*tz,x+sg*tx
                    if not W(r[0],a,c) or pane[r[0],a,c]: wide[s]=1; continue
                    ok=all((wall|frame|sb)[y,a,c] and out[y,a+dz,c+dx] and not rf[max(y-1,0):y+2,a+dz,c+dx].any() for y in r) and not any((y,a+dz,c+dx) in add for y in r)
                    two=a+sg*tz,c+sg*tx
                    if ok and W(r[0],*two) and pane[r[0],two[0],two[1]] and sg>0: ok=False   # 창 사이가 한 칸이면 한쪽 창 것만
                    if ok and W(r[0],a+dz+sg*tz,c+dx+sg*tx) and solid[r[0],a+dz+sg*tz,c+dx+sg*tx]: ok=False   # 안쪽 구석
                    if ok:
                        for y in r: add[y,a+dz,c+dx]=R(shut+'_trapdoor',facing=d,half='bottom',open='true',powered='false',waterlogged='false')
                y=r[0]-1
                if W(y,z+dz,x+dx) and out[y,z+dz,x+dx] and solid[y,z,x] and y>g+1 and not out[y,z,x]:
                    add[y,z+dz,x+dx]=R('dark_oak_trapdoor' if mode=='가' else 'spruce_trapdoor',facing=d,half='top',open='false',powered='false',waterlogged='false'); done+=1
                    if mode=='가' and done%2==0 and out[y+1,z+dz,x+dx]: add[y+1,z+dz,x+dx]=R(('potted_red_tulip','potted_azure_bluet','potted_dandelion','potted_fern')[done//2%4])
    # 한쪽만 달린 덧창은 뗌
    while True:
        rm=set()
        for d,(dx,dz) in D.items():
            f=pane&sh(out,-dz,-dx); lb3,k3=ND.label(f)
            for c,sl in enumerate(ND.find_objects(lb3),1):
                p=np.argwhere(lb3[sl]==c)+[q.start for q in sl]; tz,tx=(0,1) if dz else (1,0); ax=2 if dz else 1; lo,hi=p[:,ax].min(),p[:,ax].max(); ln=p[0][1 if dz else 2]
                S=[]
                for e in(lo-1,hi+1):
                    S.append([(y,ln+dz,e) if dz else (y,e,ln+dx) for y in range(p[:,0].min(),p[:,0].max()+1)])
                h=[[t for t in u if t in add and io.REG.props[add[t]].get('open')=='true'] for u in S]
                if bool(h[0])!=bool(h[1]): rm|=set(h[0]+h[1])
        if not rm: break
        for t in rm: add.pop(t,None)
    # 둥근 탑 몸통 띠: 바닥 높이마다 뼈대 고리, 맨 위 받침돌
    for y in range(g+4,H-3):
        fl=(N[y]=='spruce_planks')&bld[y]
        if fl.sum()<16: continue
        lb2,k2=ND.label(wall[y]|frame[y]|sb[y])
        for z,x in np.argwhere(wall[y]&ND.binary_dilation(fl,iterations=3)&drum): V[y,z,x]=R('dark_oak_planks' if mode=='가' else 'stripped_spruce_log',**({} if mode=='가' else {'axis':'y'}))
    door=np.char.endswith(N.astype(str),'_door'); near_d=ND.binary_dilation(door,np.ones((3,3,3)))|ND.binary_dilation(door,ND.generate_binary_structure(3,1),iterations=2)
    ov=np.cumsum((bld&~np.char.endswith(N.astype(str),'lantern'))[::-1],0)[::-1]; ov=np.vstack([ov[1:],np.zeros((1,Z,X),int)])>0; roofed=ND.uniform_filter(ov.astype(float),(0,3,3))>.999   # 현관·처마 깊숙한 곳
    for (y,z,x),i in add.items():
        if near_d[y,z,x] or not N[y,z,x].endswith('air') or roofed[y,z,x]: continue
        if w.V[y,z,x]==w.V[-1,0,0] or out[y,z,x]: V[y,z,x]=i
    return V
class Mem:
    def __init__(s,w,V): s.V=V; s.o=w.o; s.sh=V.shape
