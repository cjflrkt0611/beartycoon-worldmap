"""33-0 마술학원 밑동을 땅과 잇는 안. 인자 가|나 → 합_학원땅_<안>.npz + 그림. 건물 블록은 한 칸도 안 바꿈"""
from 도구 import *; k=sys.argv[1]; b=(1690,1910,4700,4940,-24,110); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; X0,Y0,Z0=O; H,Z,X=V.shape; n=names(A); T=TT
ROCK=['stone','andesite','granite','diorite','tuff','deepslate','copper_ore','iron_ore','coal_ore','gravel','dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','clay','sand','calcite','dripstone_block','moss_block','smooth_basalt','cobblestone','mossy_cobblestone']
air=(T['air']|T['plant'])[A]; tree=T['tree'][A]; wat=T['fluid'][A]; nat=np.isin(n,ROCK); art=~(air|tree|wat|nat); zz,xx=np.mgrid[b[2]:b[3],b[0]:b[1]].astype(np.float32); rn=np.random.default_rng(6)
def nz(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).normal(0,1,(Z,X)),s); return a/a.std()
sol=nat|art; ol,_=ND.label(~sol); out=ol==ol[-1,0,0]; first=np.argmax(out,0); gl=first-1                      # 아래에서 첫 빈칸 = 진짜 땅
col=np.arange(Z)[:,None],np.arange(X)[None,:]; surf=nat[(gl.clip(0),)+col]; Y=np.arange(H)[:,None,None]
fill=nat.copy()
for y in range(H):
    f=ND.binary_fill_holes(nat[y]); q=f&~nat[y]; lb,m=ND.label(q)
    if m: s=np.bincount(lb.ravel()); s[0]=9**9; fill[y]|=s[lb]<2600
run=np.where((~fill).any(0),np.argmax(~fill,0),H)-1; top=np.maximum(run,gl); src=np.where(surf,np.minimum(top,40-Y0),gl).astype(float); src[~surf]=-99
# 건물 발치 = 낮은 턱의 근원
low=np.where(art.any(0),np.argmax(art&(Y>gl-3),0),999); foot=art.any(0)&(low<=gl+6)&(low>=0); fd=ND.distance_transform_edt(~foot)
rib=nz(5.5,1)*.8+nz(2.4,2)*.3; sl=np.clip(2.5+rib*.9,1.6,4.6); H1=gl.astype(float).copy(); R=20
for dz in range(-R,R+1):
    for dx in range(-R,R+1):
        d=np.hypot(dx,dz)
        if 0<d<=R:
            s=np.full((Z,X),-99.); s[max(0,dz):Z+min(0,dz),max(0,dx):X+min(0,dx)]=src[max(0,-dz):Z+min(0,-dz),max(0,-dx):X+min(0,-dx)]; H1=np.maximum(H1,s-sl*d-.6)
sk=np.clip(4.2+rib*2.2-fd*np.clip(1.15+nz(3,4)*.25,.7,1.8),0,8); H1=np.maximum(H1,gl+sk*(fd<12)) if k=='가' else H1
# 창·문·난간·바닥길을 묻지 않게
det=art&(np.char.endswith(n,'_stairs')|np.char.endswith(n,'_slab')|np.char.endswith(n,'_door')|np.char.endswith(n,'_trapdoor')|np.char.endswith(n,'pane')|np.char.endswith(n,'_glass')|np.char.endswith(n,'_fence')|np.char.endswith(n,'lantern')|np.isin(n,['iron_bars','torch','wall_torch','glass','ladder']))
dl=np.where(det.any(0),np.argmax(det&(Y>=gl-1),0),999); dl=np.where((det&(Y>=gl-1)).any(0),dl,999); H1=np.minimum(H1,np.maximum(ND.minimum_filter(dl,7)-2,gl))
road=~surf&~foot; road|=np.isin(n[(gl.clip(0),)+col],['dirt_path','stone_bricks','cobblestone_slab','polished_andesite']); ok=surf&~art.any(0)|surf&(np.where(art.any(0),np.argmax(art&(Y>gl),0),999)>gl+7); ok&=~ND.binary_dilation(road,iterations=2)
wc=wat.any(0); ok&=~ND.binary_dilation(wc,iterations=1); ok&=~((xx>=1764)&(xx<=1808)&(zz>=4764)&(zz<=4852)); ok[:6]=ok[-6:]=False; ok[:,:6]=ok[:,-6:]=False
way=np.zeros((Z,X),bool); w_=np.load('_학원길.npy'); way[w_[:,1]-Z0,w_[:,0]-X0]=True; way=ND.distance_transform_edt(~way)<=np.clip(2.1+nz(3,41)*1.1,1.45,4.5); ok&=~way    # 지금 걸어 들어가는 길은 폭 3↑ 골짜기로 남김
tr=tree.any(0); ok&=~ND.binary_dilation(tr&(np.where(tr,np.argmax(tree,0),999)<=gl+2),iterations=1); core=((src>gl+2)|foot|(art.any(0)&~road))&~way
if k=='가':
    H1=np.minimum(H1,gl+27); off=nz(6,21)*3.0; stp=7.; q=(H1+off)/stp; fr=q-np.floor(q); H1=np.maximum(np.where(H1>gl+1.5,stp*(np.floor(q)+np.clip((fr-.5)/.5,0,1)**.7)-off,H1),gl)   # 바위 턱
    L=np.where(ok,ND.gaussian_filter(H1,.45),np.where(core,1e3,gl)); L=np.maximum(L,gl)
    for _ in range(40):                                # 막힌 데로 갈수록 저절로 낮아지게
        P_=np.pad(L,1,mode='edge'); m_=np.minimum.reduce([P_[:-2,1:-1],P_[2:,1:-1],P_[1:-1,:-2],P_[1:-1,2:]])+4.0; L2=np.where(ok,np.maximum(np.minimum(L,m_),gl),L)
        if np.abs(L2-L).max()<.01: break
        L=L2
    H1=L
