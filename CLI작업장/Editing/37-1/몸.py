"""37-7 사람 몸을 쓰지 않는 NPC 모형: 상자를 아무 각도로나 이어 붙임(게임에서는 item_display 한두 개로 세움).
단위 = 플레이어 픽셀(16 = 한 칸), 발밑이 y0, +z 앞, -x 오른손 쪽. 회전 (rx 앞으로 숙임, ry, rz)"""
import numpy as np
def hx(c): return np.array([int(c[i:i+2],16) for i in(0,2,4)],float) if isinstance(c,str) else np.array(c,float)
def mix(c,f): return ''.join('%02x'%int(max(0,min(255,v*f))) for v in hx(c))
def blend(a,b,t): return ''.join('%02x'%int(v) for v in hx(a)*(1-t)+hx(b)*t)
def Rot(rx=0,ry=0,rz=0):
    a,b,c=np.radians([rx,ry,rz]); X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Y@X@Z
def tex(c,w,h,kind,r,side):
    w,h=max(1,int(round(w))),max(1,int(round(h))); y,x=np.mgrid[0:h,0:w]; k=1.05-.13*y/max(h-1,1) if side not in('top','bot') else np.full((h,w),1.07 if side=='top' else .85); k=k*np.ones((h,w))
    if w>3 and h>3: k*=1-.07*((x==0)|(x==w-1)|(y==h-1))
    if kind=='털':
        for i in range(w):
            j=int(r.integers(0,3))
            while j<h: L=int(r.integers(2,5)); k[j:j+L,i]*=r.choice([.84,.93,1.,1.08]); j+=L
    elif kind=='돌':
        q=r.random((h//2+2,w//2+2)); k*=.86+.24*np.kron(q,np.ones((2,2)))[:h,:w]
        if w>5 and h>4:
            a,b=int(r.integers(1,w-2)),0
            for b in range(int(r.integers(0,2)),min(h,int(r.integers(3,6)))): k[b,min(w-1,max(0,a))]*=.68; a+=int(r.integers(-1,2))
    elif kind=='천':
        k*=1-.1*(((x*3+y)%7)==0)-.06*((x%4)==2); k*=r.choice([.97,1,1.03],(h,w))
        if h>4 and side not in('top','bot'): k[-1]*=.8
    elif kind=='나무': k*=np.where((y+(x//5))%3==0,.84,1.)*r.choice([.95,1,1.04],(h,w))
    elif kind=='쇠':
        k*=r.choice([.95,1,1.05],(h,w)); 
        if w>3 and h>3: k[1,1]*=1.35; k[1,w-2]*=1.35; k[h-2,1]*=.7; k[h-2,w-2]*=.7
    elif kind=='빛': k=np.ones((h,w))*r.choice([1.,1.1,1.18],(h,w))
    else: k*=r.choice([.95,1,1,1.04],(h,w))
    return np.dstack([np.clip(hx(c)*k[...,None],0,255),np.full((h,w),255.)])
class Body:
    def __init__(s,seed=1): s.L=[]; s.r=np.random.default_rng(seed); s.S=[(np.eye(3),np.zeros(3))]; s.item=None; s.P=['밑']; s.J={'밑':dict(p=np.zeros(3),R=np.eye(3),up=None)}; s.meta={}   # P 부품 이름, J 부품마다 관절
    def push(s,piv,rot=(0,0,0),mv=(0,0,0),k=1.,part=None,up=None):
        R,t=s.S[-1]; q=Rot(*rot)*k; p=np.array(piv,float)
        if part: s.J[part]=dict(p=t+R@(p+np.array(mv,float)),R=R/np.linalg.norm(R[:,0]),up=up or s.P[-1])
        s.P.append(part or s.P[-1]); s.S.append((R@q,t+R@(p+np.array(mv,float)-q@p)))
    def pop(s): s.S.pop(); s.P.pop()
    def shift(s,v):
        for q in s.L: q['t']=q['t']+np.array(v,float)
        for k,j in s.J.items(): j['p']=j['p']+np.array(v,float)*(k!='밑')
    def box(s,c,sz,col,kind='',rot=(0,0,0),piv=None,art=None,cols=None):
        R,t=s.S[-1]; q=Rot(*rot); c=np.array(c,float); p=c if piv is None else np.array(piv,float); T=t+R@(p+q@(c-p)); w,h,d=sz; F={}
        for f,(a,b) in dict(front=(w,h),back=(w,h),left=(d,h),right=(d,h),top=(w,d),bot=(w,d)).items(): F[f]=tex((cols or {}).get(f,col),a,b,kind,s.r,f)
        for f,x0,y0,rows,pal in art or []:
            for j,l in enumerate(rows):
                for i,ch in enumerate(l):
                    if ch in pal and 0<=y0+j<F[f].shape[0] and 0<=x0+i<F[f].shape[1]: F[f][y0+j,x0+i,:3]=hx(pal[ch])
        k=np.linalg.norm(R[:,0]); h_=np.array(sz,float)/2*k; s.L.append(dict(R=R@q/k,t=T,h=h_,F=F,p=s.P[-1]))
    def two(s,c,sz,col,kind='',rot=(0,0,0),piv=None,**k):
        for g in(1,-1): s.box((c[0]*g,c[1],c[2]),sz,col,kind,(rot[0],rot[1]*g,rot[2]*g),None if piv is None else (piv[0]*g,piv[1],piv[2]),**k)
    def pebble(s,c,sz,col,kind='돌',rot=(0,0,0),art=None):
        w,h,d=sz; s.push(c,rot)
        if h<4.6 or w<7: s.box(c,(w,h*.62,d*.8),col,kind); s.box(c,(w*.8,h*.62,d),col,kind); s.box(c,(w*.78,h,d*.78),mix(col,1.05),kind); s.pop(); return
        s.box(c,(w,h-2,d-2),col,kind); s.box(c,(w-2,h-2.02,d),col,kind,art=art); s.box(c,(w-3,h,d-3),mix(col,1.05),kind); s.pop()
    def eye(s,x,y,z,w=2,h=2,iris='3a2c22',white='f4f0e2',glint=True):   # 두 눈
        for g in(1,-1):
            s.box((x*g,y,z),(w,h,.5),white); s.box((x*g-(w/2-.55)*g*.6,y-.05*h,z+.2),(w*.55,h*.8,.4),iris)
            if glint: s.box((x*g-(w/2-.55)*g*.6+.3,y+h*.2,z+.42),(w*.22,h*.25,.1),'ffffff')
    def lamp(s,x,y,z,c='ffd27a',fr='4a3a2c',k=1.):
        s.box((x,y,z),(3*k,3.4*k,3*k),c,'빛'); s.box((x,y+2.1*k,z),(3.8*k,.8*k,3.8*k),fr); s.box((x,y-2*k,z),(3.8*k,.7*k,3.8*k),fr); s.two((0,0,0),(0.01,0.01,0.01),fr) if 0 else None; s.box((x,y+3.*k,z),(1.2*k,1.2*k,.6*k),fr)
        for a in(-1,1):
            for b in(-1,1): s.box((x+a*1.5*k,y,z+b*1.5*k),(.5*k,3.4*k,.5*k),fr)
    def world(s,x,y,z,yaw,sc,flat=0):   # 그림용 상자 목록
        from 사람그림 import box,Ry
        u=.9375/16*sc; W=Ry(-np.radians(yaw)); o=np.array([x,y,z],float); return [box(W@b['R'],o+W@(b['t']*u),-b['h']*u,b['h']*u,b['F']) for b in s.L]
    def height(s): return max(b['t'][1]+abs(b['R'][1])@b['h'] for b in s.L)
