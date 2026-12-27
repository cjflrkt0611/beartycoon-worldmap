"""세계 좌표 그림도구. Sc(V[y,z,x], (x0,y0,z0)), pic(장면, 눈, 볼곳, 화각) — 27-0 햇빛그림.py 를 세계 좌표로.
겉모습 그림: 질감·햇빛 그림자·구석 어둠. 햇빛그림.py <npz> <번호,…>. 반 칸 격자와 거리장으로 빠르게 쏨. 상자 가운데 (4968,3493)."""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path.insert(0,str(H_.parents[0]/'24-1')); from 빛그림 import *; from 빛그림 import _t
PVV=W/'Preview/28-0'; NIGHT=False; CAVE=False
def ids(keys):
    o=[]
    for k in keys:
        k=str(k); n=k.split('[')[0].split(':')[-1]; pr=dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}; o.append(io.REG.get(n,**pr))
    return np.array(o,np.int32)
def half(V):
    """반 칸 격자(위아래·앞뒤·좌우 2배)"""
    H,Z,X=V.shape; g=np.zeros((H*2,Z*2,X*2),bool); u,inv=np.unique(V,return_inverse=True); inv=inv.reshape(V.shape); tb=np.zeros((len(u),2,2,2),bool)
    for j,i in enumerate(u):
        n=io.REG.names[i]
        if n in('air','iron_chain','short_grass','candle','tripwire','light') : continue
        t=np.zeros((8,8,8),bool)
        for b in boxes(int(i)):
            a=[int(np.floor(v*8+.01)) for v in b[:3]]; c=[max(int(np.ceil(v*8-.01)),a_+1) for v,a_ in zip(b[3:],a)]; t[a[1]:min(c[1],8),a[2]:c[2],a[0]:c[0]]=1
        if n in('lantern','soul_lantern'): t[:]=0; t[0:4,0:4,0:4]=1
        if n.endswith('_fence'): t[:]=0; t[:,0:4,0:4]=1
        if n in('water','lava'): t[:]=1
        if n in('wheat','carrots','potatoes','beetroots'): t[0:6 if n=='wheat' else 3]=1
        tb[j]=t.reshape(2,4,2,4,2,4).mean((1,3,5))>.12
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): g[a::2,b::2,c::2]=tb[:,a,b,c][inv]
    return g
CROP={'wheat':(198,170,70),'carrots':(70,130,45),'potatoes':(85,140,55),'beetroots':(95,110,50),'lava':(255,120,20),'dirt_path':(150,120,66),'chain':(60,62,70),'iron_chain':(60,62,70),'potted_poppy':(190,50,40),'potted_dandelion':(230,200,50),'potted_azure_bluet':(220,230,225)}
def alb(nm,top):
    if nm.startswith('smooth_sandstone'): return _t('sandstone',True)
    if nm in CROP: return np.ones((16,16,3),np.float32)*np.array(CROP[nm],np.float32)*(.85+.3*np.random.default_rng(3).random((16,16,1))).astype(np.float32)
    if nm=='farmland': return _t('farmland_moist',True) if top else _t('dirt',False)
    if nm.endswith('_fence') or nm.endswith('_fence_gate'): nm=nm.split('_fence')[0]+'_planks'
    if nm=='hay_block': return _t('hay_block_top' if top else 'hay_block_side',False)
    if nm=='water': return np.ones((16,16,3),np.float32)*np.array([52,110,190],np.float32)
    if nm.startswith('waxed_'): nm=nm[6:]
    return tex(nm,top)
class Sc:
    def __init__(s,V,O):
        s.O=O
        s.V=V; s.G=half(V); s.D=np.minimum(ND.distance_transform_cdt(~s.G,'chessboard'),60).astype(np.uint8); f=(V!=AIR); so=s.G.reshape(V.shape[0],2,V.shape[1],2,V.shape[2],2).mean((1,3,5)).astype(np.float32); s.oc=ND.gaussian_filter(so,1.4)
        E=np.zeros(V.shape+(3,),np.float32)
        for i in np.unique(V):
            if io.REG.names[i] in EM or io.REG.names[i] in EX: E[V==i]=(EM|EX)[io.REG.names[i]]
        s.L=np.stack([ND.gaussian_filter(E[...,c],1.8)*4+ND.gaussian_filter(E[...,c],4)*9 for c in range(3)],-1) if E.any() else None
    def march(s,o,d,mx):
        """o,d (n,3) 칸 단위 x,y,z(배열 좌표). 맞은 거리(없으면 inf), 마지막 넘은 축"""
        n=len(o); t=np.zeros(n); hit=np.zeros(n,bool); act=np.arange(n); L=np.array([s.G.shape[2],s.G.shape[0],s.G.shape[1]]); D2=d*2; O2=o*2
        inv=1/np.where(abs(D2)<1e-9,1e-9,D2); axl=np.ones(n,np.int8)
        for _ in range(900):
            p=O2[act]+D2[act]*t[act][:,None]; c=np.floor(p+np.sign(D2[act])*1e-5).astype(np.int32); ins=((c>=0)&(c<L)).all(1); out=~ins&(((p[:,1]>L[1])&(D2[act][:,1]>=0))|((p<-2)&(D2[act]<0)).any(1)|((p>L+2)&(D2[act]>0)).any(1))
            dd=np.ones(len(act),np.int32)*3; q=np.nonzero(ins)[0]; dd[q]=s.D[c[q,1],c[q,2],c[q,0]]; h=dd==0; hit[act[h]]=1
            # 거리장: dd 칸 안은 비었으니 (dd-1) 칸만큼 큰 상자 끝까지, 가까우면 한 칸씩
            r=np.maximum(dd-1,0)[:,None]; lo=c-r; hi=c+1+r; iv=inv[act]; tx=np.where(iv>0,(hi-O2[act])*iv,(lo-O2[act])*iv); k=tx.argmin(1); tn=tx[np.arange(len(act)),k]; mv=~h; a=act[mv]; t[a]=np.maximum(tn[mv],t[a]+1e-6); axl[a]=k[mv]
            act=act[~h&~out&(t[act]<mx)]
            if not len(act): break
        return np.where(hit,t,np.inf),axl
