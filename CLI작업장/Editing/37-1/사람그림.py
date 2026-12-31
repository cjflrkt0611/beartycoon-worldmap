"""스킨 입힌 사람·소품을 세계 그림 위에 얹음(게임 화면이 아니라 계산 그림)"""
from 공용 import *
import 그림도구 as GT, zipfile, os
from 카드 import G as GR,M
import json as _j; MO=_j.load(open('모형/모형.json',encoding='utf8')) if os.path.exists('모형/모형.json') else {}
Z=zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
import io as _io
def item(n):
    n=n.split(':')[1]; n={'clock':'clock_00'}.get(n,n)
    try: return np.array(Image.open(_io.BytesIO(Z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA'),float)[:16,:16]
    except KeyError: return None
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def box(R,t,lo,hi,F): return dict(R=np.array(R,float),t=np.array(t,float),lo=np.array(lo,float),hi=np.array(hi,float),F=F)
def person(k,x,y,z,yaw,pitch,sit):
    from 스킨그리기 import parts,rect
    m=M[k]; A=np.array(Image.open(f'스킨/{k}.png').convert('RGBA'),float); P=parts(m['slim']); s=.9375/16*m['키']; W=Ry(-np.radians(yaw))
    if sit: y=y-.6*m['키']
    B=[]; aw=3 if m['slim'] else 4
    def add(part,R,piv,lo,hi,grow):
        for layer,gr in ((0,0),(1,grow)):
            F={sd:A[v:v+h,u:u+w] for sd in ('top','bot','right','front','left','back') for u,v,w,h in [rect(P[part],layer,sd)]}
            if layer and not any(f[...,3].any() for f in F.values()): continue
            B.append(box(W@R,np.array([x,y,z])+W@(np.array(piv,float)*s),(np.array(lo,float)-gr)*s,(np.array(hi,float)+gr)*s,F))
    ph=np.radians(pitch); add('head',Rx(ph),(0,24,0),(-4,0,-4),(4,8,4),.5); add('body',np.eye(3),(0,24,0),(-4,-12,-2),(4,0,2),.25)
    la=np.radians(81) if sit else 0; sp=np.radians(18) if sit else 0
    add('rl',Ry(-sp)@Rx(-la),(-1.9,12,0),(-2,-12,-2),(2,0,2),.25); add('ll',Ry(sp)@Rx(-la),(1.9,12,0),(-2,-12,-2),(2,0,2),.25)
    aa=np.radians(36 if sit else 0); ra=aa*.5+np.radians(18); RA=Rx(-ra); add('ra',RA,(-5,22,0),(-(aw-1),-10,-2),(1,2,2),.25); add('la',Rx(-aa),(5,22,0),(-1,-10,-2),(aw-1,2,2),.25)
    X=MO.get(k) or {}; solid=lambda c,sh=1.:{f:np.dstack([np.clip(np.array([int(c[i:i+2],16) for i in(0,2,4)])*np.random.default_rng(9).choice([.92,.97,1,1.04],(6,6,1))*sh,0,255),np.full((6,6),255.)]) for f in('top','bot','right','left','front','back')}
    HR0=W@Rx(ph); HT=np.array([x,y,z])+W@(np.array([0,24,0])*s)
    for lo,hi,c,ax,an,o in X.get('모형',[]):   # 머리에 쓴 입체 모형
        r=np.radians(an); L=np.eye(3) if not an else {'x':Rx(r),'y':Ry(r),'z':np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]])}[ax]; o=np.array(o,float)
        B.append(box(HR0@L,HT+HR0@(o*s),(np.array(lo)-o)*s,(np.array(hi)-o)*s,solid(c)))
    if X.get('껍질'):   # 몸통 겉껍질(갑옷 겹): 몸통·팔 1픽셀 부풂
        Q=np.array(Image.open(f'모형/{k}_몸.png').convert('RGBA'),float)
        for u0,v0,w_,h_,d_,R,piv,lo,hi in((16,16,8,12,4,np.eye(3),(0,24,0),(-4,-12,-2),(4,0,2)),(40,16,4,12,4,RA,(-5,22,0),(-3,-10,-2),(1,2,2)),(40,16,4,12,4,Rx(-aa),(5,22,0),(-1,-10,-2),(3,2,2))):
            q=lambda a,b,ww,hh: Q[b:b+hh,a:a+ww]; F=dict(top=q(u0+d_,v0,w_,d_),bot=q(u0+d_+w_,v0,w_,d_),right=q(u0,v0+d_,d_,h_),front=q(u0+d_,v0+d_,w_,h_),left=q(u0+d_+w_,v0+d_,d_,h_),back=q(u0+2*d_+w_,v0+d_,w_,h_))
            B.append(box(W@R,np.array([x,y,z])+W@(np.array(piv,float)*s),(np.array(lo,float)-1)*s,(np.array(hi,float)+1)*s,F))
    if X.get('날개'):   # 등에 접은 날개(겉날개 겹)
        q=np.array(Image.open(f'모형/{k}_날개그림.png').convert('RGBA'),float)
        for sg in(-1,1): r=np.radians(15); B.append(box(W@Rx(r)@np.array([[np.cos(sg*r),-np.sin(sg*r),0],[np.sin(sg*r),np.cos(sg*r),0],[0,0,1]]),np.array([x,y,z])+W@(np.array([sg*5,24,-2.3])*s),(np.array([-10 if sg>0 else 0,-20,-1.]))*s,(np.array([0 if sg>0 else 10,0,1.]))*s,{f:(q if sg>0 else q[:,::-1]) for f in('front','back')}|{f:q[:,:2] for f in('left','right','top','bot')}))
    I=item(m['손'])
    if I is not None:   # 손에 든 것: 앞뒤 세로판
        g=13.6*s if m['손'].split(':')[1] in('brush','stick','fishing_rod') else 9*s; t=np.array([x,y,z])+W@(np.array([-5,22,0])*s)+W@RA@(np.array([-(aw-2)/2,-10,1])*s); h=s*.5; q=I[:,::1]
        B.append(box(W@RA@Rx(np.radians(20)),t,(-h,-g*.15,-g*.2),(h,g*.85,g*.8),{'right':q,'left':q[:,::-1]}))
    else:
        n=m['손'].split(':')[1]; tx=GT.alb('magenta_wool' if 'carpet' in n else n,True); a=np.dstack([tx[...,:3],np.full(tx.shape[:2],255.)]); g=6*s; t=np.array([x,y,z])+W@(np.array([-5,22,0])*s)+W@RA@(np.array([-(aw-2)/2,-11,1])*s); hh=.6*s if 'carpet' in n else g/2
        B.append(box(W@RA,t,(-g/2,-hh,-g/2),(g/2,hh,g/2),{f:a for f in('top','bot','right','left','front','back')}))
    return B
