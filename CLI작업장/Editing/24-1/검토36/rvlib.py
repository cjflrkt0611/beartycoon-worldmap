import sys,os,math,time,json,threading
sys.dont_write_bytecode=True
R24=r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1'; sys.path[:0]=[R24,R24+'/보정시험']
from 손님 import *
import 손님 as _g, 사당퍼즐3 as Q3, 사당퍼즐2 as Q2, 사당방 as RB
NONE={'air','light','lava','water','end_rod','lantern','rail','sweet_berry_bush','campfire_x'}
EPS=1e-7
class PB(Bot):
    """바닐라 충돌(계단 오르기 0.6 포함)"""
    grid=None; upd=None; hist=None; nojump=True
    def shapes(s,x0,y0,z0,x1,y1,z1):
        o=[]
        for x in range(math.floor(x0-1e-6),math.floor(x1+1e-6)+1):
            for y in range(math.floor(y0-1e-6)-1,math.floor(y1+1e-6)+1):
                for z in range(math.floor(z0-1e-6),math.floor(z1+1e-6)+1):
                    for b in s.grid(x,y,z): o.append((x+b[0],y+b[1],z+b[2],x+b[3],y+b[4],z+b[5]))
        return o
    @staticmethod
    def ax(d,k,b,S):
        if abs(d)<1e-7: return 0.
        i,j=[q for q in range(3) if q!=k]
        for c in S:
            if b[i]+EPS<c[i+3] and b[i+3]-EPS>c[i] and b[j]+EPS<c[j+3] and b[j+3]-EPS>c[j]:
                if d>0:
                    if c[k]>=b[k+3]-EPS: d=min(d,c[k]-b[k+3])
                else:
                    if c[k+3]<=b[k]+EPS: d=max(d,c[k+3]-b[k])
        return 0. if abs(d)<1e-7 else d
    def coll(s,v,b,S):
        r=[0.,0.,0.]; b=list(b)
        for k in ((1,2,0) if abs(v[0])<abs(v[2]) else (1,0,2)):
            r[k]=s.ax(v[k],k,b,S); b[k]+=r[k]; b[k+3]+=r[k]
        return r
    def tick(s):
        v=s.v
        for k in range(3):
            if abs(v[k])<.003: v[k]=0.
        wx,wz=s.wish; n=math.hypot(wx,wz); wx,wz=(wx/n*.98,wz/n*.98) if n else (0,0); sp=.13 if s.sprint else .1
        if s.sneak: wx*=.3; wz*=.3
        if s.jump and s.gr and not s.nojump:
            v[1]=.42
            if s.sprint and n: v[0]+=wx/.98*.2; v[2]+=wz/.98*.2
        if s.gr: f,a=.546,sp
        else: f,a=.91,(.026 if s.sprint else .02)
        v[0]+=wx*a; v[2]+=wz*a
        p=s.pos; b=(p[0]-.3,p[1],p[2]-.3,p[0]+.3,p[1]+1.8,p[2]+.3)
        S=s.shapes(min(b[0],b[0]+v[0]),b[1]+min(v[1],0)-.01,min(b[2],b[2]+v[2]),max(b[3],b[3]+v[0]),b[4]+max(v[1],0)+.61,max(b[5],b[5]+v[2]))
        r=s.coll(v,b,S); cx,cy,cz=[abs(r[k]-v[k])>1e-9 for k in range(3)]; gd=cy and v[1]<0
        if (gd or s.gr) and (cx or cz):
            b2=(b[0],b[1]+r[1],b[2],b[3],b[4]+r[1],b[5]) if gd else b
            hs=sorted({round(h,9) for c in S for h in(c[1]-b2[1],c[4]-b2[1]) if 0<=h<=.6 and abs(h-r[1])>1e-9})
            for h in hs:
                r3=s.coll([v[0],h,v[2]],b2,S)
                if r3[0]**2+r3[2]**2>r[0]**2+r[2]**2+1e-12: r=[r3[0],r3[1]+(b2[1]-b[1]),r3[2]]; s.steps+=1; break
        s.pos=[p[k]+r[k] for k in range(3)]; hc=cx or cz
        if cx: v[0]=0.
        if cz: v[2]=0.
        s.gr=gd
        if cy: v[1]=0.
        v[1]=(v[1]+(.05*(s.lev+1)-v[1])*.2 if s.lev is not None else v[1]-.08)*.98; v[0]*=f; v[2]*=f
        s.tx(30,struct.pack('>3dB',*s.pos,int(s.gr)|2*int(hc))); s.tx(13)
    sneak=False; steps=0
    def setsneak(s,on): s.sneak=on; s.tx(43,bytes([32 if on else 0])); s.tx(13)
    def drop(s):
        s.alive=False
        try: s.sk.shutdown(2)
        except OSError: pass
        s.sk.close()
