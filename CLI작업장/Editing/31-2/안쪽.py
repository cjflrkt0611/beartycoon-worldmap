import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; from PIL import Image,ImageDraw,ImageFont
V,O=rd('../31-0/숲_깨끗.npz'); X0,Y0,Z0=O; V=V[:95]; N=Nm(V); T=C.tables(); so=~(T['air'][V]|T['fluid'][V]|T['plant'][V]|T['tree'][V]); wa=N.isin(['water']); D,st=walk(V,(-4-Y0,2804-Z0,1240-X0)); s=next(y for y in range(5,60) if st[y,2880-Z0,1120-X0]) if any(st[5:60,2880-Z0,1120-X0]) else None
x0,x1,z0,z1=1080,1262,2760,2920; q=np.s_[z0-Z0:z1-Z0,x0-X0:x1-X0]
# 못 높이(-7) 기준 바닥: 하늘에서가 아니라 y<=10 안에서 가장 높은 바닥
lo=so[:40-0]; h=np.where(lo.any(0),39-np.argmax(lo[::-1],0),0)+Y0; w=wa[-7-Y0]
best=None
for (a,b) in((1120,2880),(1150,2850),(1100,2860),(1180,2870),(1090,2900)):
    ys=[y for y in range(3,70) if st[y,b-Z0,a-X0]]
    if ys:
        E,_=walk(V,(ys[0],b-Z0,a-X0)); n=int((E>=0).sum()); print((a,b),'높이',ys[0]+Y0,'닿은 칸',n,'동쪽 끝 x',X0+int(np.nonzero((E>=0).any((0,1)))[0].max()))
        if best is None or n>best[0]: best=(n,E)
E=best[1]; S=6; H=h[q].astype(float); g=np.gradient(H); sh=np.clip(.9-(g[0]+g[1])*.08,.3,1.2)[...,None]; c=np.array([150,170,120])*sh; c[w[q]]=(70,140,225); c[(E>=0).any(0)[q]]=c[(E>=0).any(0)[q]]*.5+np.array([255,220,80])*.5; c[(D>=0).any(0)[q]]=(240,90,90)
im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize(((x1-x0)*S,(z1-z0)*S),0); dr=ImageDraw.Draw(im); F=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',12)
for x in range(x0,x1,10):
    for z in range(z0,z1,10): dr.text(((x-x0)*S,(z-z0)*S),str(int(h[z-Z0,x-X0])),font=F,fill='white')
for x in range(x0,x1,20): dr.text(((x-x0)*S,1),str(x),font=F,fill='black'); dr.line(((x-x0)*S,0,(x-x0)*S,2000),fill=(60,60,60))
for z in range(z0,z1,20): dr.text((1,(z-z0)*S+12),str(z),font=F,fill='black'); dr.line((0,(z-z0)*S,2000,(z-z0)*S),fill=(60,60,60))
im.save('../../Preview/31-2/_안쪽.png')
