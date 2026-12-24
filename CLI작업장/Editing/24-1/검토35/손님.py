"""사당 3~20 검토용: 진짜 접속자 + 클라이언트 걸음 흉내(상대 순간이동, 지연 포함)"""
import sys,os,glob,re,time,subprocess,pathlib,struct,threading,socket,uuid,json,math,collections
H=pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode=True; D_=pathlib.Path('C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1'); WS=D_.parents[1]; sys.path.insert(0,str(D_)); TMP=H; REP=pathlib.Path(os.environ['TEMP'])/'rev18'
import 사당팩 as K, 사당퍼즐 as Q, numpy as np
_r=json.load(open(REP/'rep/out/reports/registries.json')); IT=_r['minecraft:entity_type']['entries']['minecraft:interaction']['protocol_id']
def vi(n):
    n&=0xffffffff; o=b''
    while 1:
        b=n&127; n>>=7
        if n: o+=bytes([b|128])
        else: return o+bytes([b])
def rv(b,p=0):
    r=s=0
    while 1:
        c=b[p]; p+=1; r|=(c&127)<<s; s+=7
        if not c&128: return r,p
S_=lambda t:vi(len(t.encode()))+t.encode()
class Bot:
    def __init__(s,port,name,lag=0.):
        s.name=name; s.ents={}; s.alive=True; s.state='login'; s.sk=socket.create_connection(('127.0.0.1',port)); s.lk=threading.RLock(); s.pos=None; s.v=[0,0,0]; s.wish=(0,0); s.sprint=False; s.jump=False; s.gr=False; s.lev=None; s.phys=False; s.solid=None; s.lag=lag; s.flags=collections.Counter(); s.bar=[]; s.oq=collections.deque(); s.trace=None; s.ycol=False
        s.tx(0,vi(776)+S_('127.0.0.1')+struct.pack('>H',port)+vi(2)); s.tx(0,S_(name)+uuid.uuid3(uuid.NAMESPACE_DNS,name).bytes)
        threading.Thread(target=s.run,daemon=True).start(); threading.Thread(target=s.phy,daemon=True).start(); threading.Thread(target=s.snd,daemon=True).start()
    def tx(s,i,b=b''):
        d=vi(i)+b; s.oq.append((time.time()+s.lag/2,vi(len(d))+d))
    def snd(s):
        while s.alive:
            while s.oq and s.oq[0][0]<=time.time():
                try: s.sk.sendall(s.oq.popleft()[1])
                except OSError: return
            time.sleep(.001)
    def rd(s,n):
        o=b''
        while len(o)<n:
            c=s.sk.recv(n-len(o))
            if not c: raise EOFError
            o+=c
        return o
    def run(s):
        q=collections.deque()
        def late():
            while s.alive:
                while q and q[0][0]<=time.time(): _,i,b=q.popleft(); s.on(i,b)
                time.sleep(.001)
        threading.Thread(target=late,daemon=True).start()
        try:
            while 1:
                l=sh=0
                while 1:
                    c=s.rd(1)[0]; l|=(c&127)<<sh; sh+=7
                    if not c&128: break
                b=s.rd(l); i,p=rv(b)
                if s.state!='play' or s.lag==0: s.on(i,b[p:])
                else: q.append((time.time()+s.lag/2,i,b[p:]))
        except Exception as e: s.alive=False; s.err=repr(e)
    def on(s,i,b):
        if s.state=='login':
            if i==2: s.tx(3); s.state='conf'; s.tx(0,S_('ko_kr')+b'\x08'+vi(0)+b'\x01\x7f'+vi(1)+b'\0\x01'+vi(0))
        elif s.state=='conf':
            if i==14: s.tx(7,vi(0))
            elif i==3: s.tx(3); s.state='play'
            elif i==4: s.tx(4,b)
            elif i==5: s.tx(5,b)
            elif i==19: s.tx(9)
        else:
            if i==44: s.tx(28,b)
            elif i==61: s.tx(45,b)
            elif i==72:
                t,p=rv(b); x=struct.unpack_from('>6d2fi',b,p); f=x[8]
                with s.lk:
                    s.flags[f]+=1; c=s.pos or [0,0,0]; s.pos=[x[k]+(c[k] if f>>k&1 else 0) for k in range(3)]; s.v=[x[3+k]+(s.v[k] if f>>(5+k)&1 else 0) for k in range(3)]
                    s.rot=[x[6+q]+(getattr(s,'rot',[0,0])[q] if f>>(3+q)&1 else 0) for q in(0,1)]; s.tx(0,vi(t)); s.tx(31,struct.pack('>3d2fB',*s.pos,*s.rot,0))
            elif i in(49,82): s.ents={}; s.lev=None; threading.Timer(.4,lambda:s.tx(44)).start()
            elif i==11: s.tx(11,struct.pack('>f',20.))
            elif i==1: e,p=rv(b); t,p=rv(b,p+16); s.ents[e]=(t,struct.unpack_from('>3d',b,p))
            elif i==132:
                e,p=rv(b); ef,p=rv(b,p); am,p=rv(b,p); s.lev=am if ef==LEV else s.lev
            elif i==78:
                e,p=rv(b); ef,p=rv(b,p); s.lev=None if ef==LEV else s.lev
            elif i==87: s.bar.append(b)
            elif i==101: pass
    def ids(s,x,y,z,r=.06): return [e for e,(t,p) in list(s.ents.items()) if t==IT and abs(p[0]-x)<r and abs(p[1]-y)<r and abs(p[2]-z)<r]
    def hit(s,e): s.tx(26,vi(e)+vi(0)+b'\0'+b'\0')
    def phy(s):
        t=time.time()
        while s.alive:
            t+=.05; time.sleep(max(0,t-time.time()))
            if s.state=='play' and s.pos and s.phys and s.solid:
                with s.lk: s.tick()
                if s.trace is not None: s.trace.append(tuple(s.pos))
    def boxes(s,p):
        for x in range(math.floor(p[0]-.3+1e-7),math.floor(p[0]+.3-1e-7)+1):
            for y in range(math.floor(p[1]+1e-7)-0,math.floor(p[1]+1.8-1e-7)+1):
                for z in range(math.floor(p[2]-.3+1e-7),math.floor(p[2]+.3-1e-7)+1):
                    if s.solid(x,y,z): return True
        return False
    def tick(s):
        v=s.v; wx,wz=s.wish; n=math.hypot(wx,wz); wx,wz=(wx/n*.98,wz/n*.98) if n else (0,0)
        if s.jump and s.gr: v[1]=.42; s.gr=False; v[0]+=wx/.98*.2*s.sprint; v[2]+=wz/.98*.2*s.sprint; f=.91; a=.026 if s.sprint else .02; f=.546; a=.13 if s.sprint else .1       # 뛰는 틱은 땅 마찰
        else: f,a=(.546,.13 if s.sprint else .1) if s.gr else (.91,.026 if s.sprint else .02)
        v[0]+=wx*a; v[2]+=wz*a; hc=False; g0=s.gr; s.gr=False
        for k in(1,0,2):
            d=v[k]; m=max(1,math.ceil(abs(d)/.02)); 
            for _ in range(m):
                q=list(s.pos); q[k]+=d/m
                if s.boxes(q):
                    if k==1:
                        s.gr=d<0
                        if d<0: s.pos[1]=math.floor(s.pos[1]+.001) if s.pos[1]-math.floor(s.pos[1]+.001)<.021 else s.pos[1]
                    else: hc=True
                    v[k]=0; break
                s.pos=q
        v[1]=(v[1]+(.05*(s.lev+1)-v[1])*.2 if s.lev is not None else v[1]-.08)*.98; v[0]*=f; v[2]*=f
        s.tx(30,struct.pack('>3dB',*s.pos,int(s.gr)|2*hc)); s.tx(13)
