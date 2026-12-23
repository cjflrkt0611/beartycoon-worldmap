"""시험 서버에 진짜 접속자(@a)로 들어가는 작은 접속기 + 서버 띄우기. 서버는 127.0.0.1 전용"""
import socket,struct,threading,uuid,time,json,os,glob,re,subprocess,pathlib,sys
H=pathlib.Path(__file__).resolve().parent; WS=H.parents[2]; sys.path.insert(0,str(H.parent))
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
    def __init__(s,port,name):
        s.name=name; s.ents={}; s.bar=[]; s.alive=True; s.state='login'; s.sk=socket.create_connection(('127.0.0.1',port)); s.lk=threading.Lock(); s.tp=0; s.pos=None
        s.tx(0,vi(776)+S_('127.0.0.1')+struct.pack('>H',port)+vi(2)); s.tx(0,S_(name)+uuid.uuid3(uuid.NAMESPACE_DNS,name).bytes); threading.Thread(target=s.run,daemon=True).start()
    def tx(s,i,b=b''):
        d=vi(i)+b
        with s.lk: s.sk.sendall(vi(len(d))+d)
    def rd(s,n):
        o=b''
        while len(o)<n:
            c=s.sk.recv(n-len(o))
            if not c: raise EOFError
            o+=c
        return o
    def run(s):
        try:
            while 1:
                l=sh=0
                while 1:
                    c=s.rd(1)[0]; l|=(c&127)<<sh; sh+=7
                    if not c&128: break
                b=s.rd(l); i,p=rv(b); s.on(i,b[p:])
        except Exception as e: s.alive=False; s.err=repr(e)
    def on(s,i,b):
        if s.state=='login':
            if i==2: s.tx(3); s.state='conf'; s.tx(0,S_('ko_kr')+b'\x08'+vi(0)+b'\x01\x7f'+vi(1)+b'\0\x01'+vi(0))
            elif i==0: s.bar.append(('끊김',b[:300]))
        elif s.state=='conf':
            if i==14: s.tx(7,vi(0))
            elif i==3: s.tx(3); s.state='play'
            elif i==4: s.tx(4,b)
            elif i==5: s.tx(5,b)
            elif i==19: s.tx(9)
            elif i==2: s.bar.append(('끊김',b[:300]))
        else:
            if i==44: s.tx(28,b)
            elif i==61: s.tx(45,b)
            elif i==72: t,p=rv(b); s.pos=struct.unpack_from('>3d',b,p); s.tx(0,vi(t)); s.tp+=1
            elif i in(49,82): s.ents={}; threading.Timer(.4,lambda:s.tx(44)).start()
            elif i==11: s.tx(11,struct.pack('>f',20.))
            elif i==1: e,p=rv(b); t,p=rv(b,p+16); s.ents[e]=(t,struct.unpack_from('>3d',b,p))
            elif i==87: s.bar.append((time.time(),b))
            elif i==32: s.bar.append(('끊김',b[:300]))
    def click(s,x,z,y=64):          # 그 칸의 interaction 을 오른손으로 누름(실제 손님과 같은 묶음)
        q=[e for e,(t,p) in s.ents.items() if t==ITYPE and abs(p[0]-x)<.05 and abs(p[2]-z)<.05]
        if not q: return False
        s.tx(26,vi(q[-1])+vi(0)+b'\0'+b'\0'); return True
    def use(s,q=[0]): q[0]+=1; s.tx(PK['use_item'],vi(0)+vi(q[0])+struct.pack('>ff',0,0))
    def close(s): s.sk.close()
class Srv:
    def __init__(s,R,port,prep=None,extra=''):
        import 사당팩 as K; s.K=K; s.port=port; R=s.R=pathlib.Path(R); (R/'w/datapacks').mkdir(parents=True); s.DO={1:(.5,-60,.5,.5,-60,9.5,0),2:(100.5,-60,.5,100.5,-60,9.5,0)}; s.rooms=K.만들기(R/'w/datapacks/bt_shrine',s.DO,3,'@a',1200)
        J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
        (R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text(f'level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={port}\ngamemode=survival\nspawn-monsters=false\npause-when-empty-seconds=-1\nview-distance=8\nmax-tick-time=-1\nallow-flight=true\nnetwork-compression-threshold=-1\nspawn-protection=0\nenforce-secure-profile=false\n'+extra)
        s.L=R/'out.log'; s.p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(WS/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(s.L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8'); s.n=0; s.o=0; s.t0=time.time()
        while 'Done (' not in s.rd() and s.p.poll() is None and time.time()-s.t0<150: time.sleep(.3)
        s.ask('forceload add -32 -32 130 32','gamerule minecraft:max_entity_cramming 0')
    def rd(s): return s.L.read_text(encoding='utf8',errors='replace')
    def ask(s,*c):
        s.n+=1; b=f'끝{s.n}끝'; s.p.stdin.write(''.join(x+'\n' for x in c)+'say '+b+'\n'); s.p.stdin.flush(); e=time.time()
        while time.time()-e<15:
            with open(s.L,'rb') as f: f.seek(s.o); t=f.read().decode('utf8','replace')
            if b in t: s.o+=len(t[:t.index(b)+len(b)].encode()); return t.split(b)[0]
            time.sleep(.01)
        return '응답 없음'
    def score(s,n,o): m=re.search(r'has (-?\d+) \[',s.ask(f'execute in bt_shrine:room run scoreboard players get {n} {o}')); return int(m[1]) if m else None
    def core(s,k,n=1): return f'@e[type=marker,tag=bt_core,x={n*256},y=64,z={k*256},distance=..3,limit=1]'
    def dim(s,n): return 'bt_shrine:room' in s.ask(f'data get entity {n} Dimension')
    def pos(s,n): m=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',s.ask(f'data get entity {n} Pos')); return tuple(float(v) for v in m.groups()) if m else None
    def gm(s,n): m=re.search(r'data: (\d)',s.ask(f'data get entity {n} playerGameType')); return m and int(m[1])
    def wait(s,f,t=10):
        e=time.time()
        while time.time()-e<t:
            if f(): return True
            time.sleep(.1)
        return False
    def join(s,name): b=Bot(s.port,name); s.wait(lambda:b.state=='play' and b.pos,20) or print('접속 실패',b.state,b.bar[-2:],getattr(b,'err','')); return b
    def enter(s,b,k): s.ask(f'tp {b.name} {s.DO[k][0]} -60 {s.DO[k][2]}'); return s.wait(lambda:s.dim(b.name),15)
    def stop(s):
        try: s.p.stdin.write('stop\n'); s.p.stdin.flush(); s.p.wait(40)
        except Exception: s.p.kill()
        e=[l[-240:] for l in s.rd().splitlines() if re.search('ERROR|Exception',l) and not re.search('Perflib|key layers|jna',l)]; print('오류 줄',len(e),*e[:5],sep='\n')
SP=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None; _r=json.load(open(SP/'rep/out/reports/registries.json')); ITYPE=_r['minecraft:entity_type']['entries']['minecraft:interaction']['protocol_id']; PK={k.split(':')[1]:v['protocol_id'] for k,v in json.load(open(SP/'rep/out/reports/packets.json'))['play']['serverbound'].items()}
