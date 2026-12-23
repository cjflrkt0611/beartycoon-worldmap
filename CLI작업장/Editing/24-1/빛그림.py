"""빛이 나는 블록·그림자·구석 어둠이 있는 그림 도구(메모리 모형 전용). shot(m, 눈, 볼곳, ...)"""
import sys; from pathlib import Path; W=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(W/'Editing/23-1'),str(W/'Editing/22-8/검토')]
from lib import *; import 시안그림 as S; from PIL import Image,ImageDraw,ImageFont; from scipy import ndimage as ND
R=lambda n,**k:io.REG.get(n,**k); AIR=R('air'); Q=8
_t=S.ns['tex']
def tex(n,top):
    if 'quartz' in n and 'pillar' not in n and 'bricks' not in n and 'chiseled' not in n: n='quartz_block'
    if n=='smooth_basalt': top=False
    if n in GL: return np.ones((16,16,3),np.float32)*GL[n]*.62+_t(n,top)*.38
    return _t(n,top)
GL={'light_blue_stained_glass':np.array([70,185,255],np.float32),'cyan_stained_glass':np.array([60,225,225],np.float32),'lime_stained_glass':np.array([90,255,130],np.float32),'orange_stained_glass':np.array([255,140,40],np.float32)}
EM={'light_blue_stained_glass':(.12,.5,1.),'cyan_stained_glass':(.1,.85,.85),'lime_stained_glass':(.2,1.,.4),'orange_stained_glass':(1.,.45,.08),'sea_lantern':(.55,.85,.95),'ochre_froglight':(1.,.72,.25),'shroomlight':(1.,.5,.15),'verdant_froglight':(.55,1.,.6),'pearlescent_froglight':(.95,.7,.95),'soul_lantern':(.15,.7,.8),'lantern':(1.,.6,.2),'glowstone':(1.,.7,.3),'resin_bricks':(.28,.08,.01),'soul_fire':(.1,.7,.9)}
class M:
    def __init__(s,X=30,Z=30,Y0=12,Y1=40,ground=True):
        s.X,s.Z,s.Y0=X,Z,Y0; s.V=np.full((Y0+Y1,2*Z+1,2*X+1),AIR)
        if ground: s.V[:Y0-1]=R('dirt'); s.V[Y0-1]=R('grass_block',snowy='false')
        y,z,x=np.mgrid[-Y0:Y1,-Z:Z+1,-X:X+1]; s.y,s.z,s.x=y,z,x
    def p(s,x,y,z,i):
        x,y,z=int(round(x)),int(round(y)),int(round(z))
        if abs(x)<=s.X and abs(z)<=s.Z and 0<=y+s.Y0<len(s.V): s.V[y+s.Y0,z+s.Z,x+s.X]=i
    def g(s,x,y,z): return s.V[y+s.Y0,z+s.Z,x+s.X]
    def f(s,k,i): s.V[k]=i
def grid(V):
    H,ZN,XN=V.shape; g=np.zeros((H*Q,ZN*Q,XN*Q),bool)
    for i in np.unique(V):
        t=np.zeros((Q,Q,Q),bool)
        for b in boxes(int(i)):
            a=[int(np.floor(v*Q+.01)) for v in b[:3]]; c=[max(int(np.ceil(v*Q-.01)),a_+1) for v,a_ in zip(b[3:],a)]; t[a[1]:min(c[1],Q),a[2]:c[2],a[0]:c[0]]=1
        n=io.REG.names[i]
        if not t.any() and n in('lantern','soul_lantern'): t[1:5,2:6,2:6]=1
        if not t.any(): continue
        if t.all(): g|=np.repeat(np.repeat(np.repeat(V==i,Q,0),Q,1),Q,2); continue
        for Y,Zz,X in np.argwhere(V==i): g[Y*Q:Y*Q+Q,Zz*Q:Zz*Q+Q,X*Q:X*Q+Q]|=t
    return g