LEV=_r['minecraft:mob_effect']['entries']['minecraft:levitation']['protocol_id']
class Srv:
    def __init__(s,name,port,ss,slots=3,grace=1200,lag=0,prep=None):
        R=s.R=TMP/name; import shutil; shutil.rmtree(R,ignore_errors=True); (R/'w/datapacks').mkdir(parents=True); s.port=port; s.DO={k:(k*100+.5,-60,.5,k*100+.5,-60,9.5,0) for k in ss}; s.rooms=K.만들기(R/'w/datapacks/bt_shrine',s.DO,slots,'@a',grace)
        prep and prep(R/f'w/datapacks/bt_shrine/data/bt_shrine/function')
        J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
        (R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text(f'level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={port}\ngamemode=survival\nspawn-monsters=false\npause-when-empty-seconds=-1\nview-distance=6\nmax-tick-time=-1\nallow-flight=true\nnetwork-compression-threshold=-1\nspawn-protection=0\nenforce-secure-profile=false\n')
        s.L=R/'out.log'; s.p=subprocess.Popen([J,'-Xmx1500M','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(WS/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(s.L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8'); s.n=0; s.o=0; s.t0=time.time()
        while 'Done (' not in s.rd() and s.p.poll() is None and time.time()-s.t0<150: time.sleep(.3)
        for k in ss: s.ask(f'execute positioned {k*100} 0 0 run forceload add ~-20 ~-20 ~20 ~20')
        s.ask('gamerule minecraft:max_entity_cramming 0')
    def rd(s): return s.L.read_text(encoding='utf8',errors='replace')
    def ask(s,*c):
        s.n+=1; b=f'끝{s.n}끝'; s.p.stdin.write(''.join(x+'\n' for x in c)+'say '+b+'\n'); s.p.stdin.flush(); e=time.time()
        while time.time()-e<15:
            with open(s.L,'rb') as f: f.seek(s.o); t=f.read().decode('utf8','replace')
            if b in t: s.o+=len(t[:t.index(b)+len(b)].encode()); return t.split(b)[0]
            time.sleep(.005)
        return '응답 없음'
    def score(s,n,o): m=re.search(r'has (-?\d+) \[',s.ask(f'execute in bt_shrine:room run scoreboard players get {n} {o}')); return int(m[1]) if m else None
    def core(s,k,n=1): return f'@e[type=marker,tag=bt_core,x={n*256},y=64,z={k*256},distance=..3,limit=1]'
    def st(s,k,n=1): return s.score(s.core(k,n),'bt_st')
    def dim(s,n): return 'bt_shrine:room' in s.ask(f'data get entity {n} Dimension')
    def pos(s,n): m=re.search(r'\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d\]',s.ask(f'data get entity {n} Pos')); return tuple(float(v) for v in m.groups()) if m else None
    def wait(s,f,t=10):
        e=time.time()
        while time.time()-e<t:
            if f(): return True
            time.sleep(.05)
        return False
    def join(s,name,lag=0.): b=Bot(s.port,name,lag); s.wait(lambda:b.state=='play' and b.pos,20) or print('접속 실패',b.state); return b
    def enter(s,k,*bs):
        for b in bs: b.phys=False
        s.ask(*[f'tp {b.name} {s.DO[k][0]} -60 {s.DO[k][2]}' for b in bs]); return s.wait(lambda:all(s.dim(b.name) for b in bs),20)
    def to(s,b,k,x,y,z,n=1): s.ask(f'execute in bt_shrine:room run tp {b.name} {n*256+x} {64+y} {k*256+z}'); time.sleep(.12+b.lag)
    def rel(s,b,k,n=1): p=s.pos(b.name); return (round(p[0]-n*256,2),round(p[1]-64,2),round(p[2]-k*256,2)) if p else None
    def blk(s,k,x,y,z,b,n=1): return 'passed' in s.ask(f'execute in bt_shrine:room run execute if block {n*256+math.floor(x)} {64+math.floor(y)} {k*256+math.floor(z)} minecraft:{b}').lower()
    def solidfn(s,k,n=1):
        m=s.rooms[k]; nm=np.array([q.split('[')[0].split(':')[-1] for q in K.B.io.REG.keys]); fr=np.isin(nm,('air','light','lava','water','end_rod')); A=~fr[m.V]; O={}
        def f(x,y,z):
            x-=n*256; y-=64; z-=k*256
            if (x,y,z) in O: return O[x,y,z]
            a,b,c=y+m.Y0,z+12,x+15
            return bool(A[a,b,c]) if 0<=a<A.shape[0] and 0<=b<A.shape[1] and 0<=c<30 else True
        f.O=O; f.A=A; return f
    def stop(s):
        try: s.p.stdin.write('stop\n'); s.p.stdin.flush(); s.p.wait(40)
        except Exception: s.p.kill()
        e=[l[-240:] for l in s.rd().splitlines() if re.search('ERROR|Exception',l) and not re.search('Perflib|key layers|jna',l)]; print('오류 줄',len(e),*e[:5],sep='\n')
pr=lambda *a:print(*a,flush=True)
