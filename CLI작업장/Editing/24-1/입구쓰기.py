"""사당 입구를 정본 지형에 앉힌 칸 목록과 그림. 인자: 번호 → 입구_<번호>.json, Preview/24-1/입구_<번호>.png. 자리(번호) 는 원판·돌아올 자리도 줌"""
from 사당겉 import *; import importlib; from scipy import ndimage as ND; C=importlib.import_module('12-13_공통')
from 원본모음 import D as SRC; from 배치안 import PLAN; SITE1_OLD=(3231,90,3332)          # 12/24에 놓았던 1호 자리(12/25 옮김)
_RG={'화끈불끈산':'화산','황혼의 숲':'황혼','겨울잠 설원':'설원','바람이 시작하는 곳':'고원','텁터비사막':'사막','꾸벅나른숲':'엘프','가운데 들':'들판','산들바람언덕':'언덕','쌍둥이 산':'쌍둥이','그믐달 늪':'늪'}; _OWN={7:'붉은사막',17:'버섯',9:'녹슨섬',22:'개울',13:'협곡',14:'꽃섬'}
SITE={k:(*v[:3],_OWN.get(k) or _RG[v[3]]) for k,v in sorted(PLAN.items())}
FLIP=(1,9,10)          # 남쪽이 오르막이라 문을 북쪽(바다 쪽)으로 돌린 곳. 겉모습에 방향 있는 블록이 없어 뒤집기만 하면 됨
WIDE=(1,3,5,7,9,10,14,17,18,22,27,28,35)          # 비탈진 곳은 42칸까지 넓게 섞음
RET={13:11.5}          # 문에서 돌아올 자리까지(기본 13.5): 13호는 앞이 벼랑
YAW={13:-90}          # 돌아왔을 때 보는 쪽: 13호는 벼랑 대신 동쪽 길을 봄
def 자리(k,m=None):
    sx,sy,sz,p=SITE[k]; zf=(m or ga('파랑',p)).zf; r=RET.get(k,13.5); y_=YAW.get(k,0); return (sx+.5,sy+2,sz-zf-1.0,sx+.5,sy,sz-zf-r+1.0,180) if k in FLIP else (sx+.5,sy+2,sz+zf+2.0,sx+.5,sy,sz+zf+r,y_)