def prop(p):
    if p[0]=='b':
        n,_,st=p[1].partition('['); x,y,z=p[2:5]; s=p[5]; 
        def bl(lo,hi):
            F={}
            for f in('top','bot','right','left','front','back'):
                t=np.array(Image.open(_io.BytesIO(Z.read(f"assets/minecraft/textures/block/cauldron_{'top' if f in('top','bot') else 'side'}.png"))).convert('RGB'),float)[:16,:16] if 'cauldron' in n else GT.alb(n,f in('top','bot')); F[f]=np.dstack([t[...,:3],np.full(t.shape[:2],255.)])
            return box(np.eye(3),(x,y,z),np.array(lo)*s,np.array(hi)*s,F)
        def co(lo,hi,c,R=0): F={f:np.dstack([np.full((2,2,3),[int(c[i:i+2],16) for i in(0,2,4)]).astype(float),np.full((2,2),255.)]) for f in('top','bot','right','left','front','back')}; m=(np.array(lo)+hi)/2; h=(np.array(hi)-lo)/2; return box(Ry(R),np.array((x,y,z))+m*s,-h*s,h*s,F)
        if n=='torch': return [co((.44,0,.44),(.56,.5,.56),'7a5a34'),co((.43,.5,.43),(.57,.64,.57),'ffd75a')]
        if n=='campfire': return [co((.06,0,.08),(.31,.25,.92),'6b4a2c'),co((.69,0,.08),(.94,.25,.92),'6b4a2c'),co((.08,.2,.1),(.92,.42,.32),'7a5634'),co((.08,.2,.68),(.92,.42,.9),'7a5634'),co((.3,.4,.3),(.7,.85,.7),'ff9a34',.7),co((.38,.8,.38),(.62,1.2,.62),'ffd25a',.3)]
        if 'stairs' in n: return [bl((0,0,0),(1,.5,1)),bl((0,.5,0),(1,1,.5))]
        if n=='lantern': return [bl((.31,0,.31),(.69,.44,.69)),bl((.38,.44,.38),(.62,.56,.62))]
        return [bl((0,0,0),(1,1,1))]
    _,it,x,y,z,s,yaw,lie=p; I=item(it)
    if I is None: return []
    R=Ry(-np.radians(yaw))@(Rx(np.radians(90)) if lie else np.eye(3)); return [box(R,(x,y,z),(-s/2,-s/2,-s/32),(s/2,s/2,s/32),{'front':I,'back':I[:,::-1]})]
