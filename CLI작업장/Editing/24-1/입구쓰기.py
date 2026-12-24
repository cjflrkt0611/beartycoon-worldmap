"""사당 입구를 정본 지형에 앉힌 칸 목록과 그림. 인자: 번호 → 입구_<번호>.json, Preview/24-1/입구_<번호>.png. 자리(번호) 는 원판·돌아올 자리도 줌"""
from 사당겉 import *; import importlib; C=importlib.import_module('12-13_공통')
SITE={1:(3231,90,3332,'언덕'),2:(2963,9,2568,'들판'),3:(767,-13,1703,'화산'),4:(1338,-14,1665,'화산'),5:(5417,-10,3211,'사막'),6:(4876,-13,3676,'사막'),7:(4411,56,3232,'붉은사막'),8:(4909,-7,2355,'고원'),9:(2994,6,4378,'녹슨섬'),10:(2688,-3,1489,'황혼'),11:(3825,29,872,'설원'),12:(4645,51,667,'설원'),13:(3246,15,5170,'협곡'),14:(3904,2,5049,'꽃섬'),15:(1525,-10,3168,'엘프'),16:(684,-5,3124,'엘프'),17:(1174,-6,2701,'버섯'),18:(2211,-1,3816,'쌍둥이'),19:(1990,-9,3976,'늪'),20:(2309,-13,4348,'늪')}
def 자리(k,m=None): sx,sy,sz,p=SITE[k]; zf=(m or ga('파랑',p)).zf; return (sx+.5,sy+2,sz+zf+2.0,sx+.5,sy,sz+zf+13.5,0)
def main(k,view=True):
    sx,sy,sz,p=SITE[k]; m=ga('파랑',p); N_=36; Y0,Y1=30,40; BK=W/'백업/15-1/24-1_사당입구_전/region' if k<3 else L.AR; V=C.load_box(BK,sx-N_,sx+N_+1,sz-N_,sz+N_+1,sy-Y0,sy+Y1); W0=V.copy(); NOW=C.load_box(L.AR,sx-N_,sx+N_+1,sz-N_,sz+N_+1,sy-Y0,sy+Y1); nm=np.array(io.REG.names); gr=np.isin(nm,('grass_block','dirt','coarse_dirt','podzol','stone','andesite','gravel','moss_block','rooted_dirt','tuff')+(() if k<3 else ('sand','red_sand','snow_block','mud','packed_mud','mycelium','deepslate','sandstone','red_sandstone','granite','diorite','cobbled_deepslate','smooth_basalt','basalt','blackstone','calcite','magma_block','clay','dirt_path')))|(np.array([n.endswith('terracotta') for n in nm])&(k>2)); G=gr[V]; top=len(V)-1-np.argmax(G[::-1],0)          # 배열 줄 번호
    z,x=np.mgrid[-N_:N_+1,-N_:N_+1]; rad=np.hypot(x,(z-1)); w=np.clip((34-rad)/14 if k in(12,17) else (28-rad)/8,0,1); w=w*w*(3-2*w); base=Y0-1; t=np.rint(top*(1-w)+base*w).astype(int); g,d,air=R('grass_block',snowy='false'),R('dirt'),R('air'); foot=np.zeros(t.shape,bool)
    S=m.V[m.Y0-1:]; o=N_-m.X; MM=np.full((S.shape[0],2*N_+1,2*N_+1),air); MM[:,o:o+2*m.Z+1,o:o+2*m.X+1]=S; foot=(MM[1:]!=air).any(0)
    from scipy import ndimage as ND
    LG=np.array([n.split(':')[-1].endswith(('_log','_wood','_stem','_hyphae','_fence','_stairs','_slab','_wall','bricks','planks')) or 'mushroom_block' in n or 'copper' in n for n in io.REG.names]); LV=np.array([n.split(':')[-1].endswith('_leaves') or n.split(':')[-1] in('vine','bee_nest') for n in io.REG.names]); ab=np.arange(len(V))[:,None,None]>top[None]
    if k>2: tr=ND.binary_dilation((LG[V]&ab&(np.arange(len(V))[:,None,None]<top[None]+4)).any(0),np.ones((3,3)))&~foot; t[tr]=top[tr]          # 나무 밑 땅은 그대로
    for j,i in np.argwhere((t!=top)|foot):
        a,b=top[j,i],t[j,i]
        if k>2: g=W0[a,j,i]; d=W0[a-1,j,i]; d=d if gr[d] else R('stone')
        if b>a: V[a:b,j,i]=d
        if a!=b: V[b,j,i]=g
        if b>a and not foot[j,i]: V[b+1:b+4,j,i][[not any(q in io.REG.names[v] for q in('leaves','log','wood')) for v in V[b+1:b+4,j,i]]]=air
        if b<a or foot[j,i]: q=V[b+1:,j,i]; q[(~(LG[q]|LV[q])) if k>2 and not foot[j,i] else np.ones(len(q),bool)]=air
        if a!=b and not foot[j,i]:       # 풀·꽃을 새 높이에 다시 심음
            for q in(1,2):
                v=W0[a+q,j,i]
                if io.REG.names[v].split(':')[-1] in('cornflower','short_grass','tall_grass','wildflowers','bush','fern','large_fern','poppy','dandelion','azure_bluet','oxeye_daisy','snow','dead_bush','short_dry_grass','tall_dry_grass','leaf_litter','pink_petals','brown_mushroom','red_mushroom','moss_carpet','pale_moss_carpet','firefly_bush','allium','lily_of_the_valley','blue_orchid','torchflower','sweet_berry_bush','cactus_flower'): V[b+q,j,i]=v
                else: break
    g,d=R('grass_block',snowy='false'),R('dirt')
    if k>2: d=next((q for q in [V[Y0-3,N_,N_]] if gr[q]),d)
    # 얇아진 땅 밑 굴을 메움: 바뀐 열은 잔디 밑 여섯 칸을 흙·돌로
    void=np.isin(np.array(io.REG.names),('minecraft:air','minecraft:cave_air','air','cave_air')); st=R('stone')
    for j,i in np.argwhere((t!=top)|foot):
        b=t[j,i]
        for q in range(1,7):
            if b>=q and void[V[b-q,j,i]]: V[b-q,j,i]=d if q<3 else st
    n0=0          # 둘레 32칸 안, 바닥 높이 위로 드러날 수 있는 굴은 모두 메움
    for j,i in np.argwhere(rad<32):
        b=t[j,i]
        for y in range(Y0-1,b):
            if void[V[y,j,i]]: V[y,j,i]=d if b-y<3 else st; n0+=1
    print('메운 굴 칸',n0)
    Q_=MM[1:]; k_=Q_!=air; h=min(len(Q_),len(V)-Y0); V[Y0:Y0+h][k_[:h]]=Q_[:h][k_[:h]]; k0=~np.isin(MM[0],(g,air)); V[Y0-1][k0]=MM[0][k0]; under=foot&(Q_[0]!=air); V[Y0-1][under&~k0]=d
    ch=np.argwhere(V!=NOW); K=io.REG.keys; out=[dict(x=int(sx-N_+c[2]),y=int(sy-Y0+c[0]),z=int(sz-N_+c[1]),전=K[NOW[tuple(c)]],후=K[V[tuple(c)]]) for c in ch]; json.dump(out,open(f'입구_{k}.json','w',encoding='utf8'),ensure_ascii=False)
    nn=np.array([q.split(':')[-1] for q in io.REG.names]); a0,b0=nn[NOW],nn[V]; lost={}
    for q,c in zip(*np.unique(a0[(a0!=b0)&(np.arange(len(V))[:,None,None]>top[None])],return_counts=True)):
        if q!='air': lost[str(q)]=int(c)
    print(k,'땅 위에서 없어진 것',dict(sorted(lost.items(),key=lambda e:-e[1])[:12])); a=자리(k,m); fy=int(a[4])-sy+Y0; col=V[fy:fy+2,int(a[5]-.5)-sz+N_,int(a[3]-.5)-sx+N_]; dc=V[a[1]-sy+Y0-1:a[1]-sy+Y0+2,int(np.floor(a[2]))-sz+N_,N_]
    assert V.shape==(Y0+Y1,2*N_+1,2*N_+1),V.shape; print(k,'바뀌는 칸',len(out),'원판',a[:3],'돌아올 자리',a[3:6],[nm[q] if q<len(nm) else '?' for q in col],'원판 아래·위',[io.REG.names[q] for q in dc],'지형만 바뀐 열',int((t!=top).sum()))
    if view:
        for tag,VV,e,l in(('뒤',V,(13,10,44),(0,10,0)),('걸어서',V,(5,3.6,27),(0,8,0)),('북1',V,(-19,5,-12),(-11,1.5,-23)),('북2',V,(13,5,-14),(2,2,-25)))[:4 if k<3 else 2]:
            q=M(X=N_,Z=N_,Y0=Y0,Y1=Y1,ground=False); q.V=VV.copy(); I=shot(q,e,l,size=(700,600) if k<3 else (420,360),fov=55 if tag=='뒤' else 72,sun=(.7,.55,.75)); I.save(W/f'Preview/24-1/입구_{k}_{tag}.png')
if __name__=='__main__': main(int(sys.argv[1]))
