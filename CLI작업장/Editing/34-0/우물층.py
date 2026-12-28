from 공 import *
Z=np.load('_우물굴.npz'); l,g=Z['l'],Z['g']; O=(3180,40,3050); m=l==70
C=np.zeros(m.shape[1:]+(3,),np.uint8)+30; h=np.where(m.any(0),m.argmax(0),0); hh=m.sum(0); q=m.any(0); C[q]=np.stack([60+h[q]*2,90+np.clip(hh[q],0,30)*5,np.full(q.sum(),120)],-1).clip(0,255)
I=Image.fromarray(C).resize((390*3,250*3),0); d=ImageDraw.Draw(I)
for x in range(3200,3570,50): d.line([((x-3180)*3,0),((x-3180)*3,750)],fill=(80,80,80)); d.text(((x-3180)*3+2,2),str(x),fill=(255,255,0))
for z in range(3050,3300,50): d.line([(0,(z-3050)*3),(1170,(z-3050)*3)],fill=(80,80,80)); d.text((2,(z-3050)*3+2),str(z),fill=(255,255,0))
for x,z in((3228,3231),(3533,3086),(3338,3181),(3398,3150)): d.ellipse([(x-3180)*3-5,(z-3050)*3-5,(x-3180)*3+5,(z-3050)*3+5],outline=(255,60,60),width=2)
I.save(PV/'_우물지도.png')
