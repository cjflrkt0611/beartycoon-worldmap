import sys; sys.argv=['x']; exec(open('위지도.py',encoding='utf8').read().split("if __name__")[0])
import collections
from scipy import ndimage as nd
M=load('설원'); hg=M['hg'].astype(int); nm=M['names']; bn=M['bn']; print(M['o'],hg.shape,[k for k in M]); sf=nm[M['sf']]
w=sf=='water'; print('물 겉 높이',collections.Counter(M['hs'][w].tolist()).most_common(6)); 
b=bn[M['bio']]; print(collections.Counter(b.ravel().tolist()).most_common(25))
X0,X1,Z0,Z1=3400,5900,0,1650; s=np.s_[Z0:Z1,X0-2048:X1-2048]; h=hg[s].astype(np.float32)
sn=np.char.find(b.astype(str),'snow')>=0; 
sm=nd.gaussian_filter(h,6); gy,gx=np.gradient(sm); g=np.hypot(gx,gy)
land=h>4+int(np.median(M['hs'][w]))
print('바다',np.median(M['hs'][w]),'최고',h.max())
for q in(40,60,80,100,120,140,160,180): print(q,'초과',round(float((h>q)[land].mean()*100),1),'%')
import colorsys
c=np.zeros((*h.shape,3),np.uint8); lv=np.clip(h,0,190)/190
for i,(t,r) in enumerate([(0,(60,110,60)),(30,(150,180,110)),(60,(235,220,150)),(90,(235,170,90)),(120,(215,100,60)),(150,(160,40,60)),(175,(255,255,255))]): c[h>=t]=r
c=(c*np.clip(.95-(gx+gy)*.25,.4,1.3)[...,None]).clip(0,255).astype(np.uint8); c[h<=np.median(M['hs'][w])+1]=(60,100,180)
I=Image.fromarray(c).resize((1500,990)); D=ImageDraw.Draw(I)
for x in range(3400,5900,200): D.text(((x-X0)*.6,2),str(x),font=F(13),fill='white',stroke_width=2,stroke_fill='black')
for z in range(200,1650,200): D.text((2,z*.6),str(z),font=F(13),fill='white',stroke_width=2,stroke_fill='black')
for x in range(3450,5900,100):
    for z in range(150,1500,100):
        v=int(h[z,x-X0]); 
        if v>4: D.text(((x-X0)*.6,z*.6),str(v),font=F(11),fill='black',anchor='mm')
I.save('../../Preview/30-0/_높이.png')
for n,k in(('1:4 이하',.25),('1:2',.5),('1:1',1)): print('경사 >',n,round(float((g>k)[land].mean()*100),1))
