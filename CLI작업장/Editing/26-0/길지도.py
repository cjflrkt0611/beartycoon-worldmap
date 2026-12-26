from 공통 import *
V=load('두산손질2')[0]; k=3; x0,x1,z0,z1=1590,2010,3590,4050; im=shade(V).crop((x0-1440,z0-3440,x1-1440,z1-3440)).resize(((x1-x0)*k,(z1-z0)*k),0); dr=ImageDraw.Draw(im); d=np.load(ED/'길_두산손질2.npz')
P=lambda x,z:((x-x0)*k,(z-z0)*k); col=['#ff5a3c','#ff9f1c','#ffd60a','#4cc9f0','#4895ef','#b5179e']
for i,c in enumerate(col): q=d[f'q{i}']; pts=[P(b+1440,a+3440) for a,b,_ in q]; dr.line(pts,fill='white',width=9); dr.line(pts,fill=c,width=5)
t=np.linspace(0,1,40); ax,az,bx,bz=1722,3752,1634,3782; L_=np.hypot(bx-ax,bz-az); of=9*np.sin(2*np.pi*t); pts=[P(ax+(bx-ax)*s-(bz-az)/L_*o,az+(bz-az)*s+(bx-ax)/L_*o) for s,o in zip(t,of)]
for a,b in zip(pts[::2],pts[1::2]): dr.line([a,b],fill='white',width=6)
for n,x,z in (('서쪽 정상 Y147',1684,3766),('동쪽 정상 Y133',1893,3738),('벚나무 연못',1875,3890),('바위굴',1672,3790),('디딤돌',1772,3862),('골짜기',1800,3800)): px,pz=P(x,z); dr.ellipse((px-6,pz-6,px+6,pz+6),fill='white',outline='black',width=2); dr.text((px+10,pz-14),n,font=F(24),fill='white',stroke_width=4,stroke_fill='black')
im.save(PV/'두산_길지도.png'); print(im.size)
