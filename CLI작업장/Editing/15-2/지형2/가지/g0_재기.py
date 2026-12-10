import numpy as np, json, os
from scipy import ndimage as nd
H=os.path.dirname(os.path.abspath(__file__))
s=np.load(os.path.join(H,'../엘프/설계.npz')); N=s['NEW'].astype(float); P=s['PROT']; X0,Z0=s['origin']
CX,CZ=960,2880; ZZ,XX=np.mgrid[Z0:Z0+N.shape[0],X0:X0+N.shape[1]]; R=np.hypot(XX-CX,ZZ-CZ); TH=np.degrees(np.arctan2(ZZ-CZ,XX-CX))%360
Ns=nd.median_filter(N,5)
out={}
for a in range(0,360,15):
    t=np.radians(a); rs=np.arange(150,640); xs=(CX+rs*np.cos(t)).astype(int)-X0; zs=(CZ+rs*np.sin(t)).astype(int)-Z0
    ok=(xs>=0)&(xs<N.shape[1])&(zs>=0)&(zs<N.shape[0]); h=Ns[zs[ok],xs[ok]]; r=rs[ok]
    i=int(np.argmax(h)); top=h[i]; outer=h[i:]
    # 절벽: 마루 바깥에서 높이가 바깥들(끝 60칸 중앙값)+10까지 떨어지는 거리
    base=np.median(h[-60:]); j=np.argmax(outer<base+10) if (outer<base+10).any() else len(outer)
    prof=h[i:i+200:10].astype(int).tolist(); out[a]=dict(바깥단면10칸=prof,마루r=int(r[i]),마루Y=int(top),바깥들Y=int(base),떨어지는거리=int(j),끝r=int(r[-1]))
for a,v in out.items(): print(a,v)
