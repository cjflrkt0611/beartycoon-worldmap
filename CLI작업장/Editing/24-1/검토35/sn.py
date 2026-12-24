"""손님.py + 블록 갱신 반영 + 바닐라에 가까운 걸음(계단 오르기, 달리기, 눈멂이면 달리기 멈춤)"""
from 손님 import *
import 사당퍼즐2 as Q2; _r=json.load(open(REP/"rep/out/reports/registries.json"))
_b=json.load(open(REP/'rep/out/reports/blocks.json')); ST={}
for n,v in _b.items():
    for q in v['states']: ST[q['id']]=n.split(':')[1]
FREE={'air','light','lava','water','end_rod','cave_air','void_air'}; BLD=_r['minecraft:mob_effect']['entries']['minecraft:blindness']['protocol_id']
class B2(Bot):
    def __init__(s,*a,**k): s.O={}; s.blind=False; s.titles=[]; s.names={}; super().__init__(*a,**k)
    def on(s,i,b):
        super().on(i,b)
        if s.state!='play': return
        if i==8:
            v=struct.unpack_from('>q',b)[0]; x=v>>38; z=(v<<26&0xffffffffffffffff); z=(z-(1<<64) if z>>63 else z)>>38; y=v&0xfff; y=y-4096 if y>2047 else y; s.setb(x,y,z,rv(b,8)[0])
        elif i==84:
            v=struct.unpack_from('>Q',b)[0]; sg=lambda a,n:a-(1<<n) if a>>(n-1) else a; sx,sz,sy=sg(v>>42,22),sg(v>>20&0x3fffff,22),sg(v&0xfffff,20); n,p=rv(b,8)
            for _ in range(n): q,p=rv(b,p); l=q&4095; s.setb(sx*16+(l>>8),sy*16+(l&15),sz*16+(l>>4&15),q>>12)
        elif i==132:
            e,p=rv(b); ef,p=rv(b,p)
            if ef==BLD: s.blind=True
        elif i==78:
            e,p=rv(b); ef,p=rv(b,p)
            if ef==BLD: s.blind=False
        elif i==82: s.O={}; s.blind=False
        elif i==121: s.titles.append(b)
    def setb(s,x,y,z,st): s.O[x,y,z]=ST[st] not in FREE; s.names[x,y,z]=ST[st]
    def full(s,x,y,z): return s.O[x,y,z] if (x,y,z) in s.O else s.solid(x,y,z)
    def cells(s,p,g):          # g: 늘린 상자
        x0,y0,z0,x1,y1,z1=g
        return [(x,y,z) for x in range(math.floor(x0+1e-7),math.floor(x1-1e-7)+1) for y in range(math.floor(y0+1e-7),math.floor(y1-1e-7)+1) for z in range(math.floor(z0+1e-7),math.floor(z1-1e-7)+1) if s.full(x,y,z)]
    def slide(s,p,d,k):          # k축으로 d 만큼, 막히면 줄어든 값
        if abs(d)<1e-9: return 0.
        b=[p[0]-.3,p[1],p[2]-.3,p[0]+.3,p[1]+1.8,p[2]+.3]; g=b[:]; g[k+(3 if d>0 else 0)]+=d
        for c in s.cells(p,g):
            if d>0: e=c[k]-b[k+3]; d=min(d,e) if e>-1e-6 else d
            else: e=c[k]+1-b[k]; d=max(d,e) if e<1e-6 else d
        return d
    def coll(s,p,v):
        p=list(p); o=[0,0,0]
        for k in((1,0,2) if abs(v[0])>=abs(v[2]) else (1,2,0)): o[k]=s.slide(p,v[k],k); p[k]+=o[k]
        return o
    def tick(s):
        if s.blind: s.sprint=False
        v=s.v; wx,wz=s.wish; n=math.hypot(wx,wz); wx,wz=(wx/n,wz/n) if n else (0,0)
        if s.jump and s.gr: v[1]=.42; v[0]+=wx*.2*s.sprint; v[2]+=wz*.2*s.sprint
        f=.546 if s.gr else .91; a=(.13 if s.sprint else .1) if s.gr else (.026 if s.sprint else .02); v[0]+=wx*.98*a; v[2]+=wz*.98*a
        if getattr(s,'sneak',0): pass
        o=s.coll(s.pos,v); g1=v[1]<0 and o[1]!=v[1]; hx,hz=o[0]!=v[0],o[2]!=v[2]
        if (g1 or s.gr) and (hx or hz):
            up=s.coll(s.pos,[0,.6,0])[1]; q=[s.pos[0],s.pos[1]+up,s.pos[2]]; h=s.coll(q,[v[0],0,v[2]]); q=[q[0]+h[0],q[1],q[2]+h[2]]; dn=s.coll(q,[0,-up+min(o[1],0),0])[1]
            if h[0]**2+h[2]**2>o[0]**2+o[2]**2+1e-9: o=[h[0],up+dn,h[2]]; g1=True
        s.pos=[s.pos[k]+o[k] for k in range(3)]; s.gr=g1
        if hx: v[0]=0
        if hz: v[2]=0
        if g1 or o[1]!=v[1]: v[1]=0
        v[1]=(v[1]-.08)*.98; v[0]*=f; v[2]*=f
        s.tx(30,struct.pack('>3dB',*s.pos,int(s.gr)|2*(hx or hz))); s.tx(13)
    def close(s): s.alive=False; s.phys=False; s.sk.close()
IN='execute in bt_shrine:room '
class S2(Srv):
    def join(s,name,lag=0.):
        b=B2(s.port,name,lag); s.wait(lambda:b.state=='play' and b.pos,20) or print('접속 실패',b.state); return b
    def lvl(s,k,l):
        if s.st(k)!=l: s.ask(IN+f'run scoreboard players set {s.core(k)} bt_st {l}'); time.sleep(.4)
    def tags(s,n): return s.ask(IN+f'run tag {n} list')
    def go(s,b,k,x,z,y=0,sprint=False,jump=False): s.to(b,k,x,y,z); b.v=[0,0,0]; b.gr=True; b.sprint=sprint; b.jump=jump; b.wish=(0,0); b.solid=s.solidfn(k); b.phys=True
    def run(s,b,k,P,t=8,r=.25):
        for x,z in P:
            e=time.time()
            while time.time()-e<t:
                dx,dz=256+x-b.pos[0],k*256+z-b.pos[2]
                if math.hypot(dx,dz)<r: break
                b.wish=(dx,dz); time.sleep(.01)
            else: return False
        b.wish=(0,0); return True
