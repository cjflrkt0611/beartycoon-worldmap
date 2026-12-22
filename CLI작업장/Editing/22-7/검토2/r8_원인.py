from 공통 import *
import collections
from scipy.ndimage import distance_transform_cdt as cdt
from PIL import Image
d=np.load(TMP/'새벽_땅.npz'); H0,H1=d['H0'],d['H1']; SH=H0.shape; FL=np.zeros(SH,bool); FT=np.full(SH,-99); AR=FL.copy(); TR=FL.copy(); DS=np.zeros(SH,int); DB=np.zeros(SH,int)
for k in [k for k in B if k[:2]=='새벽']:
    A,V=get(k,'전')[20:175],get(k,'후'); T=C.tables(); s=np.s_[B[k][2]-2640:B[k][3]-2640,B[k][0]-2400:B[k][1]-2400]; f=T['fluid'][A]; FL[s]=f.any(0); FT[s]=np.where(f.any(0),topy(f)-20,-99); AR[s]=art(A).any(0); TR[s]=T['tree'][A].any(0)
    nm=np.array(io.REG.names); dn=np.isin(V,np.nonzero(np.isin(nm,['dirt','coarse_dirt','rooted_dirt']))[0]); S=sol(V); sd=np.zeros_like(S)
    for r in ((1,0),(-1,0),(0,1),(0,-1)): sd|=S&np.roll(~S,r,(1,2))
    A0=get(k,'전'); S0=sol(A0); s0=np.zeros_like(S)
    for r in ((1,0),(-1,0),(0,1),(0,-1)): s0|=S0&np.roll(~S0,r,(1,2))
    d0=np.isin(A0,np.nonzero(np.isin(nm,['dirt','coarse_dirt','rooted_dirt']))[0]); top=np.zeros_like(S); top[:-1]=S[:-1]&~S[1:]
    n=sd&dn&~top&~(s0&d0); DS[s]=n.sum(0); 
    u=(V!=A0); print(k,'새 흙 옆면 중 원래 있던(안 바꾼) 흙 칸',int((n&~u).sum()),'새로 놓은 흙',int((n&u).sum()))
lab=(H0>40); e=H1-H0; low=e<=-2; keep=e==0; band=ndi.binary_dilation(low,iterations=8)&keep; edge=ndi.binary_dilation(low)&keep
for n,m in (('물(고원 밑 땅속 포함)',FL&lab),('인공',AR),('나무',TR)):
    dc=cdt(~m,'taxicab'); print(n,'경계 칸 거리 분포',[(i,round(float((dc[edge]==i).mean()),2),round(float((dc[band]==i).mean()),2)) for i in range(3,12)],'깎인 칸 최소 거리',int(dc[e<0].min()))
w=FL&lab&ndi.binary_dilation(low,iterations=10); print('띠 안 땅속 물 열',int(w.sum()),'물 높이',np.percentile(FT[w],[5,50,95]) if w.any() else '-','지표까지 깊이',np.percentile((H0-FT)[w],[5,50,95]) if w.any() else '-')
lb,k=ndi.label(ndi.binary_dilation(DS>0,iterations=2)); sm=ndi.sum(DS,lb,range(1,k+1)); o=[]
for j in np.argsort(sm)[::-1][:12]: z,x=np.nonzero((lb==j+1)&(DS>0)); i=np.argmax(DS[z,x]); o.append((int(sm[j]),int(DS[z,x].max()),(int(x[i]+2400),int(H1[z[i],x[i]]+1),int(z[i]+2640))))
print('새 흙 옆면 합',int(DS.sum()),'큰 자리(칸, 세로 최대, 자리)',o)
im=np.full(SH+(3,),45,np.uint8); im[cdt(~(FL&lab),'taxicab')<=5]=(60,90,170); im[FL&lab]=(110,150,255); im[e<0]=(255,150,0); Image.fromarray(im[20:150,540:780]).resize((1200,650),0).save(OUT/'새벽_보호마름모.png')
# 바람 돌비탈 능선
d=np.load(TMP/'바람_땅.npz'); H0,H1=d['H0'],d['H1']; X0,Z0=int(d['x0']),int(d['z0']); up=ndi.binary_erosion(H1-H0>=2,iterations=1)
for n,H in (('전',H0),('후',H1)):
    q=[]; 
    for a,b in ((1,0),(0,1),(1,1),(1,-1)): q.append(np.minimum(H-np.roll(H,(3*a,3*b),(0,1)),H-np.roll(H,(-3*a,-3*b),(0,1))))
    r=np.max(q,0); print('바람 돌비탈',n,'능선(양옆 3칸이 2↑ 낮음) 비율',round(float((r[up]>=2).mean()),3),'3↑',round(float((r[up]>=3).mean()),3))
sk=np.zeros(H1.shape,bool); m=(r>=2)&up; lb,k=ndi.label(m,np.ones((3,3))); sz=np.bincount(lb.ravel())[1:]; print('이어진 능선 60칸↑',int((sz>=60).sum()),'가장 큰 것',int(sz.max()), [ (int(s[1].start+X0),int(s[1].stop+X0),int(s[0].start+Z0),int(s[0].stop+Z0)) for j,s in enumerate(ndi.find_objects(lb)) if sz[j]>=np.sort(sz)[-5]])