def shot(m,eye,look,size=(620,520),fov=55,sun=(.55,.62,.75),sunc=(1.15,.98,.78),amb=(.42,.47,.58),sky=((112,150,205),(235,205,170)),maxd=90,glow=1.,fog=None,title=None):
    V=m.V; G=grid(V); H,ZN,XN=V.shape; O=np.array([m.X,m.Y0,m.Z],float)+np.array([.5,0,.5]); e=np.array(eye,float)+O; l=np.array(look,float)+O
    f=l-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov/2)); WW,HH=size
    px=(np.arange(WW)+.5)/WW*2-1; py=1-(np.arange(HH)+.5)/HH*2; D=f+px[None,:,None]*t*r+py[:,None,None]*t*HH/WW*u; D/=np.linalg.norm(D,axis=2,keepdims=True); D=D.reshape(-1,3); n=len(D)
    act=np.arange(n); hit=np.zeros(n,bool); PP=np.zeros((n,3)); NN=np.zeros((n,3)); LIM=np.array([XN,H,ZN])*Q; pv=np.floor(np.tile(e*Q,(n,1))).astype(np.int32); dist=np.full(n,float(maxd)); st=.05
    s=0.
    while s<maxd and len(act):
        s+=st*(1 if s<30 else 1.6); P=e+D[act]*s; c=np.floor(P*Q).astype(np.int32); ok=((c>=0)&(c<LIM)).all(1); h=np.zeros(len(act),bool); h[ok]=G[c[ok,1],c[ok,2],c[ok,0]]
        if h.any():
            k=np.nonzero(h)[0]; a=act[k]; d=c[k]!=pv[a]; ax=np.where(d[:,1],1,np.where(d[:,0],0,2)); PP[a]=P[k]; NN[a,ax]=-np.sign(D[a,ax]); hit[a]=1; dist[a]=s
        pv[act]=c; act=act[~h]
        if int(s/st)%200==0 and s>40: act=act[((e+D[act]*s)[:,1]<H+1)|(D[act][:,1]<0)]
    q=np.nonzero(hit)[0]; P=PP[q]; Nn=NN[q]; b=np.clip(np.floor(P-Nn*.02).astype(int),0,[XN-1,H-1,ZN-1]); ii=V[b[:,1],b[:,2],b[:,0]]; ax=np.abs(Nn).argmax(1)
    alb=np.zeros((len(q),3),np.float32); em=np.zeros((len(q),3),np.float32); pf=P-np.floor(P); uu=np.where(ax==0,pf[:,2],pf[:,0]); vv=np.where(ax==1,pf[:,2],1-pf[:,1])
    for i in np.unique(ii):
        nm=io.REG.names[i]
        for a in range(3):
            k=np.nonzero((ii==i)&(ax==a))[0]
            if len(k): alb[k]=tex(nm,a==1)[np.clip((vv[k]*16).astype(int),0,15),np.clip((uu[k]*16).astype(int),0,15)]/255
        if nm in EM: em[ii==i]=EM[nm]
    solid=ND.zoom(G,1/Q,order=0) if False else G[Q//2::Q,Q//2::Q,Q//2::Q].astype(np.float32); oc=ND.gaussian_filter(solid,1.3)
    E=np.zeros(V.shape+(3,),np.float32)
    for i in np.unique(V):
        nm=io.REG.names[i]
        if nm in EM: E[V==i]=EM[nm]
    ex=ND.binary_dilation(solid<.5); E*=ex[...,None]; L_=sum(np.stack([ND.gaussian_filter(E[...,c],sg)*w for c in range(3)],-1) for sg,w in((1.1,2.2),(2.6,6.),(5.5,14.)))
    sm=lambda A,X: ND.map_coordinates(A,[X[:,1]-.5,X[:,2]-.5,X[:,0]-.5],order=1,mode='nearest')
    ao=np.clip(1.25-1.35*sm(oc,P+Nn*.9),.25,1); li=np.stack([sm(L_[...,c],P+Nn*.7) for c in range(3)],-1)*glow
    S_=np.array(sun,float); S_/=np.linalg.norm(S_); dif=np.clip(Nn@S_,0,1); lit=dif>0; X=P+Nn*.1; idx=np.nonzero(lit)[0]
    for k in range(1,260):
        c=np.floor((X[idx]+S_*k*.14)*Q).astype(int); ok=((c>=0)&(c<LIM)).all(1); b_=np.zeros(len(idx),bool); b_[ok]=G[c[ok,1],c[ok,2],c[ok,0]]; lit[idx[b_]]=0; idx=idx[~b_&ok]
        if not len(idx): break
    up=.8+.2*Nn[:,1]+.06*np.abs(Nn[:,0]); al=alb**2.0
    col=al*((np.array(amb)*(ao*up)[:,None])+np.array(sunc)*(dif*lit)[:,None]+li)+al*em*1.15+em**1.3*.10
    v=(np.arange(HH)/HH)[:,None]; sk=(np.array(sky[0])*(1-v)+np.array(sky[1])*v)/255; im=np.repeat(sk[:,None]**2.0,WW,1).reshape(-1,3).astype(np.float32); im[q]=col
    if fog: k=np.clip(dist/fog[1],0,1)[:,None]**1.4; im=im*(1-k*fog[2])+np.array(fog[0])*k*fog[2]
    g=np.zeros((n,3),np.float32); g[q]=em*(em.max(1)>.35)[:,None]; g=g.reshape(HH,WW,3); im=im.reshape(HH,WW,3); im+=sum(np.stack([ND.gaussian_filter(g[...,c],sg) for c in range(3)],-1)*w for sg,w in((3,.12),(12,.2),(34,.22)))
    im=im*1.25; im=im*(1+im/6)/(1+im*.8); im=np.clip(im*1.35,0,1)**(1/2.0); I=Image.fromarray((im*255).astype(np.uint8))
    if title: ImageDraw.Draw(I).text((8,5),title,font=S.F,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
    return I