def main(k,view=True):
    sx,sy,sz,p=SITE[k]; m=ga('파랑',p); N_=48 if k in WIDE else 36; Y0,Y1=30,(72 if k==17 else 40); BK=W/'백업/15-1/24-1_사당입구_전/region' if k==2 else SRC; V=C.load_box(BK,sx-N_,sx+N_+1,sz-N_,sz+N_+1,sy-Y0,sy+Y1); W0=V.copy(); NOW=V.copy(); nm=np.array(io.REG.names); gr=np.isin(nm,('grass_block','dirt','coarse_dirt','podzol','stone','andesite','gravel','moss_block','rooted_dirt','tuff')+(() if k==2 else ('sand','red_sand','snow_block','mud','packed_mud','mycelium','deepslate','sandstone','red_sandstone','granite','diorite','cobbled_deepslate','smooth_basalt','basalt','blackstone','calcite','magma_block','clay','dirt_path')))|(np.array([n.endswith('terracotta') for n in nm])&(k!=2)); G=gr[V]; fz=-1 if k in FLIP else 1; no=~G.any(0); top=np.where(no,0,len(V)-1-np.argmax(G[::-1],0))          # 배열 줄 번호
    z,x=np.mgrid[-N_:N_+1,-N_:N_+1]; rad=np.hypot(x,(z-fz)); rg_=np.random.default_rng(900+k); nz=lambda s:(lambda a:a/a.std())(ND.gaussian_filter(rg_.normal(size=x.shape),s)); rad0=rad; rad=rad+np.clip(nz(6)*4.5+nz(2.5)*1.2,-9,9)*np.clip((rad-17)/5,0,1);          # 섞는 테두리를 흔들어 둥근 층계가 안 되게
    w=np.clip((42-rad)/22 if k in WIDE else (34-rad)/14 if k in(12,17) else (28-rad)/8,0,1); w=w*w*(3-2*w); base=Y0-1; far=rad0>=N_-1.5; t=np.rint(top*(1-w)+base*w+nz(3)*.45*np.clip(w*(1-w)*4,0,1)).astype(int); 
    if k==17: cut=np.rint(base+np.clip(rad0+nz(5)*1.6-20,0,None)*1.55+np.clip(rad0-28,0,None)*1.1+nz(2)*.5).astype(int); w=np.clip((28-rad)/8,0,1); w=w*w*(3-2*w); t=np.where((top>base+2),np.minimum(top,np.maximum(cut,base)),np.rint(top*(1-w)+base*w)).astype(int)          # 산비탈 발치: 둥글게 섞지 않고 원래 비탈과 비슷한 기울기로 깎음
    t[no|far]=top[no|far]; nms=np.array([q.split(':')[-1] for q in io.REG.names]); trl=np.isin(nms[np.take_along_axis(V,top[None],0)[0]],('coarse_dirt','dirt_path')) if k in(8,18,29) else np.zeros(t.shape,bool); t[trl]=top[trl]; clf=(np.abs(top-base)>9) if k in(5,13) else np.zeros(t.shape,bool); t[clf]=top[clf]; g,d,air=R('grass_block',snowy='false'),R('dirt'),R('air'); foot=np.zeros(t.shape,bool)
    S=m.V[m.Y0-1:,::fz]; o=N_-m.X; MM=np.full((S.shape[0],2*N_+1,2*N_+1),air); MM[:,o:o+2*m.Z+1,o:o+2*m.X+1]=S; foot=(MM[1:]!=air).any(0)

    LG=np.array([n.split(':')[-1].endswith(('_log','_wood','_stem','_hyphae','_fence','_stairs','_slab','_wall','bricks','planks')) or 'mushroom_block' in n or 'copper' in n for n in io.REG.names]); LV=np.array([n.split(':')[-1].endswith('_leaves') or n.split(':')[-1] in('vine','bee_nest') for n in io.REG.names]); ab=np.arange(len(V))[:,None,None]>top[None]
    if k!=2: tr=ND.binary_dilation((LG[V]&ab&(np.arange(len(V))[:,None,None]<top[None]+4)).any(0),np.ones((3,3)))&~foot; t[tr]=top[tr]          # 나무 밑 땅은 그대로
    wt=np.isin(nms,('water','lava','ice','lily_pad','seagrass','tall_seagrass')); wq=ND.binary_dilation((wt[V]&ab).any(0),iterations=2)&~foot; t[wq]=top[wq]          # 물가는 그대로
    pin=trl|wq|clf          # 그대로 둔 땅(길·물가·절벽·나무 밑)과 고른 땅을 다섯 칸에 걸쳐 비스듬히 이음. 사당 바로 둘레는 고른 땅이 먼저
    if k!=2: pin|=tr
    if k in(16,17): cb=np.array(['cobblestone' in q for q in nms]); road=ND.binary_dilation((cb[V]&ab&(np.arange(len(V))[:,None,None]<top[None]+3)).any(0)|cb[np.take_along_axis(V,top[None],0)[0]],np.ones((3,3)))&~foot; pin|=road; t[road]=top[road]
    if k!=2:
        s1=np.clip((ND.distance_transform_edt(~pin))/6,0,1); s2=np.clip(1-(ND.distance_transform_edt(~foot)-1)/4,0,1); soft_=np.maximum(s1,s2); soft_[pin]=0; t=np.rint(top+(t-top)*soft_).astype(int)
    # 사당에 닿는 작은 나무는 줄기째 걷음
    lb,nl=ND.label(LG[V]&ab,np.ones((3,3,3))); fd=ND.binary_dilation(foot,iterations=2); sz_=np.bincount(lb.ravel()); hit=np.unique(lb[:, fd]); hit=hit[(hit>0)]; hit=[h for h in hit if sz_[h]<160]; V[np.isin(lb,hit)]=air; print('걷은 나무',len(hit))
    for j,i in np.argwhere((t!=top)|foot):
        a,b=top[j,i],t[j,i]
        if k!=2: g=W0[a,j,i]; d=W0[a-1,j,i]; d=d if gr[d] else R('stone')
        if b>a: V[a:b,j,i]=d
        if a!=b: V[b,j,i]=g
        if b>a and not foot[j,i]: V[b+1:b+4,j,i][[not any(q in io.REG.names[v] for q in('leaves','log','wood')) for v in V[b+1:b+4,j,i]]]=air
        if b<a or foot[j,i]: q=V[b+1:,j,i]; q[(~(LG[q]|LV[q])) if k!=2 and not foot[j,i] else np.ones(len(q),bool)]=air
        if a!=b and not foot[j,i]:       # 풀·꽃을 새 높이에 다시 심음
            for q in(1,2):
                v=W0[a+q,j,i]
                if io.REG.names[v].split(':')[-1] in('cornflower','short_grass','tall_grass','wildflowers','bush','fern','large_fern','poppy','dandelion','azure_bluet','oxeye_daisy','snow','dead_bush','short_dry_grass','tall_dry_grass','leaf_litter','pink_petals','brown_mushroom','red_mushroom','moss_carpet','pale_moss_carpet','firefly_bush','allium','lily_of_the_valley','blue_orchid','torchflower','sweet_berry_bush','cactus_flower'): V[b+q,j,i]=v
                else: break
    g,d=R('grass_block',snowy='false'),R('dirt')
    if k!=2: d=next((q for q in [V[Y0-3,N_,N_]] if gr[q]),d)
    # 얇아진 땅 밑 굴을 메움: 바뀐 열은 잔디 밑 여섯 칸을 흙·돌로
    void=np.isin(np.array(io.REG.names),('minecraft:air','minecraft:cave_air','air','cave_air')); st=R('stone')
    for j,i in np.argwhere((t!=top)|foot):
        b=t[j,i]
        for q in range(1,7):
            if b>=q and void[V[b-q,j,i]]: V[b-q,j,i]=d if q<3 else st
    nm2=np.array([q.split(':')[-1] for q in io.REG.names]); lv=np.array([n.endswith('_leaves') for n in nm2]); lg=np.array([n.endswith(('_log','_wood')) for n in nm2]);
    cut_=lg[W0]&~lg[V]
    if cut_.any(): _,ix=ND.distance_transform_cdt(~lg[W0],'taxicab',return_indices=True); V[lv[V]&cut_[tuple(ix)]]=air          # 가장 가까운 줄기가 베인 잎은 함께 걷음
    n0=0          # 둘레 32칸 안, 바닥 높이 위로 드러날 수 있는 굴은 모두 메움
    for j,i in np.argwhere(rad<32):
        b=t[j,i]
        for y in range(Y0-1,b):
            if void[V[y,j,i]]: V[y,j,i]=d if b-y<3 else st; n0+=1
    print('메운 굴 칸',n0)
    Q_=MM[1:]; k_=Q_!=air; h=min(len(Q_),len(V)-Y0); V[Y0:Y0+h][k_[:h]]=Q_[:h][k_[:h]]; k0=~np.isin(MM[0],(g,air)); V[Y0-1][k0]=MM[0][k0]; under=foot&(Q_[0]!=air); V[Y0-1][under&~k0]=d
    if cut_.any():          # 나무를 걷은 뒤 공중에 남은 토막·잎
        sl=~np.isin(np.array([q.split(':')[-1] for q in io.REG.names]),('air','cave_air','water','lava'))[V]; lb,_n=ND.label(sl,np.ones((3,3,3))); keep=np.unique(np.r_[lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()]); V[sl&~np.isin(lb,keep)&(lv[V]|lg[V])]=air
    # 마무리: 새로 드러난 흙 옆면은 돌(설원은 눈), 받침이 흙이 아닌 풀·꽃은 걷음
    K2=np.array([q.split(':')[-1] for q in io.REG.names]); av=np.isin(K2,('air','cave_air','snow','short_grass','fern','large_fern','bush','leaf_litter','tall_grass','short_dry_grass','tall_dry_grass'))|np.array([q.endswith('_carpet') for q in K2]); Av=av[V]; side=np.zeros(V.shape,bool); side[:,1:]|=Av[:,:-1]; side[:,:-1]|=Av[:,1:]; side[:,:,1:]|=Av[:,:,:-1]; side[:,:,:-1]|=Av[:,:,1:]
    dirt=np.isin(K2,('dirt','coarse_dirt','rooted_dirt'))[V]; up=np.zeros(V.shape,bool); up[:-1]=Av[1:]; fx=dirt&side&~up&(V!=W0)
    if p=='설원': V[fx]=R('snow_block')
    else: dp=np.zeros(V.shape,bool); dp[:-2]=~Av[2:]&~Av[1:-1]; V[fx&dp]=st
    PL=np.isin(K2,('cornflower','short_grass','tall_grass','wildflowers','bush','fern','large_fern','poppy','dandelion','azure_bluet','oxeye_daisy','dead_bush','short_dry_grass','tall_dry_grass','leaf_litter','pink_petals','brown_mushroom','red_mushroom','firefly_bush','allium','lily_of_the_valley','blue_orchid','torchflower','sweet_berry_bush','cactus_flower','lilac','rose_bush','peony','sunflower','orange_tulip','pink_tulip','red_tulip','white_tulip','snow','moss_carpet','pale_moss_carpet')); HARD=np.isin(K2,('smooth_basalt','polished_deepslate','deepslate_tiles','polished_andesite','andesite_slab','air',PAL[p][0],PAL[p][1]))|(K2==PAL[p][2]); fz2=ND.binary_dilation(foot,iterations=2)
    for _ in(0,1): bad=np.zeros(V.shape,bool); bad[1:]=PL[V[1:]]&HARD[V[:-1]]&fz2[None]; V[bad]=air
    if k==35:          # 눈밭이 끊긴 자리: 눈을 덧깔아 서쪽 설원과 이음. 가장자리는 흩뿌려 옅어짐
        pr_=np.clip((40+nz(6)*4-rad0-np.maximum(x,0)*.25)/14,0,1); rr_=rg_.random(x.shape); K3=np.array([q.split(':')[-1] for q in io.REG.names]); sno=R('snow',layers='1'); gs=R('grass_block',snowy='true'); n1=0
        for j,i in np.argwhere((rr_<pr_)&~foot):
            b=t[j,i]
            if b+3<len(V) and K3[V[b,j,i]] in('grass_block','dirt','stone','coarse_dirt') and K3[V[b+1,j,i]] in('air','short_grass','fern','bush','short_dry_grass','leaf_litter') and K3[V[b+2,j,i]]=='air' and not(K3[V[b+1,j,i]]!='air' and rr_[j,i]*7%1<.3):
                V[b+1,j,i]=sno; n1+=1
                if K3[V[b,j,i]]=='grass_block': V[b,j,i]=gs
        print('덧깐 눈',n1)
    ch=np.argwhere(V!=NOW); K=io.REG.keys; out=[dict(x=int(sx-N_+c[2]),y=int(sy-Y0+c[0]),z=int(sz-N_+c[1]),전=K[NOW[tuple(c)]],후=K[V[tuple(c)]]) for c in ch]; json.dump(out,open(f'입구_{k}.json','w',encoding='utf8'),ensure_ascii=False)
    nn=np.array([q.split(':')[-1] for q in io.REG.names]); a0,b0=nn[NOW],nn[V]; lost={}
    for q,c in zip(*np.unique(a0[(a0!=b0)&(np.arange(len(V))[:,None,None]>top[None])],return_counts=True)):
        if q!='air': lost[str(q)]=int(c)
    print(k,'땅 위에서 없어진 것',dict(sorted(lost.items(),key=lambda e:-e[1])[:12])); a=자리(k,m); fy=int(a[4])-sy+Y0; col=V[fy:fy+2,int(a[5]-.5)-sz+N_,int(a[3]-.5)-sx+N_]; dc=V[a[1]-sy+Y0-1:a[1]-sy+Y0+2,int(np.floor(a[2]))-sz+N_,N_]
    assert V.shape==(Y0+Y1,2*N_+1,2*N_+1),V.shape; print(k,'바뀌는 칸',len(out),'원판',a[:3],'돌아올 자리',a[3:6],[nm[q] if q<len(nm) else '?' for q in col],'원판 아래·위',[io.REG.names[q] for q in dc],'지형만 바뀐 열',int((t!=top).sum()))
    if view:
        for tag,VV,e,l in(('뒤',V,(13,10,44),(0,10,0)),('걸어서',V,(5,3.6,27),(0,8,0)),('북1',V,(-19,5,-12),(-11,1.5,-23)),('북2',V,(13,5,-14),(2,2,-25)))[:4 if k==2 else 2]:
            q=M(X=N_,Z=N_,Y0=Y0,Y1=Y1,ground=False); q.V=VV[:,::fz].copy(); I=shot(q,e,l,size=(700,600) if k==2 else (420,360),fov=55 if tag=='뒤' else 72,sun=(.7,.55,.75)); I.save(W/f'Preview/24-1/입구_{k}_{tag}.png')
if __name__=='__main__': main(int(sys.argv[1]),len(sys.argv)<3)
