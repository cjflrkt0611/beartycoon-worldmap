import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; from PIL import Image,ImageDraw,ImageFont
V,O=rd('_자리.npz'); X0,Y0,Z0=O; d=np.load('_자리판.npz'); h,wt,tr=d['h'],d['wt'],d['tr']; N=Nm(V); wd=N.end(('_log','_wood')); x0,x1,z0,z1=1330,1480,2670,2960; s=np.s_[z0-Z0:z1-Z0,x0-X0:x1-X0]
# 나무 밑동: 땅 위 1~4칸에 줄기
T=np.zeros(h.shape,bool)
for k in(1,2,3): T|=np.take_along_axis(wd,(np.clip(h+k,-40,150)-Y0)[None],0)[0]
l,n=ND.label(T,np.ones((3,3))); print('나무(자리, 밑동 칸, 바닥, 줄기 꼭대기)')
for i,b in enumerate(ND.find_objects(l),1):
    m=l[b]==i; a=int(m.sum()); zc,xc=[int(q) for q in ND.center_of_mass(m)]; x,z=xc+b[1].start+X0,zc+b[0].start+Z0
    if a>=6 and x0<=x<x1 and z0<=z<z1:
        col=wd[:,b[0],b[1]].any((1,2)); ys=np.nonzero(col)[0]; c=N.end('_leaves')[:,max(0,z-Z0-10):z-Z0+11,max(0,x-X0-10):x-X0+11].any((1,2)); print((x,z),a,int(h[z-Z0,x-X0]),int(ys.max()+Y0),'잎',int(np.nonzero(c)[0].min()+Y0),int(np.nonzero(c)[0].max()+Y0),end=' | ')
S=6; H=h[s].astype(float); g=np.gradient(ND.gaussian_filter(H,1)); sh=np.clip(.85-(g[0]+g[1])*.12,.3,1.25)[...,None]; t=np.clip((H+16)/50,0,1)[...,None]; c=(np.array([140,185,105])*(1-t)+np.array([165,158,150])*t)*sh; c[wt[s]>=h[s]]=(70,140,225); q=tr[s]&~T[s]; c[q]=c[q]*.72+np.array([30,110,30])*.28; c[T[s]]=(90,50,20); mu=N.isin(['red_mushroom_block']).any(0)[s]; c[mu]=(210,50,50)
im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize(((x1-x0)*S,(z1-z0)*S),0); D=ImageDraw.Draw(im); F=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',13)
for x in range(x0,x1,10):
    for z in range(z0,z1,10): D.text(((x-x0)*S,(z-z0)*S),str(int(h[z-Z0,x-X0])),font=F,fill='white')
for x in range(x0,x1,20): D.line(((x-x0)*S,0,(x-x0)*S,3000),fill=(0,0,0)); D.text(((x-x0)*S+2,2),str(x),font=F,fill='red')
for z in range(z0,z1,20): D.line((0,(z-z0)*S,3000,(z-z0)*S),fill=(0,0,0)); D.text((2,(z-z0)*S+14),str(z),font=F,fill='red')
im.save('../../Preview/31-1/_입구둘레.png')
