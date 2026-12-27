"""네 곳 수치: 겉 재질, 경사, 나무·풀 덮음, 건물 밀도, 바이옴"""
from 위지도 import *; from collections import Counter; import sys
def cnt(M,x0,x1,z0,z1,msk=None,t=''):
    o=M['o']; w=np.s_[z0-o[1]:z1-o[1],x0-o[0]:x1-o[0]]; nm=M['names']; m=np.ones((z1-z0,x1-x0),bool) if msk is None else msk; T=nm[M['top'][w]][m]; S=nm[M['sf'][w]][m]; h=M['hg'][w].astype(int)-64; n=m.sum(); gy,gx=np.gradient(ndi.gaussian_filter(h.astype(float),3)); sl=np.hypot(gx,gy)[m]
    print(f'\n[{t}] 칸 {n}  높이 {np.percentile(h[m],[1,25,50,75,99]).astype(int).tolist()} 경사중앙 {np.median(sl):.2f} 평평(<.08) {(sl<.08).mean():.0%}'); print(' 땅',[(k,f'{v/n:.1%}') for k,v in Counter(T.tolist()).most_common(12)]); print(' 나무 덮음',f"{M['tree'][w][m].mean():.1%}",'지표식물',f"{(M['cov'][w][m]>0).mean():.1%}",'사람손',f"{M['art'][w][m].mean():.1%}"); print(' 바이옴',[(str(M['bn'][k]).split(':')[-1],f'{v/n:.0%}') for k,v in Counter(M['bio'][w][m].tolist()).most_common(9)])
    return h
D=json.load(open(WS/'QA/22-8/건물재기.json',encoding='utf8'))
def dens(x0,x1,z0,z1,t,sk=()):
    B=[e for e in D if x0<e['자리'][0]<x1 and z0<e['자리'][2]<z1 and e['번호'] not in sk]; p=np.array([[e['자리'][0],e['자리'][2]] for e in B],float); s=np.array([e['크기'] for e in B]); d=np.hypot(*(p[:,None]-p[None]).transpose(2,0,1)); np.fill_diagonal(d,9e9); g=[min(max(abs(p[i,0]-p[j,0])-(s[i,0]+s[j,0])/2,abs(p[i,1]-p[j,1])-(s[i,2]+s[j,2])/2,0) for j in range(len(B)) if j!=i) for i in range(len(B))]
    print('건물',t,len(B),'가까운 이웃 가운데 거리',np.median(d.min(1)).round(),'벽 사이 틈 중앙',np.median(g),'건물이 덮는 땅',f"{(s[:,0]*s[:,2]).sum()/((x1-x0)*(z1-z0)):.1%}")
if __name__=='__main__':
    a=sys.argv[1]
    M=load(a)
    if a=='사막':
        o=M['o']; s=np.isin(M['names'][M['top']],['sand','sandstone','smooth_sandstone']); l,n=ndi.label(ndi.binary_opening(s[:,:1536],iterations=2)); k=np.bincount(l.ravel()); k[0]=0; b=ndi.binary_fill_holes(l==k.argmax()); zz,xx=np.nonzero(b); print('분지',xx.min()+o[0],xx.max()+o[0],zz.min()+o[1],zz.max()+o[1],b.sum()); x0,x1,z0,z1=xx.min()+o[0],xx.max()+1+o[0],zz.min()+o[1],zz.max()+1+o[1]; W=b[zz.min():zz.max()+1,xx.min():xx.max()+1]; h=cnt(M,x0,x1,z0,z1,W,'모래 분지')
        art=ndi.binary_dilation(M['art'][z0-o[1]:z1-o[1],x0-o[0]:x1-o[0]]>0,iterations=2); f=W&~art; dt=ndi.distance_transform_edt(~art)[f]; print('볼 것(사람 손·화석)까지 거리 중앙/90%',np.percentile(dt,[50,90]).round()); print('100칸 안에 볼 것 없는 모래',f'{(dt>100).mean():.0%}'); cnt(M,4350,5900,2800,4090,None,'사막 전체'); dens(5050,5340,2980,3210,'매마린',(43,)); cnt(M,5050,5340,2980,3210,None,'매마린')
    if a=='바람':
        h=M['hg'].astype(int)-64; g=ndi.gaussian_filter(h.astype(float),2); hi=h>125; l,n=ndi.label(ndi.binary_opening(hi[300:1450],iterations=6)); o=M['o']
        for k in np.argsort(np.bincount(l.ravel())[1:])[::-1][:9]+1:
            zz,xx=np.nonzero(l==k); 
            if len(zz)<15000: continue
            x0,x1,z0,z1=xx.min()+o[0],xx.max()+1+o[0],zz.min()+300+o[1],zz.max()+301+o[1]; W=(l==k)[zz.min():zz.max()+1,xx.min():xx.max()+1]; cnt(M,x0,x1,z0,z1,W,f'고원 x{x0}-{x1} z{z0}-{z1}'); B=[e for e in D if x0<e['자리'][0]<x1 and z0<e['자리'][2]<z1 and W[e['자리'][2]-z0,e['자리'][0]-x0]]; print(' 건물',len(B),'덮음',f"{sum(e['크기'][0]*e['크기'][2] for e in B)/W.sum():.1%}")
    if a=='황혼':
        cnt(M,2030,3540,850,2000,None,'황혼 전체'); o=M['o']; bn=M['bn'][M['bio']]; m=np.char.startswith(bn.astype(str),'beartycoon'); w=np.s_[850-o[1]:2000-o[1],2030-o[0]:3540-o[0]]; cnt(M,2030,3540,850,2000,m[w],'단풍 바이옴'); nm=M['names'][M['sf']]; lf=np.char.endswith(nm.astype(str),'_leaves')&m; print('잎 종류',Counter(nm[lf].tolist()).most_common(10)); print('잎이 놓인 바이옴',[(k,f'{v/lf.sum():.0%}') for k,v in Counter(bn[lf].tolist()).most_common()])