def parse(k):
    n,_,p=k.partition('['); n=n.split(':')[-1]; P=dict(q.split('=') for q in p.rstrip(']').split(',') if '=' in q); return n,P
FULL=[(0,0,0,1,1,1)]
def boxes_of(k):
    n,P=parse(k)
    if n in NONE: return []
    if n.endswith('_carpet'): return [(0,0,0,1,1/16,1)]
    if n.endswith('_slab') and P.get('type')=='bottom': return [(0,0,0,1,.5,1)]
    if n.endswith('_stairs') and P.get('half')=='bottom':
        h={'east':(.5,.5,0,1,1,1),'west':(0,.5,0,.5,1,1),'south':(0,.5,.5,1,1,1),'north':(0,.5,0,1,1,.5)}[P['facing']]; return [(0,0,0,1,.5,1),h]
    return FULL
class Grid:
    def __init__(g,s,k,n=1): g.m=s.rooms[k]; g.k=k; g.n=n; g.T=[None]*len(RB.io.REG.keys); g.O={}
    def __call__(g,x,y,z):
        x-=g.n*256; y-=64; z-=g.k*256
        if (x,y,z) in g.O: return g.O[x,y,z]
        a,b,c=y+g.m.Y0,z+12,x+15; V=g.m.V
        if not(0<=a<V.shape[0] and 0<=b<V.shape[1] and 0<=c<30): return []
        i=int(V[a,b,c])
        if g.T[i] is None:
            K=str(RB.io.REG.keys[i]); g.T[i]=boxes_of(K)
        return g.T[i]
class S2(Srv):
    def join(s,name,lag=0.):
        b=PB(s.port,name,lag); s.wait(lambda:b.state=='play' and b.pos,20) or print('접속 실패',b.state); return b
    IN='execute in bt_shrine:room '
    def has(s,c): return 'passed' in s.ask(s.IN+'run execute '+c).lower() if not c.startswith('if') and not c.startswith('unless') else 'passed' in s.ask(s.IN+c).lower()
    def tag(s,p,t): return t in s.ask(f'tag {p.name} list')
    def put(s,b,k,x,z,y=0,n=1): b.phys=False; b.wish=(0,0); s.to(b,k,x,y,z,n); b.v=[0,0,0]; b.gr=False
    def lvl(s,k,l,n=1):
        if s.st(k,n)!=l: s.ask(s.IN+f'run scoreboard players set {s.core(k,n)} bt_st {l}'); time.sleep(.6)
    def msg(s,b): return [q for q in b.bar[-3:]]
def walk(b,k,P,sprint=False,t=6,tol=.15,n=1,keep=False):
    b.sprint=sprint; b.phys=True; r=True
    for x,z in P:
        e=time.time(); r=False
        while time.time()-e<t:
            dx,dz=n*256+x-b.pos[0],k*256+z-b.pos[2]
            if math.hypot(dx,dz)<tol: r=True; break
            b.wish=(dx,dz); time.sleep(.008)
        if not r: break
    b.wish=(0,0)
    if not keep: time.sleep(.15); b.phys=False; b.v=[0,0,0]
    return r
rl=lambda b,k,n=1:(round(b.pos[0]-n*256,3),round(b.pos[1]-64,3),round(b.pos[2]-k*256,3))