G=np.where(ok,np.round(H1),gl).astype(int); G=np.minimum(G,H-3)
PAL=[['stone','andesite','stone','andesite','tuff'],['andesite','stone','cobblestone','andesite','mossy_cobblestone'],['granite','andesite','stone','granite','tuff']]; n1,n2=nz(3.5,7),nz(1.2,8)
n3=ND.gaussian_filter(np.random.default_rng(31).normal(0,1,(H,Z,X)),(1.0,2.2,2.2)); n3/=n3.std(); n4=ND.gaussian_filter(np.random.default_rng(32).normal(0,1,(H,Z,X)),.8); n4/=n4.std()
def rock(y,i,j):
    q=n3[y,i,j]+.35*np.sin((y+n2[i,j]*2)*.8)
    if n4[y,i,j]>2.0: return 'mossy_cobblestone' if n2[i,j]>0 else 'cobblestone'
    return 'andesite' if q>.45 else 'tuff' if q<-1.15 else 'stone'
if k=='가':
    gy=ND.gaussian_filter(G.astype(float),.8); st=np.hypot(*np.gradient(gy)); add=G>gl
    for i,j in np.argwhere(add):
        for y in range(gl[i,j],G[i,j]+1):
            if air[y,i,j] or y==gl[i,j]: V[y,i,j]=B.id(rock(y,i,j))
        if st[i,j]<1.5+.3*n2[i,j] and air[G[i,j]+1,i,j] and V[G[i,j],i,j]!=A[G[i,j],i,j]: V[G[i,j],i,j]=B.id('moss_block' if n2[i,j]>1.3 else 'grass_block')
    near=ND.distance_transform_edt(~(add|foot))      # 매끈한 풀 비탈에 바위 드러내기
    ex=ok&~add&(near<34)&(nz(3,11)+st*.55-near/26>.62)&nat[(gl,)+col]
    for i,j in np.argwhere(ex):
        for y in range(max(gl[i,j]-2,0),gl[i,j]+1): V[y,i,j]=B.id(rock(y,i,j))
    c=0                                               # 굴러 내린 바위
    for t in range(900):
        if c>=70: break
        i,j=rn.integers(8,Z-8),rn.integers(8,X-8); r=rn.uniform(1,2.7)
        if not ok[i,j] or not 2<near[i,j]<30 or not ok[i-3:i+4,j-3:j+4].all() or rn.random()<near[i,j]/45: continue
        c+=1; cy=G[i,j]+r*.3; rr=int(r+2)
        for a in range(-rr,rr+1):
            for e in range(-rr,rr+1):
                for y in range(-rr-1,rr+1):
                    if (a/1.15)**2+(e*1.0)**2+(y*1.25)**2<=(r+rn.normal(0,.16))**2:
                        u=int(round(cy+y)); 
                        if 0<=u<H and air[u,i+a,j+e] and V[u,i+a,j+e]!=0 and (T['air']|T['plant'])[V[u,i+a,j+e]]: V[u,i+a,j+e]=B.id(rock(u,i+a,j+e))
    print('굴러 내린 바위',c)
    def topy(i,j): return int(np.argmax((T['air']|T['plant'])[V[gl[i,j]:,i,j]])+gl[i,j]-1)
    done=[]; sp=0                                     # 턱에 선 작은 가문비와 덤불
    for t_ in range(6000):
        if sp>=30: break
        i,j=rn.integers(10,Z-10),rn.integers(10,X-10)
        if not ok[i-1:i+2,j-1:j+2].all() or not 1.5<near[i,j]+2*add[i,j]<26 or fd[i,j]<4.5 or any((i-a)**2+(j-c_)**2<64 for a,c_ in done): continue
        y=topy(i,j)
        if nx(V[y,i,j]) not in('grass_block','moss_block') or y+16>=H or not air[y+1:y+13,i-2:i+3,j-2:j+3].all(): continue
        done.append((i,j)); sp+=1; h=int(rn.integers(6,11))
        if sp%3==0:
            for a in range(-2,3):
                for e in range(-2,3):
                    for u in range(0,3):
                        if a*a+e*e+2.2*u*u<4.2+rn.normal(0,.8) and V[y+1+u,i+a,j+e]==AIR: V[y+1+u,i+a,j+e]=B.id('spruce_leaves')
            V[y+1,i,j]=B.id('spruce_log'); continue
        for u in range(1,h+1): V[y+u,i,j]=B.id('spruce_log')
        for u in range(2,h+3):
            r=max(.6,(h+3-u)*.36*(1.15 if u%2 else .72)); 
            for a in range(-3,4):
                for e in range(-3,4):
                    if a*a+e*e<=r*r+.3 and V[y+u,i+a,j+e]==AIR: V[y+u,i+a,j+e]=B.id('spruce_leaves')
    print('나무·덤불',sp)
    q2=(T['air']|T['plant'])[V]                       # 턱에 풀·덤불
    for i,j in np.argwhere(ok&(near<32)):
        y=np.argmax(q2[gl[i,j]:,i,j])+gl[i,j]-1
        if nx(V[y,i,j]) in('grass_block','moss_block') and V[y+1,i,j]==AIR and rn.random()<.24: V[y+1,i,j]=B.id(['short_grass','fern','short_grass','moss_carpet','azalea','short_grass'][rn.integers(6)])
