import numpy as np,os
from PIL import Image,ImageDraw
g=np.zeros((6144,6144),np.int16); w=np.full((6144,6144),-999,np.int16); d=np.zeros((6144,6144),np.int16); n=np.full((6144,6144),'',dtype='<U24')
for rx in range(12):
    for rz in range(12):
        q=np.load(f'_물조각/{rx}_{rz}.npz'); s=np.s_[rz*512:rz*512+512,rx*512:rx*512+512]; g[s]=q['g'];w[s]=q['w'];d[s]=q['d'];n[s]=q['n']
np.savez('_물전체.npz',g=g,w=w,d=d); np.save('_물전체_n.npy',n)
def show(x0,x1,z0,z1,k,f,step=1,grid=100):
    G=g[z0:z1:step,x0:x1:step].astype(float);W=w[z0:z1:step,x0:x1:step];D=d[z0:z1:step,x0:x1:step]; gy,gx=np.gradient(G); sh=np.clip(1-.07*(gx+gy)/step*2,.4,1.5); base=np.stack([90+G*.55,120+G*.45,70+G*.5],-1)*sh[...,None]; m=W>-999
    c=np.where(m[...,None],np.stack([20+0*G,110-np.clip(D,0,20)*3.,235-np.clip(D,0,20)*5.],-1),base); im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((G.shape[1]*k,G.shape[0]*k),0); dr=ImageDraw.Draw(im)
    for x in range((x0//grid+1)*grid,x1,grid): X=(x-x0)*k//step; dr.line([(X,0),(X,im.height)],fill=(255,255,255,60)); dr.text((X+2,2),str(x),fill=(255,255,0))
    for z in range((z0//grid+1)*grid,z1,grid): X=(z-z0)*k//step; dr.line([(0,X),(im.width,X)],fill=(255,255,255)); dr.text((2,X+2),str(z),fill=(255,255,0))
    im.save(f'../../Preview/41-0/{f}')
if __name__=='__main__':
    show(0,6000,0,6000,1,'지금_물_전체.png',5,500); show(2540,3980,2540,3980,1,'지금_언덕.png',1,100); show(3040,3360,3080,3400,4,'지금_새벽녘.png',1,20)
