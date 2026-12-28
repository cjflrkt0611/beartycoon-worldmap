"""33-0 분화구 호수와 동쪽 용암 비탈을 잇고 비탈 가운데 바위로 끊긴 자리를 메움. 서·남서·북서 줄기 머리에는 용암 굴 입. → 합_용암잇기.npz"""
from 도구 import *; r=np.random.default_rng(331); b_=(880,1260,930,1262,96,212); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); B=Bd(A,O); V=B.V; b=B.id; H,Z,X=V.shape; zz,xx=np.mgrid[b_[2]:b_[3],b_[0]:b_[1]].astype(float)
def ns(k,sh): n=ND.gaussian_filter(r.standard_normal(sh).astype(np.float32),k); return n/n.std()
n3,n6,n1=ns(3.,(Z,X)),ns(6.,(Z,X)),ns(1.3,(Z,X)); G=hmap(V,O); LV=b('lava'); f8=b('lava',level='8')
nm=names(V); L=nm=='lava'; T=np.where(L.any(0),H-1-np.argmax(L[::-1],0)+O[1],0); wet=T>=G; fix=(TT['art'][V]).any(0)
rock=lambda i,j:b('magma_block' if n1[i,j]>1.55 else 'smooth_basalt' if n3[i,j]>-.2 else 'basalt' if n3[i,j]>-.9 else 'blackstone')
# 1) 목: 호수(x≤1121)에서 비탈 머리(x≥1133)까지. 호수 쪽이 넓고 비탈 쪽이 좁은 나팔꼴, 가장자리 들쭉날쭉
cz=1096+3*np.sin((xx-1115)*.11); hw=17.5-np.clip((xx-1118)/16,0,1)*4+n3*1.6+n6*1.2; neck=(xx>=1114)&(xx<=1146)&(np.abs(zz-cz)<hw)&~fix
isl=((np.hypot((xx-1127)/1.5,zz-1104)<2.5+n1*.6)|(np.hypot((xx-1136)/1.7,zz-1087.5)<2.1+n1*.5)); neck&=~isl; cut=0
for i,j in np.argwhere(neck):
    if wet[i,j] : continue
    g=G[i,j]; 
    if g>169 or g<163: continue
    top=min(166,g) if xx[i,j]>=1138 else 166
    for y in range(top-3,top+1): V[y-O[1],i,j]=LV
    for y in range(top+1,g+2): V[y-O[1],i,j]=AIR
    if TT['air'][V[top-4-O[1],i,j]] : V[top-4-O[1],i,j]=b('smooth_basalt')
    cut+=1
# 목 둘레 한 칸 띠: 식은 가장자리
G=hmap(V,O); lv=(V==LV).any(0); ring=ND.binary_dilation(neck&~wet,iterations=2)&~lv&~fix&(xx<1150)
for i,j in np.argwhere(ring):
    if n1[i,j]>-.4 and TT['air'][V[G[i,j]+1-O[1],i,j]]: V[G[i,j]-O[1],i,j]=rock(i,j)
print('목 칸',cut)
# 2) 비탈: 줄기 가운데(폭 ±9)에서 바위로 끊긴 열을 이웃 용암 높이로 메움, 곧은 가장자리는 ±3 칸 들쭉날쭉
nm=names(V); L=nm=='lava'; T=np.where(L.any(0),H-1-np.argmax(L[::-1],0)+O[1],0); G=hmap(V,O); wet=T>=G
ch=(xx>=1132)&(xx<=1259)&(zz>=1070)&(zz<=1118); lab,k=ND.label(wet&ch,np.ones((3,3))); ks=np.bincount(lab.ravel()); ks[0]=0; W=lab==ks.argmax()
mid=np.zeros_like(xx); hal=np.zeros_like(xx)
for j in range(X):
    q=np.nonzero(W[:,j])[0]
    if len(q): mid[:,j]=(q.min()+q.max())/2+b_[2]; hal[:,j]=(q.max()-q.min())/2
want=ch&(hal>0)&(np.abs(zz-mid)<np.minimum(hal+n6*3.6+n3*2.2,hal+6))&~W&~fix
core=ch&(hal>0)&(np.abs(zz-mid)<hal*.62)&~W&~fix; small=(n6>1.15)&(np.abs(zz-mid)>4); want=(want&~small)|(core&~small); 
# 높이: 같은 x에서 가까운 용암 윗면
fill=0; idx=ND.distance_transform_edt(~W,sampling=(1,3.),return_distances=False,return_indices=True); Tn=T[idx[0],idx[1]]
for i,j in np.argwhere(want):
    g=G[i,j]; t=int(min(Tn[i,j],g+1)); 
    if abs(g-Tn[i,j])>8: continue
    t=int(Tn[i,j])
    if t>g:   # 낮은 땅: 옆이 비지 않게 바위로 채움
        for y in range(g+1,t-1): V[y-O[1],i,j]=b('smooth_basalt')
    for y in range(t-1,t+1): V[y-O[1],i,j]=LV
    for y in range(t+1,max(g,t)+2): V[y-O[1],i,j]=AIR
    fill+=1