else:                                                 # 나: 다듬은 돌 기단 두 단
    for lv,(d0,hh) in enumerate(((5.5,2),(2.6,5))):
        m=ok&(fd<=d0)&(fd>0); ref=ND.maximum_filter(np.where(foot,gl,-99),13); tp=np.minimum(np.minimum(ref,gl+9)+hh-2,np.maximum(ND.minimum_filter(dl,7)-2,gl)); ed=m&~ND.binary_erosion(ok&(fd<=d0)|foot)
        for i,j in np.argwhere(m):
            for y in range(gl[i,j]-1,int(tp[i,j])+1):
                if air[y,i,j] or y<=gl[i,j]: V[y,i,j]=B.id(('stone_bricks' if y<tp[i,j] else 'polished_andesite') if (i+j)%7 or not ed[i,j] else 'chiseled_stone_bricks')
V[:]=orphan(V,A); ch=V!=A; bad=ch&(art|wat|tree); print('건물·물·나무 바뀜',int(bad.sum())); V[bad]=A[bad]; ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch)); V[(V!=A)&art]=A[(V!=A)&art]; ch=V!=A
s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); s=np.bincount(lb.ravel()); s[0]=0; fl=s26&(lb!=s.argmax())&ch; V[fl]=AIR; d_=np.where(ok,G-gl,0); w_=np.unravel_index(d_.argmax(),d_.shape); print('가장 높아진 곳',w_[1]+X0,w_[0]+Z0,int(d_.max())); print('뜬 칸',int(fl.sum()),'높아진 칸',int((G>gl).sum()),'가장 많이',int((G-gl).max())); lst(f'합_학원땅_{k}',A,V,O)
np.savez_compressed(f'_학원땅_{k}.npz',G=G,gl=gl,ok=ok)
E=[('남동 언덕에서',(1868,4,4918),(1772,28,4860),74),('남서쪽에서',(1712,4,4930),(1762,26,4870),74),('동쪽 물가에서',(1896,2,4822),(1838,20,4806),78),('북동쪽에서',(1886,14,4722),(1836,22,4772),74)]
nm=dict(가='가. 바위 뿌리',나='나. 돌 기단')[k]; eyes(V,O,[(nm+' · '+q[0],)+q[1:] for q in E],f'_학원_{k}.png')
if k=='가': eyes(A,O,[('지금 · '+q[0],)+q[1:] for q in E],'_학원_지금.png')
