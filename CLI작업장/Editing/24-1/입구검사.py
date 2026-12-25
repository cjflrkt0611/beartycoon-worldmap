"""입구를 놓은 뒤 모습 검사(읽기만): 문 앞 땅 높이, 사라지는 지은 블록, 샐 물, 뜬 잎·나무, 바뀌는 높이. 인자: 사당 번호들"""
import sys,json; ks=[int(a) for a in sys.argv[1:]]; sys.argv=['x']; from 입구쓰기 import *; from scipy import ndimage as ND
ART=('planks','brick','stairs','slab','_wall','lantern','door','polished','chiseled','campfire','torch','banner','barrel','chest','carpet','concrete','wool','cut_','pillar','rail','bell','sign','ladder','cobblestone','fence')
def st(s): n,_,q=s.rstrip(']').partition('['); return io.REG.get(n,**dict(e.split('=') for e in q.split(',') if e))
for k in ks:
    sx,sy,sz,p=SITE[k]; R0=48; a=C.load_box(SRC,sx-R0,sx+R0+1,sz-R0,sz+R0+1,sy-34,sy+80); f=json.load(open(f'입구_{k}.json',encoding='utf8')); b=a.copy(); ids={}
    for c in f:
        s=c['후']; ids[s]=ids[s] if s in ids else st(s); b[c['y']-sy+34,c['z']-sz+R0,c['x']-sx+R0]=ids[s]
    nm=np.array([q.split(':')[-1] for q in io.REG.names]); isn=lambda F:np.array([F(n) for n in nm]); art=isn(lambda n:any(q in n for q in ART) and n not in('moss_carpet','pale_moss_carpet')); air=isn(lambda n:n.endswith('air')); wat=isn(lambda n:n in('water','lava')); LG=isn(lambda n:n.endswith(('_log','_wood')) or 'mushroom' in n); LV=isn(lambda n:n.endswith('_leaves')); soft=isn(lambda n:n in('snow','leaf_litter','fern','large_fern','bush','short_grass','tall_grass','short_dry_grass','tall_dry_grass','dead_bush','lilac','dandelion','vine') or n.endswith(('_carpet','_leaves','_log','_wood','_tulip','lily_pad','daisy','bluet'))); ch=a!=b
    lost=art[a]&ch; u,n=np.unique(nm[a[lost]],return_counts=True); pos=np.argwhere(lost); keepart=art[a]&~ch; q=np.argwhere(keepart); near=np.hypot(q[:,2]-R0,q[:,1]-R0) if len(q) else np.array([999])
    # 물: 새로 빈 칸 곁에 물이 있거나, 물 밑·옆이 새로 비었나
    A=air[b]&ch; w=wat[b]; leak=(w&(np.roll(A,1,0)|np.roll(A,1,1)|np.roll(A,-1,1)|np.roll(A,1,2)|np.roll(A,-1,2)))[1:-1,1:-1,1:-1].sum()
    s=~(air[b]|soft[b]|w); top=len(s)-1-np.argmax(s[::-1],0)-34; s0=~(air[a]|soft[a]|wat[a]); t0=len(s0)-1-np.argmax(s0[::-1],0)-34; fz=-1 if k in FLIP else 1; front=[int(top[R0+fz*z,R0-3:R0+4].max())+1 for z in range(20,49,4)]
    # 뜬 나무: 나무·잎 덩어리 가운데 땅에 닿지 않는 새 덩어리
    def 뜬(V):
        solid=~(air[V]|wat[V]); lab,m=ND.label(solid,np.ones((3,3,3))); e=np.unique(np.r_[lab[0].ravel(),lab[:,0].ravel(),lab[:,-1].ravel(),lab[:,:,0].ravel(),lab[:,:,-1].ravel()]); f=solid&~np.isin(lab,e); return f
    f1,f0=뜬(b),뜬(a); fl=f1&~f0; uu,nn=np.unique(nm[b[fl]],return_counts=True)
    lv=LV[b]; lg=LG[b]; d=ND.distance_transform_cdt(~lg,'taxicab') if lg.any() else np.full(b.shape,99); d0=ND.distance_transform_cdt(~LG[a],'taxicab') if LG[a].any() else np.full(b.shape,99); orphan=int((lv&(d>6)&(d0<=6)).sum())
    print(f'{k:2d} 문 앞 높이차(20~48칸) {front} | 사라진 지은 블록 {dict(zip(map(str,u),map(int,n)))} | 남은 지은 것 최단 {near.min():.0f} | 샐 물 {int(leak)} 없어진 물 {int((wat[a]&ch).sum())} | 새로 뜬 {dict(zip(map(str,uu),map(int,nn)))} | 줄기 잃은 잎 {orphan}',flush=True)
    if lost.any() and k in(5,): print('   자리',[(int(x-R0+sx),int(y-34+sy),int(z-R0+sz)) for y,z,x in pos[:40]])