trim=W&ch&(np.abs(zz-mid)>hal-2+n3*1.8)&(xx>1150)&(n6<-.1)&(np.abs(zz-mid)>hal*.66); tr=0
for i,j in np.argwhere(trim):
    t=T[i,j]; c=V[t-O[1],i,j]
    if io.REG.props[int(c)].get('level')!='0': continue
    V[t-O[1],i,j]=rock(i,j); k=t-1
    tr+=1
print('비탈 메움',fill,'가장자리 식힘',tr)
# 3) 줄기 머리 용암 굴 입: (머리 x,z, 산 안쪽 방향, 반폭, 높이, 깊이)
for t,hx,hz,d,w_,h_,dep in(('서',954,1160,(.92,-.39),6.,8,15),('남서',991,1240,(.55,-.84),3.0,5.5,11),('북서',919,963,(.72,.69),4.2,6,12)):
    d=np.array(d)/np.hypot(*d); i0,j0=hz-b_[2],hx-b_[0]; q=T[max(0,i0-6):i0+7,max(0,j0-6):j0+7]; y0=int(q.max()); s=(xx-hx)*d[0]+(zz-hz)*d[1]; u=-(xx-hx)*d[1]+(zz-hz)*d[0]; u=u+1.6*np.sin(s*.25)
    yy=np.arange(H)[:,None,None]+O[1]; hw=w_*(1-np.clip(s/dep,0,1)**2*.55)+n1*.5; hh=h_*(1-np.clip(s/dep,0,1)**2*.5)+n3*.5
    m=(s[None]>-5)&(s[None]<dep)&(yy>y0)&((np.abs(u)[None]/hw[None])**2+((yy-y0)/hh[None])**2<1); so=~(TT['air']|TT['plant'])[V]; deep=V[max(0,y0-9-O[1]):y0-1-O[1]]
    fl=(s>-3)&(s<dep-.5)&(np.abs(u)<hw*.78); hollow=(TT['air'][V[y0-8-O[1]:y0-O[1]]]).any(0)&fl&(s>2); print(t,'머리 y',y0,'파냄',int((m&so).sum()),'밑이 빈 열',int(hollow.sum()),'인공',int((m&TT['art'][V]).sum()))
    if hollow.any() or (m&TT['art'][V]).any(): print('  건너뜀'); continue
    V[m&so]=AIR
    for i,j in np.argwhere(fl):
        g=y0
        for y in(g-1,g):
            if s[i,j]>0 or not TT['air'][V[y-O[1],i,j]]: V[y-O[1],i,j]=LV
    # 굴 입 둘레를 검게 식힌 돌로
    near=ND.binary_dilation(m,iterations=2)&~m&~(TT['air']|TT['plant']|TT['fluid'])[V]&(V!=LV); N3=ns(1.6,V.shape); V[near&(N3>-.5)]=b('blackstone'); V[near&(N3>.6)]=b('smooth_basalt'); V[near&(N3>1.75)]=b('magma_block')
# 새는 용암 검사: 소스 옆·아래가 빈칸인데 원래 용암 비탈이 아닌 곳
def leak(V):
    S=lut(lambda i:io.REG.names[i]=='lava' and io.REG.props[i].get('level')=='0',V); a=TT['air'][V]; o=np.zeros_like(a)
    for ax in(1,2):
        for sg in(1,-1): o|=np.roll(S,sg,ax)&a
    d=np.zeros_like(a); d[:-1]=S[1:]&a[:-1]; return o,d
o1,d1=leak(V); o0,d0=leak(A); ch_=ND.binary_dilation(V!=A,iterations=1); print('용암 옆 빈칸 전/후',int((o0&ch_).sum()),int((o1&ch_).sum()),'아래 빈칸',int((d1&ch_).sum()))
# 비탈 층마다 옆 빈칸은 흐르는 용암으로 채워 모양을 굳힘(아래 칸이 단단하거나 용암일 때)
o,_=leak(V); qq=o&ch_&TT['air'][np.roll(V,1,0)]; V[qq]=b('smooth_basalt'); o,_=leak(V); q=o&ch_&np.roll(~TT['air'][V],1,0); V[q]=b('lava',level='2'); o1,_=leak(V); print('흐름 칸',int(q.sum()),'남은 옆 빈칸',int((o1&ch_).sum()))
lv=(names(V)=='lava'); lab,k=ND.label(lv.any(0),np.ones((3,3))); print('호수와 비탈 한 줄기:',lab[1100-b_[2],1060-b_[0]]==lab[1095-b_[2],1200-b_[0]]!=0)
print('인공 바뀜',int((TT['art'][A]&(V!=A)).sum())); lst('합_용암잇기',A,V,O)
K=[('분화구에서',(1088,190,1060),(1150,160,1097),75),('비탈 위에서',(1256,168,1096),(1150,150,1096),70),('서쪽 줄기',(885,150,1200),(960,135,1158),60),('남서 줄기',(955,185,1258),(995,160,1236),60)]
eyes(A,O,K,'_용암_전.png'); eyes(V,O,K,'_용암_후.png'); topmap(V,O,'_용암위.png',3,20)
