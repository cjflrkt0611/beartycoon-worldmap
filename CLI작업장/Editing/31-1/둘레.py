import numpy as np; from scipy import ndimage as ND; from PIL import Image,ImageDraw,ImageFont
D=[np.load(f'_물_{x}.npz') for x in range(0,5)]; h,w,f=[np.concatenate([d[k] for d in D],1) for k in 'hwf']; np.savez_compressed('_둘레.npz',h=h,w=w,f=f); X0,Z0=0,2048
wet=w>=h; l,n=ND.label(wet,np.ones((3,3)))
for i,b in enumerate(ND.find_objects(l),1):
    m=l[b]==i; a=int(m.sum())
    if a>250: v,c=np.unique(w[b][m],return_counts=True); print('물',a,'x',b[1].start+X0,b[1].stop+X0,'z',b[0].start+Z0,b[0].stop+Z0,'윗면',v[c.argsort()[::-1][:4]].tolist())
l2,n2=ND.label(ND.binary_dilation(f>=6,iterations=3))
for i,b in enumerate(ND.find_objects(l2),1):
    m=(l2[b]==i)&(f[b]>=6)
    if m.sum()>=4: print('폭포',int(m.sum()),'x',b[1].start+X0,b[1].stop+X0,'z',b[0].start+Z0,b[0].stop+Z0,'위',int(w[b][m].max()),'길이',int(f[b][m].max()))
g=np.gradient(ND.gaussian_filter(h.astype(float),1)); sh=np.clip(.75+(g[1]+g[0])*-.12,.35,1.15); t=np.clip((h+20)/110,0,1)[...,None]; col=(np.array([170,190,120])*(1-t)+np.array([130,80,50])*t)*sh[...,None]; col[wet]=[60,120,220]; col[f>=6]=[255,255,255]
im=Image.fromarray(np.clip(col,0,255).astype(np.uint8)).resize((1280,1280)); d=ImageDraw.Draw(im); F=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',14)
for k in range(0,2560,256): d.text((k//2+2,2),str(X0+k),font=F,fill='red'); d.text((2,k//2+2),str(Z0+k),font=F,fill='red')
im.save('../../Preview/31-1/_둘레.png')
