"""위 음영 확대(전/후): python g2_위확대.py 이름 상자 x0 x1 z0 z1 배율"""
from 공통 import *
from PIL import Image
o,n=sys.argv[1:3]; a,b,c,d,k=map(int,sys.argv[3:8]); x0,_,z0,_=B[n]; r=[]
Vs=[get(n,w) for w in '전후']; T=C.tables(); col=np.array([C.color_of(q) for q in io.REG.names]+[(0,0,0)],np.float32)
for V in Vs:
    V=V[:,c-z0:d-z0,a-x0:b-x0]; h=topy(~(T['air'][V]|T['plant'][V]|T['tree'][V])); i=np.indices(h.shape); gy,gx=np.gradient(h.astype(float)); p=col[V[h,i[0],i[1]]]*np.clip(.9+np.clip(gx+gy,-6,6)*.09,.3,1.35)[...,None]; r.append(Image.fromarray(np.clip(p,0,255).astype(np.uint8)).resize(((b-a)*k,(d-c)*k),0))
im=Image.new('RGB',(r[0].width*2+6,r[0].height),'white'); im.paste(r[0],(0,0)); im.paste(r[1],(r[0].width+6,0)); im.save(OUT/f'위확대_{o}.png')
