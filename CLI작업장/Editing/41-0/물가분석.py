"""맵 전체 낚시 자리와 물까지 거리. 읽기만"""
import numpy as np, json
from scipy import ndimage as ND
from PIL import Image, ImageDraw, ImageFont
q=np.load('_물전체.npz'); g,w,d=q['g'][:6000,:6000],q['w'][:6000,:6000],q['d'][:6000,:6000]; wet=w>-999
mn=ND.minimum_filter(w,5); mx=ND.maximum_filter(w,5); fish=wet&(mn==mx)&(ND.minimum_filter(d,5)>=2)
lab,n=ND.label(wet,np.ones((3,3))); sz=np.bincount(lab.ravel()); sz[0]=0; sea=int(sz.argmax()); land=~wet
L2,_=ND.label(land); ls=np.bincount(L2.ravel()); 
fl=fish&(lab!=sea); print('바다 칸',int(sz[sea]),'안쪽 물',int((wet&(lab!=sea)).sum()),'낚시 자리 바다',int((fish&(lab==sea)).sum()),'안쪽',int(fl.sum()))
D=ND.distance_transform_edt(~fish); Di=ND.distance_transform_edt(~fl)
RG={'산들바람언덕':(2450,3820,2690,3700),'드르렁들판(가운데 들)':(2000,3900,2100,2690),'바스락노을숲':(2150,3500,950,2050),'화끈화끈마운틴':(250,2000,350,2350),'겨울잠설원':(3500,5700,150,1250),'둥실구름고원':(4250,5900,1300,2650),'텁터비사막':(4250,5900,2700,4250),'꾸벅나른숲':(250,2000,2400,3600),'쌍둥이 산':(1450,2150,3550,4000),'그믐달 늪지대':(1100,2400,4000,5200),'녹슨파도섬':(2850,3320,4180,4680),'참방대는물가':(3450,3980,4150,4680),'울긋불긋협곡':(2830,3400,4850,5350),'살랑꽃 화원':(3560,4090,4830,5320)}
W=6000; out={}
for k,(a,b,c,e) in RG.items():
    s=np.s_[c:e,a:b]; l=land[s]&(g[s]>-40); dd=D[s][l]; inn=lab[s]; bodies=[int(i) for i in np.unique(inn[inn>0]) if i!=sea and fl[s][inn==i].sum()>=40] if k!='그믐달 늪지대' else []
    out[k]=dict(뭍=int(l.sum()),물비율=round(100*float((wet[s]&(lab[s]!=sea)).sum())/max(1,l.sum()),2),안쪽낚시=int(fl[s].sum()),못수=len(bodies),거리중앙=int(np.median(dd)),거리90=int(np.percentile(dd,90)),먼곳=round(100*float((dd>200).mean())))
    print(k,out[k])
json.dump(out,open('_물가분석.json','w'),ensure_ascii=False)
# 가장 먼 자리
E_=np.where(land&(g>-40),D,0).copy()
for _ in range(14):
    z,x=np.unravel_index(E_.argmax(),E_.shape); print('먼 곳',int(x),int(g[z,x]),int(z),'거리',int(E_[z,x])); yy,xx=np.ogrid[:6000,:6000]; E_[(yy-z)**2+(xx-x)**2<350**2]=0
np.savez_compressed('_거리.npz',D=D[::5,::5].astype(np.float32)); 
# 그림
S=5; G=g[::S,::S].astype(float); gy,gx=np.gradient(G); sh=np.clip(1-.05*(gx+gy),.5,1.35); dd=np.clip(D[::S,::S]/450,0,1)[...,None]
lo,hi=np.array([196,222,190.]),np.array([196,70,40.]); c=(lo*(1-dd)+hi*dd)*sh[...,None]; m=wet[::S,::S]; c[m]=(40,110,215); c[(lab==sea)[::S,::S]]=(24,58,120); im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); im.save('../../Preview/41-0/물까지거리.png')
