"""② 절벽 출구 앞 네모난 받침 바위를 바위 등성이로 풀어냄 → 합_출구2손질.npz"""
from 도구 import *; r=np.random.default_rng(77); x0,x1,z0,z1,y0,y1=5392,5490,2246,2316,-16,60; A=rdw(x0,x1,z0,z1,y0,y1); O=(x0,y0,z0); B=Bd(A,O); V=B.V; H,Z,X=V.shape; zz,xx=np.mgrid[z0:z1,x0:x1].astype(float); b=B.id
def ns(k,sh): n=ND.gaussian_filter(r.standard_normal(sh).astype(np.float32),k); return n/n.std()
n1,n2,n4=ns(1.2,(Z,X)),ns(2.6,(Z,X)),ns(3.,V.shape); G=hmap(V,O); t=xx-5438; s=zz-2262
so=lambda:~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
# 등성이: 굴 입에서 남남동으로 굽으며 내려가는 마루, 좌우로 가파름
ux=2.2+np.clip(s,0,60)*.28+2.2*np.sin(s*.13); side=np.abs(t-ux)/(1.15+np.clip(s,0,40)*.02); ridge=33.4-np.clip(s-7,0,99)*.62-np.clip(s-20,0,99)*.35
T=ridge-np.clip(side-3.4,0,99)*1.55+n1*.7+n2*1.5; T=np.where(s<1,-99,T); step=np.round(T/2.0+n2*.4)*2; T=np.where(T<31,step*.65+T*.35,T); T=np.floor(np.minimum(T,33))
SS=so(); cnt=0
nat=np.isin(names(V),['stone','andesite','mossy_cobblestone','cobblestone','tuff','grass_block','dirt','coarse_dirt','moss_block','gravel','granite','diorite'])
# 네모 받침 모서리 깎기: 등성이보다 2칸 넘게 높은 데(굴 입 바로 앞 턱 빼고)
for i,j in np.argwhere((s>5)&(s<26)&(np.abs(t)<16)):
    g=int(G[i,j]); tt=int(T[i,j])
    if g<=34 and g>tt+1 and tt>-15 and g>18:
        k=slice(max(tt,16)+1-y0,g+3-y0); c=V[k,i,j]
        if nat[k,i,j][~(TT['air']|TT['plant'])[c]].all(): V[k,i,j]=AIR; cnt+=1
G=hmap(V,O); f=0
for i,j in np.argwhere((s>=1)&(s<52)&(np.abs(t)<40)):
    g=int(G[i,j]); tt=int(T[i,j]); 
    if tt<=g or g>33 or TT['fluid'][V[g+1-y0,i,j]]: continue
    seg=V[g+1-y0:tt+1-y0,i,j]
    if not (TT['air']|TT['plant'])[seg].all() or TT['art'][V[g-y0,i,j]]: continue
    if nx(V[g-y0,i,j])=='grass_block': V[g-y0,i,j]=b('dirt')
    for y in range(g+1,tt+1): v=n4[y-y0,i,j]; V[y-y0,i,j]=b('mossy_cobblestone' if v>1.5 else 'andesite' if v<-.9 else 'tuff' if v>1.25 else 'stone')
    f+=1
G=hmap(V,O); sl=ND.maximum_filter(G,3)-ND.minimum_filter(G,3); ch=(V!=A).any(0)
for i,j in np.argwhere(ch&(sl<=3)&(s>9)):
    if n2[i,j]>-.3 and nx(V[G[i,j]-y0,i,j]) in('stone','andesite','mossy_cobblestone','tuff','dirt'): 
        V[G[i,j]-y0,i,j]=b('grass_block',snowy='false'); r.random()<.4 and V[G[i,j]+1-y0,i,j]==AIR and V.__setitem__((G[i,j]+1-y0,i,j),b(['short_grass','fern','short_grass','bush'][int(r.integers(4))]))
print('깎은 열',cnt,'메운 열',f,'받침',support(V,V!=A)); q=(names(V)=='dirt')&(V!=A); up=np.roll(TT['air'][V],-1,0); V[q&up]=b('grass_block',snowy='false')
print('인공 바뀜',int((TT['art'][A]&(V!=A)).sum()),'나무',int((TT['tree'][A]&(V!=A)).sum()),'물',int((TT['fluid'][A]&(V!=A)).sum()))
C_=V.copy(); C_[np.isin(names(V),['cave_air'])]=AIR; D,st=walk(C_,(35-y0,2262-z0,5438-x0)) if C_[35-y0,2262-z0,5438-x0]==AIR else (None,None)
if D is not None: g=(D>=0); print('출구에서 걸어 닿는 칸',int(g.sum()),'낮은 땅까지',int((np.argwhere(g)[:,0].min()+y0)))
C2=C_; ys=[y for y in range(40,2,-1) if C2[y,2310-z0,5450-x0]==AIR and C2[y-1,2310-z0,5450-x0]!=AIR]; D2,_=walk(C2,(ys[0],2310-z0,5450-x0)); q=D2[31-y0:38-y0,2256-z0:2270-z0,5430-x0:5447-x0]; print('아래 땅에서 출구로 오름',int((q>=0).sum()))
lst('합_출구2손질',A,V,O); print('칸',int((V!=A).sum()))
L=[('② 출구',(5452,40,2297),(5438,38,2262),75),('옆',(5475,30,2290),(5440,28,2266),75),('멀리',(5425,24,2314),(5440,30,2262),80)]
eyes(A,O,L,'_출구2_전.png',cols=3,size=(480,320)); eyes(V,O,L,'_출구2_후.png',cols=3,size=(480,320))
a,c=(Image.open(f'../../Preview/32-0/_출구2_{k}.png') for k in('전','후')); o=Image.new('RGB',(a.width,a.height*2+4)); o.paste(a,(0,0)); o.paste(c,(0,a.height+4)); o.save('../../Preview/32-0/_출구2.png')
