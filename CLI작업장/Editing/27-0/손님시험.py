"""정본 사본(필요한 리전만)+새 데이터팩에서 접속자로 증표·낙하·다리를 시험. 정본은 읽기만."""
import sys,os,re,time,glob,subprocess,shutil,pathlib,math; H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H),str(H.parents[0]/'24-1/보정시험'),str(H.parents[0]/'26-0')]
import 손님 as G, 팩; import numpy as np
W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); R=pathlib.Path(sys.argv[1]); port=25611; shutil.rmtree(R,ignore_errors=True)
keep={'r.9.5.mca','r.9.6.mca','r.9.7.mca','r.8.6.mca','r.10.6.mca','r.5.5.mca','r.5.6.mca'}
def ig(d,n): return [a for a in n if a=='session.lock' or (a.endswith('.mca') and (a not in keep or 'overworld' not in d)) or a=='playerdata']
R.mkdir(parents=True); shutil.copytree(W,R/'w',ignore=ig); 팩.만들기(R/'w/datapacks/bt_pyramid')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text(f'level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={port}\ngamemode=survival\nforce-gamemode=true\nspawn-monsters=false\npause-when-empty-seconds=-1\nview-distance=2\nsimulation-distance=3\nmax-tick-time=-1\nallow-flight=true\nnetwork-compression-threshold=-1\nspawn-protection=0\nenforce-secure-profile=false\ndifficulty=normal\n',encoding='utf8')
def _rd(q,n):
    b=getattr(q,'_b',b'')
    while len(b)<n:
        c=q.sk.recv(1<<18)
        if not c: raise EOFError
        b+=c
    q._b=b[n:]; return b[:n]
G.Bot.rd=_rd
s=G.Srv.__new__(G.Srv); s.R=R; s.port=port; s.n=0; s.o=0; s.t0=time.time(); s.L=R/'out.log'
s.p=subprocess.Popen([J,'-Xmx3G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(G.WS/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(s.L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
while 'Done (' not in s.rd() and s.p.poll() is None and time.time()-s.t0<150: time.sleep(.3)
print('서버',round(time.time()-s.t0),'초',flush=True)
from 공통 import ids,io,C
d=np.load(H/'새_피라미드안.npz'); V=ids(d['keys'])[d['v']]; T=C.tables(); nm=np.array(io.REG.names+['?']); SO=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|np.isin(nm[V],['ladder','candle','iron_chain','lantern','soul_lantern','amethyst_cluster','cobweb']))
CX,CZ=4968,3493; sol=lambda x,y,z:bool(SO[y+64,z-CZ+170,x-CX+170]) if abs(x-CX)<170 and abs(z-CZ)<170 else False
def T_(t,c,x=''): print('통과' if c else '실패',t,x,flush=True)
hp=lambda n:float(re.search(r'data: ([\d.]+)f',s.ask(f'data get entity {n} Health'))[1])
cnt=lambda n:int((re.search(r'Found (\d+)',s.ask(f'clear {n} minecraft:echo_shard[minecraft:custom_data={{bt_seal:"pyramid"}}] 0')) or [0,0])[1])
try:
    s.ask('forceload add 4936 3461 5000 3525','gamerule minecraft:max_entity_cramming 0','time set noon'); print(s.ask('datapack list enabled')[-400:]); a,b=s.join('guesta'),s.join('guestb'); print('접속',a.pos,a.alive,getattr(a,'err',''),flush=True)
    for q in(a,b): q.phys=False; q.solid=sol
    def at(q,x,y,z): s.ask(f'execute in minecraft:overworld run tp {q.name} {CX+x+.5} {y} {CZ+z+.5}'); time.sleep(.6)
    at(a,0,4,60); time.sleep(1); T_('왕의 방 밖에서는 증표 없음',cnt('guesta')==0)
    at(a,0,64,22); time.sleep(1); T_('왕의 방 앞 복도에서는 증표 없음',cnt('guesta')==0)
    at(a,0,64,10); time.sleep(1); T_('왕의 방에서 증표 1개',cnt('guesta')==1,cnt('guesta'))
    at(a,0,4,60); at(a,0,64,10); time.sleep(1); T_('다시 와도 그대로 1개',cnt('guesta')==1)
    at(b,2,64,12); time.sleep(1); T_('다른 사람도 1개',cnt('guestb')==1)
    for nme,wish,sp in(('곧게',(0,0),False),('앞으로 달리며',(1,0),True),('대각선으로 달리며',(1,1),True)):
        at(a,0,62,0); s.ask('effect give guesta minecraft:instant_health 1 5'); time.sleep(.3); a.v=[0,0,0]; a.gr=False; a.wish=wish; a.sprint=sp; a.phys=True; e=time.time()
        while time.time()-e<9 and not(a.gr): time.sleep(.05)
        time.sleep(.6); a.phys=False; a.wish=(0,0); p=s.pos('guesta'); T_('구멍으로 뛰어내림 · '+nme+'(천천히 내려오기를 손님이 따르지 않는 나쁜 경우)',hp('guesta')>=20 and p[1]<8,(hp('guesta'),[round(p[0]-CX,1),round(p[1],1),round(p[2]-CZ,1)]))
    at(a,24,24,0); a.v=[0,0,0]; a.phys=False; at(a,18,26,0); a.phys=True; time.sleep(3); a.phys=False; T_('발코니에서 떨어짐',hp('guesta')>=20,hp('guesta'))
    ph=s.ask(*[f'execute in minecraft:overworld run execute if block {CX+x} {y} {CZ+z} {q}' for x,y,z,q in((0,4,0,'water'),(0,65,-6,'amethyst_cluster'),(-37,24,35,'decorated_pot'),(24,25,24,'air'))]); T_('블록 확인',ph.count('passed')>=4 or ph.count('Test passed')>=4,ph.count('assed'))
    for q in(a,b): q.sk.close()
finally: print('\n'.join(l[:300] for l in s.rd().splitlines() if re.search('guest|onnect|User|Exception',l))[:3000]); s.stop(); shutil.rmtree(R,ignore_errors=True)
