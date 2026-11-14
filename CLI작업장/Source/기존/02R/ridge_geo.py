"""③ Tundra→Wind connecting ridge plateau (W3). Pure geometry: returns target ground array over BOX."""
import numpy as np, math
from scipy import ndimage
BOX=(4110,1262,4300,1880)            # x0,z0,x1,z1
CTRL=[(4214,1336),(4200,1400),(4196,1470),(4208,1545),(4226,1620),(4236,1700),(4247,1772),(4258,1822),(4266,1848),(4276,1854)]
ROAD=[(1700,4330),(1730,4318),(1755,4310),(1780,4301),(1805,4290),(1830,4289),(1855,4287),(1880,4285)]
YTOP0,YEND=238,217
def catmull(P,n=40):
    P=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=map(np.array,(P[i-1],P[i],P[i+1],P[i+2]))
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(np.array(P[-2],float)); return np.array(out)
C=catmull(CTRL); seg=np.hypot(*np.diff(C,axis=0).T); S=np.concatenate([[0],np.cumsum(seg)]); L=S[-1]
def ytop(s):
    f=np.clip(s/L,0,1)
    y=YTOP0-(YTOP0-YEND)*f**1.15-5.5*np.exp(-((f-0.56)/0.07)**2)+1.2*np.sin(s/37.0)*(f<0.93)
    return y
def halfw(s):
    return 15+6*np.sin(s/53+1)+3.5*np.sin(s/23+0.4)+24*np.exp(-(np.maximum(s,0)/75)**2)-6*np.exp(-((s-L)/30)**2)
def noise(x,z,sc=1.0):
    return (np.sin(x*.091*sc+z*.057*sc+1.3)+0.6*np.sin(x*.23*sc-z*.19*sc)+0.35*np.sin(x*.47*sc+z*.61*sc+2))/1.95
def build(G):
    x0,z0,x1,z1=BOX; zz,xx=np.mgrid[z0:z1+1,x0:x1+1].astype(float)
    # nearest centreline sample (vectorised in strips)
    best=np.full(xx.shape,1e9); bs=np.zeros(xx.shape); side=np.zeros(xx.shape)
    tang=np.gradient(C,axis=0); tang/=np.hypot(*tang.T)[:,None]
    for i in range(0,len(C)):
        d=(xx-C[i,0])**2+(zz-C[i,1])**2; m=d<best
        best[m]=d[m]; bs[m]=S[i]
        side[m]=(xx[m]-C[i,0])*tang[i,1]-(zz[m]-C[i,1])*tang[i,0]
    dist=np.sqrt(best)
    # beyond the north tip: along-axis overshoot a
    t0=tang[0]; a=-((xx-C[0,0])*t0[0]+(zz-C[0,1])*t0[1]); a=np.maximum(a,0)
    north=(bs==0)&(a>0)
    lat=np.where(north,np.abs((xx-C[0,0])*t0[1]-(zz-C[0,1])*t0[0]),dist)
    s=bs; Yt=ytop(s); w=halfw(s)+1.5*noise(xx,zz,0.7)
    crown=np.minimum(4,0.010*np.maximum(lat-4,0)**2)*(1-np.exp(-((s-L)/25)**2))+0.8*np.maximum(noise(xx,zz,2.0),0)*(lat>5)
    top=Yt-crown
    jit=((np.sin(xx*12.9898+zz*78.233)*43758.5453)%1.0)
    ks=8.0+2.2*np.sin(s/41+2)+1.2*noise(xx,zz,1.3)+1.6*(jit-0.5)+0.8*noise(xx,zz,3.1)
    H=np.where(lat<=w,top,Yt-crown-ks*(lat-w))
    H=np.where(north,H-2.8*a+0.8*noise(xx,zz,1.7),H)
    # talus foot: cone of slope 1.25 below the cliffs, no higher than old ground+12
    cone=np.zeros((25,25)); r=np.hypot(*np.mgrid[-12:13,-12:13]); cone=-1.25*r; cone[r>12]=-1e9
    T=ndimage.grey_dilation(H,structure=cone,mode='nearest')
    T=np.minimum(T,G+12+2*noise(xx,zz,1.1))
    Hf=np.maximum(H,T)
    # keep west of the existing road with a buffer, and inside the box margin
    rz=[p[0] for p in ROAD]; rx=[p[1] for p in ROAD]
    lim=np.interp(zz,rz,rx,left=1e9,right=4285)-6+1.5*noise(xx,zz,1.5)
    fade=np.clip((lim-xx)/1.5,0,1)
    edge=np.minimum.reduce([xx-x0,x1-xx,zz-z0,z1-zz]); fade*=np.clip(edge/8,0,1)
    target=np.where(Hf>G,G+(Hf-G)*fade,G)
    return np.floor(target).astype(int),dict(s=s,lat=lat,north=north,a=a,Yt=Yt,w=w)
