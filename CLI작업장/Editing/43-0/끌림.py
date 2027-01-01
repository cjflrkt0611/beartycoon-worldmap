"""중력 배치: 지금 있는 구경거리가 걷는 땅에서 얼마나 보이나 + 고르게 채울 새 자리(읽기만) → 본/끌림.npz, 끌림.json
눈에 보이는 거리는 서버가 보내는 땅에 막히므로 192칸(12청크)으로 봄. python 끌림.py"""
import sys,os,json,math; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/../38-0'); sys.path[:0]=[H+'/../38-0']; import numpy as np, scipy.ndimage as ND
from 빈맵재기 import P,Z,마을,g,top,fl,art,tree,lava
VR=192; P=[p for p in P if p[3]!='사람']; P+=[(q['x'],q['z'],q['것'],'길목') for q in json.load(open('../39-0/길목_자리.json',encoding='utf8'))]
B=Z['biomes'][Z['biome'][::4,::4]].astype(str); yy,xx=np.mgrid[0:6000:4,0:6000:4]; gg=g[::4,::4]
이름=['산들바람언덕','드르렁들판','화끈화끈마운틴','꾸벅나른숲','바스락노을숲','겨울잠설원','둥실구름고원','텁터비사막','쌍둥이 산','그믐달 늪지대','녹슨파도섬','참방대는물가','울긋불긋협곡','살랑꽃 화원']; R=np.full(gg.shape,1,np.int8)
mk=lambda i,m: R.__setitem__(m,i); hill=np.load('../40-1/본/언덕.npz')['m']; M=np.zeros((6000,6000),bool); M[2450:2450+hill.shape[0],2350:2350+hill.shape[1]]=hill
mk(2,(xx<2050)&(yy<2000)); mk(3,(xx<1620)&(yy>=2000)&(yy<3500)); mk(4,(xx>=2050)&(xx<3560)&(yy<2120)); mk(5,np.char.startswith(B,'snowy')|np.char.startswith(B,'frozen')); mk(5,(xx>3560)&(yy<1180)); mk(6,(xx>4050)&(yy>=1250)&(yy<2600)&(R!=5)); mk(7,(xx>4080)&(yy>=2600)&(yy<4320)); mk(8,(xx>1450)&(xx<2060)&(yy>3400)&(yy<3980)&(gg>20)); mk(9,(xx<2500)&(yy>=3960)); mk(0,M[::4,::4])
isl=(yy>4130)&(xx>2700); [mk(i,isl&a) for i,a in((10,(xx<3350)&(yy<4760)),(11,(xx>=3350)&(yy<4800)),(12,(xx<3437)&(yy>=4760)),(13,(xx>=3437)&(yy>=4800)))]
land=(fl<=g)&(g>-22)&~lava; 밖=np.ones_like(land); Y,X=np.ogrid[0:6000,0:6000]
for k,(x,z,r) in 마을.items(): 밖&=(X-x)**2+(Y-z)**2>r*r
# 걷는 자리 표본(24칸), 높이 그림은 눈을 가리는 것(땅·나무·지은 것) 꼭대기
HM=np.maximum(top,g).astype(np.float32); gz,gx=np.mgrid[12:6000:24,12:6000:24]; ok=(land&밖)[gz,gx]; lb,_=ND.label(ND.zoom(ok.astype(np.uint8),1)); c=np.bincount(lb.ravel()); c[0]=0; ok&=c[lb]>=12; Q=np.c_[gx[ok],gz[ok]]; eye=g[Q[:,1],Q[:,0]]+2.62; RQ=R[Q[:,1]//4,Q[:,0]//4]
from scipy.spatial import cKDTree; TQ=cKDTree(Q)
def 꼭대기(x,z,r=14):
    x,z=int(x),int(z); s=(slice(max(z-r,0),z+r+1),slice(max(x-r,0),x+r+1)); h=np.where(art[s]|(tree[s]),HM[s],-999); i=np.unravel_index(h.argmax(),h.shape)
    if h.max()<-900: h=HM[s]; i=np.unravel_index(h.argmax(),h.shape)
    return s[1].start+i[1],s[0].start+i[0],float(h.max())
def 보임(tx,tz,th,near=VR):   # 표본 자리들 가운데 이 꼭대기가 보이는 것
    i=np.array(TQ.query_ball_point((tx,tz),near),dtype=int); 
    if not len(i): return i
    q=Q[i]; n=72; t=np.linspace(.03,.93,n)[None]; x=(q[:,:1]+(tx-q[:,:1])*t); z=(q[:,1:]+(tz-q[:,1:])*t); L=eye[i][:,None]+(th+.5-eye[i][:,None])*t; return i[(HM[z.astype(int),x.astype(int)]<=L).mean(1)>.985]
if __name__=='__main__':
    cnt=np.zeros(len(Q),int); sec=np.zeros((len(Q),8),bool); S=[]
    for x,z,n,k in P:
        tx,tz,th=꼭대기(x,z,60 if k=='마을' else 14); v=보임(tx,tz,th); cnt[v]+=1; a=((np.arctan2(tz-Q[v,1],tx-Q[v,0])/math.pi*4)%8).astype(int); sec[v,a]=1; S.append([int(x),int(z),str(n),k,int(R[min(int(z)//4,1499),min(int(x)//4,1499)]),len(v),th-float(g[min(int(z),5999),min(int(x),5999)])])
    d=sec.sum(1); print('표본',len(Q),'구경거리',len(P),'| 192칸 안에 하나라도 보임',f'{(cnt>0).mean():.0%}','서로 다른 쪽 둘 이상',f'{(d>1).mean():.0%}')
    for i,n in enumerate(이름): m=RQ==i; m.any() and print(f'  {n:10s} 걷는 땅 {m.sum()*576/1e6:5.2f}km²  구경거리 {sum(s[4]==i for s in S):3d}  하나라도 {(cnt[m]>0).mean():4.0%}  둘 이상 {(d[m]>1).mean():4.0%}')
    np.savez('../43-0/본/끌림.npz',Q=Q,cnt=cnt,sec=sec,RQ=RQ,R=R); json.dump(S,open('../43-0/본/끌림_있는것.json','w',encoding='utf8'),ensure_ascii=False)