EX={'lava':(1.,.36,.05),'magma_block':(.45,.12,.02),'gold_block':(.0,.0,.0),'campfire':(1.,.5,.12),'soul_campfire':(.1,.7,.9)}
def pic(s,eye,look,fov,size=(960,600),sun=(.5,.62,.6),ss=2,title=None):
    V=s.V; o0=-np.array(s.O,float)+[.5,0,.5]; e=np.array(eye,float)+o0; l=np.array(look,float)+o0; f=l-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov/2)); WW,HH=size[0]*ss,size[1]*ss
    px=(np.arange(WW)+.5)/WW*2-1; py=1-(np.arange(HH)+.5)/HH*2; D=f+px[None,:,None]*t*r+py[:,None,None]*t*HH/WW*u; D/=np.linalg.norm(D,axis=2,keepdims=True); D=D.reshape(-1,3); n=len(D); S_=np.array(sun,float); S_/=np.linalg.norm(S_)
    v=np.clip(.5-D[:,1]*1.4,0,1)[:,None]; im=((np.array((88,142,214))*(1-v)+np.array((214,226,232))*v)/255)**2.
    im=im.astype(np.float32)*(np.array((.035,.04,.07),np.float32) if NIGHT else 1)
    for k in range(0,n,400000):
        d=D[k:k+400000]; o=np.repeat(e[None],len(d),0); T_,ax=s.march(o,d,700.); q=np.nonzero(np.isfinite(T_))[0]
        if not len(q): continue
        P=e+d[q]*T_[q][:,None]; a=ax[q]; N=np.zeros((len(q),3)); N[np.arange(len(q)),a]=-np.sign(d[q,a]); b=np.clip(np.floor(P-N*.02).astype(int),0,[V.shape[2]-1,V.shape[0]-1,V.shape[1]-1]); ii=V[b[:,1],b[:,2],b[:,0]]; pf=P-np.floor(P); uu=np.where(a==0,pf[:,2],pf[:,0]); vv=np.where(a==1,pf[:,2],1-pf[:,1]); al=np.zeros((len(q),3),np.float32); em=np.zeros_like(al); far=np.clip((T_[q]*t/ (size[0]/2)*16/1.5),0,1)[:,None]
        for i in np.unique(ii):
            nm=io.REG.names[i]
            for aa in (0,1):
                w=np.nonzero((ii==i)&((a==1)==(aa==1)))[0]
                if len(w): tx=alb(nm,aa==1)[...,:3]/255; al[w]=tx[np.clip((vv[w]*16).astype(int),0,15),np.clip((uu[w]*16).astype(int),0,15)]*(1-far[w])+tx.mean((0,1))*far[w]
            if nm in EM: em[ii==i]=EM[nm]
        dif=np.clip(N@S_,0,1); w=np.nonzero(dif>0)[0]; sh=np.zeros(len(q)); ts,_=s.march(P[w]+N[w]*.03,np.repeat(S_[None],len(w),0),260.); sh[w]=~np.isfinite(ts)
        X=P+N*.9; sm=lambda A: ND.map_coordinates(A,[X[:,1]-.5,X[:,2]-.5,X[:,0]-.5],order=1,mode='nearest'); ao=np.clip(1.3-1.35*sm(s.oc),.35,1); li=0 if s.L is None else np.stack([sm(s.L[...,c]) for c in range(3)],-1)*.35
        up=(.72+.28*np.clip(N[:,1],-1,1)+.1*abs(N[:,0])); c=al**2.*((np.array((.36,.31,.30) if CAVE else (.05,.065,.12) if NIGHT else (.44,.50,.62))*(ao*up)[:,None])+np.array((0,0,0) if CAVE else (.03,.04,.07) if NIGHT else (1.2,1.05,.84))*(dif*sh)[:,None]+li*(3 if NIGHT else 1))+em*(.9 if NIGHT else .5)
        fg=np.clip((T_[q]-160)/600,0,.6)[:,None]; im[k+q]=c*(1-fg)+np.array((.02,.025,.05) if NIGHT else (.62,.70,.78))*fg
    im=im.reshape(size[1],ss,size[0],ss,3).mean((1,3)); im=np.clip(im*1.12,0,1)**.5; I=Image.fromarray((im*255).astype(np.uint8))
    if title: ImageDraw.Draw(I).text((10,6),title,font=ImageFont.truetype('malgun.ttf',24),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    return I
