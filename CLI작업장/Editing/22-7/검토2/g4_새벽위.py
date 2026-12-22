"""새벽녘 전체 위 음영 + 바뀐 곳(전/후/바뀐 칸)."""
from 공통 import *
from PIL import Image
out={w:Image.new('RGB',(1460,1120)) for w in '전후'}; dm=np.zeros((1120,1460,3),np.uint8)
for n in ('새벽NW','새벽NE','새벽SW','새벽SE'):
    r=[]
    for w in '전후':
        V=get(n,w); T=C.tables(); col=np.array([C.color_of(q) for q in io.REG.names]+[(0,0,0)],np.float32); h=topy(~(T['air'][V]|T['plant'][V]|T['tree'][V])); i=np.indices(h.shape); gy,gx=np.gradient(h.astype(float)); p=col[V[h,i[0],i[1]]]*np.clip(.9+np.clip(gx+gy,-6,6)*.09,.3,1.35)[...,None]; im=Image.fromarray(np.clip(p,0,255).astype(np.uint8)); out[w].paste(im,(B[n][0]-2400,B[n][2]-2640)); r.append(h)
    s=np.s_[B[n][2]-2640:B[n][3]-2640,B[n][0]-2400:B[n][1]-2400]; e=r[1]-r[0]; dm[s]=np.where((e<0)[...,None],(255,120,0),np.where((e>0)[...,None],(0,160,255),np.repeat(np.clip(r[0]*1.5,0,220)[...,None],3,2)))
for w in '전후': out[w].save(OUT/f'새벽위_{w}.png')
Image.fromarray(dm).save(OUT/'새벽위_바뀐곳.png')