def horse(x,y,z,yaw):
    W=Ry(-np.radians(yaw)); c=lambda col:{f:np.dstack([np.full((8,8,3),col)*np.random.default_rng(3).choice([.94,1,1.05],(8,8,1)),np.full((8,8),255.)]) for f in('top','bot','right','left','front','back')}; b,d=(150,98,58),(60,40,28); u=1.1/16
    q=lambda lo,hi,col,R=np.eye(3),p=(0,0,0): box(W@R,np.array([x,y,z])+W@(np.array(p,float)*u),np.array(lo,float)*u,np.array(hi,float)*u,c(col))
    return [q((-5,11,-11),(5,21,11),b)]+[q((a,0,e),(a+4,11,e+4),b if h else d) for a in(-5,1) for e in(-11,7) for h in(1,)]+[q((-2,0,-4),(2,13,3),b,Rx(np.radians(35)),(0,17,9)),q((-3,10,-3),(3,15,4),b,Rx(np.radians(35)),(0,17,9)),q((-2,10,4),(2,14,9),b,Rx(np.radians(35)),(0,17,9)),q((-1,1,-6),(1,16,-4),d,Rx(np.radians(35)),(0,17,9)),q((-1.5,-12,-1),(1.5,2,1.5),d,Rx(np.radians(15)),(0,19,-11))]
