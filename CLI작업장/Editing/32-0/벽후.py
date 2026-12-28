"""벽후.py <고원> : 벽손_<고원>.npz를 정본 위에 얹은 정면 그림(전/후)"""
from 도구 import *
W={'남':('바람남',4830,5300,2040,2460,'SWE'),'남동':('바람남동',5170,5680,1910,2340,'SWE'),'서':('바람서',4200,4760,1720,2170,'WSE'),'북서':('바람북서',4520,4880,1280,1700,'NWS'),'북동':('바람북동',5220,5620,1300,1740,'NES'),'가운데':('바람가운데',4640,5480,1480,2080,'WSE')}
n,x0,x1,z0,z1,F=W[sys.argv[1]]; Y0,Y1=-30,185; V=rdw(x0,x1,z0,z1,Y0,Y1); N=V.copy(); d=np.load(f'벽손_{n}.npz'); c=d['c']; k=ids(d['keys']); m=(c[:,1]<Y1)&(c[:,1]>=Y0); c=c[m]; N[c[:,1]-Y0,c[:,2]-z0,c[:,0]-x0]=k[d['a'][m]]
col=np.array([CC.C.color_of(q) for q in io.REG.names]+[(0,0,0)],np.float32)
def face(A,f):
    s=~TT['air'][A]; 
    if f in 'WE': A,s=A.transpose(0,2,1),s.transpose(0,2,1)
    if f in 'SE': A,s=A[:,::-1],s[:,::-1]
    h=s.any(1); D=np.where(h,np.argmax(s,1),s.shape[1]).astype(float); yy,xx=np.mgrid[:D.shape[0],:D.shape[1]]; c=col[A[yy,np.clip(D,0,s.shape[1]-1).astype(int),xx]]; gy,gx=np.gradient(D); sh=np.clip(.8-gx*.09+np.clip(gy,-3,3)*.09,.35,1.25)*np.clip(1-(D-ND.minimum_filter(D,(1,9)))*.03,.5,1); c=c*sh[...,None]; c[~h]=(150,190,235); c=c[::-1]
    return Image.fromarray(np.clip(c[:,::-1] if f in 'NE' else c,0,255).astype(np.uint8))
for f in F:
    a,b=face(V,f),face(N,f); I=Image.new('RGB',(a.width*2,a.height*4+8),'white'); I.paste(a.resize((a.width*2,a.height*2)),(0,0)); I.paste(b.resize((a.width*2,a.height*2)),(0,a.height*2+8)); I.save(PV/f'_벽후_{sys.argv[1]}_{f}.png'); print(f,I.size)