FA=[('right',0,-1),('left',0,1),('bot',1,-1),('top',1,1),('back',2,-1),('front',2,1)]
def draw(V,O,Bs,eye,look,fov,size,title=None,bub=(),feet=(),ss=2,cut=None):
    sc=GT.Sc(V,O) if V is not None else None; w,h=size[0]*ss,size[1]*ss; e=np.array(eye,float); f=np.array(look,float)-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov/2))
    px=(np.arange(w)+.5)/w*2-1; py=1-(np.arange(h)+.5)/h*2; D=f+px[None,:,None]*t*r+py[:,None,None]*t*h/w*u; D/=np.linalg.norm(D,axis=2,keepdims=True); d=D.reshape(-1,3); n=len(d)
    if sc is not None:
        im=np.array(GT.pic(sc,eye,look,fov,size=(w,h),ss=1),float).reshape(-1,3); o0=-np.array(O,float); best=np.concatenate([sc.march(np.repeat((e+o0)[None],len(a),0),a,200.)[0] for a in np.array_split(d,6)])
        P=e+d*np.where(np.isfinite(best),best,1e6)[:,None]
        for fx,fy,fz,rad in feet: m=np.hypot(P[:,0]-fx,P[:,2]-fz); k=(m<rad)&(abs(P[:,1]-fy)<.6); im[k]*=(.62+.38*(m[k]/rad)**2)[:,None]
    elif cut: im=np.tile(np.array(cut,float),(n,1)); best=np.full(n,np.inf)
    else: im=np.repeat(np.linspace(1,0,h)[:,None,None]*np.array([[[36,40,34]]])+np.array([196,204,190]),w,1).reshape(-1,3); best=np.full(n,np.inf)
    sun=np.array((.5,.62,.6)); sun/=np.linalg.norm(sun)
    for b in Bs:
        c=b['t']+b['R']@((b['lo']+b['hi'])/2)-e; rad=np.linalg.norm(b['hi']-b['lo'])/2; L=np.linalg.norm(c); q=np.nonzero(d@(c/L)>np.cos(np.arcsin(min(1,rad/L))+.002))[0] if L>rad else np.arange(n)
        if not len(q): continue
        o=b['R'].T@(e-b['t']); dl=d[q]@b['R']; dl=np.where(abs(dl)<1e-9,1e-9,dl); t0=(b['lo']-o)/dl; t1=(b['hi']-o)/dl; n_=np.minimum(t0,t1); x_=np.maximum(t0,t1); a0=n_.max(1); a1=x_.min(1); ok=a1>np.maximum(a0,0)
        for tt,ax,ent in ((a1,x_.argmin(1),0),(a0,n_.argmax(1),1)):   # 뒷면 먼저(겉층 구멍 안쪽), 앞면이 덮음
            p=o+dl*tt[:,None]; uu=(p-b['lo'])/(b['hi']-b['lo'])
            for nm,axn,sg in FA:
                if nm not in b['F']: continue
                k=ok&(ax==axn)&(((dl[:,axn]<0)==(sg>0))==bool(ent))&(tt>0)&(tt<best[q]+1e-4)
                if not k.any(): continue
                T=b['F'][nm]; a,c2,g=uu[k,0],uu[k,1],uu[k,2]; U,Vv={'front':(a,1-c2),'back':(1-a,1-c2),'right':(g,1-c2),'left':(1-g,1-c2),'top':(a,g),'bot':(a,g)}[nm]
                tx=T[np.clip((Vv*T.shape[0]).astype(int),0,T.shape[0]-1),np.clip((U*T.shape[1]).astype(int),0,T.shape[1]-1)]; al=tx[:,3]>25; N=b['R'][:,axn]*sg; sh=.62+.12*N[1]+.42*max(0,N@sun); i=q[k][al]; im[i]=np.clip(tx[al,:3]*sh,0,255); best[i]=tt[k][al]
    if cut: return np.dstack([np.clip(im,0,255).reshape(h,w,3),np.isfinite(best).reshape(h,w)*255.]).astype(np.uint8)
    I=Image.fromarray(np.clip(im,0,255).reshape(h,w,3).astype(np.uint8)).resize(size,Image.LANCZOS); dr=ImageDraw.Draw(I,'RGBA')
    for (bx,by,bz),txt,st in bub:
        v=np.array((bx,by,bz),float)-e; zz=v@f
        if zz<=0: continue
        X=((v@r)/zz/t+1)/2*size[0]; Y=(1-(v@u)/zz/t*w/h)/2*size[1]; F_=ImageFont.truetype('malgun.ttf',17 if st else 14); wd=300; L=['']
        for word in txt.split(' '):
            if L[-1] and dr.textlength(L[-1]+' '+word,font=F_)>wd: L.append(word)
            else: L[-1]=(L[-1]+' '+word).strip()
        lh=23 if st else 18; ww=max(dr.textlength(a,font=F_) for a in L); X=min(max(X,ww/2+12),size[0]-ww/2-12); y0=max(4,Y-lh*len(L)-(8 if st else 0)); dr.rectangle([X-ww/2-7,y0-2,X+ww/2+7,y0+lh*len(L)+3],fill=(17,18,17,205 if st else 90)); [dr.text((X,y0+i*lh),a,font=F_,fill=(255,255,255),anchor='ma') for i,a in enumerate(L)]
    if title: dr.text((10,6),title,font=ImageFont.truetype('malgunbd.ttf',22),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    return I
if __name__=='__main__':
    a=sys.argv[1]
    if a=='모습':
        W,H=300,460; ks=list(M); Im=Image.new('RGB',(W*len(ks),H*2))
        for i,k in enumerate(ks):
            for j,(yaw,e) in enumerate(((25,(0,1.5,4.6)),(180+25,(0,1.5,4.6)))): Im.paste(draw(None,None,person(k,0,0,0,yaw,4,False),e,(0,1.02,0),32,(W,H),title=M[k]['이름'] if j==0 else None),(i*W,j*H))
        Im.save(PV/'모습_일곱명.png')
    else:
        n=int(a); g=GR[n-1]; cam=json.load(open('카메라.json',encoding='utf8'))[a]; Bs=[]; bub=[]; ft=[]
        for k,(x,y,z,yaw,pit,sit) in g['사람'].items():
            Bs+=person(k,x,y,z,yaw,pit,sit); b=y-.6*M[k]['키'] if sit else y; top=b+1.8*M[k]['키']; bub.append(((x,top+.42,z),M[k]['이름'],0)); 0 if sit else ft.append((x,y,z,.5))
            q=[t for who,t in g['말'][1 if n in(1,3) else 0]['줄'] if who==k][cam.get('줄',{}).get(k,0)]; bub.append(((x,top+.85,z),q,1))
        for p in g['소품']: Bs+=prop(p)
        if '동물' in g: Bs+=horse(*g['동물'][1:]); ft.append((*g['동물'][1:4],.9))
        x,y,z=list(g['사람'].values())[0][:3]; x,y,z=int(x),int(y),int(z); R_=cam.get('r',56); b=(x-R_,x+R_,z-R_,z+R_,y-14,y+50); V=rdw(*b); I=draw(V,(b[0],b[4],b[2]),Bs,cam['눈'],cam['봄'],cam.get('화각',60),(960,600),title=f"{n}. {g['자리']}",bub=bub,feet=ft); I.save(PV/f'자리_{n}.png')
    print('ok',a)
