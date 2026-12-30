"""정본 사본을 26.2 전용 서버로 열고, 새 입구 아홉 곳 청크를 모두 띄운 채 무작위 변화(잎 시듦·불 번짐·버섯·눈)를 빠르게 돌린 뒤 저장본을 정본과 대조. python 서버시험.py <새 폴더>"""
import glob,os,pathlib,re,shutil,subprocess,sys,time; _고른=sys.argv[2:]; sys.argv,BASE=[sys.argv[0]],pathlib.Path(sys.argv[1]); from 공용 import *
NN=_고른 or ['던1','던2','던3','던5','던6','던7','던8','던9']; SRC=pathlib.Path('../09-4b/srv').resolve(); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
BASE.mkdir(parents=True); shutil.copytree(W,BASE/'w',ignore=shutil.ignore_patterns('session.lock')); (BASE/'eula.txt').write_text('eula=true\n'); (BASE/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25597\ngamemode=creative\nmax-tick-time=-1\npause-when-empty-seconds=-1\n',encoding='utf8')
CH={n:sorted({(a>>4,b>>4) for a,b in np.load(f'합_{n}.npz')['c'][:,[0,2]].tolist()}) for n in NN}
Lg=BASE/'out.log'; read=lambda:Lg.read_text(encoding='utf8',errors='replace'); p=subprocess.Popen([J,'-Xmx6G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=BASE,stdin=subprocess.PIPE,stdout=open(Lg,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8'); say=lambda c:(p.stdin.write(c+'\n'),p.stdin.flush()); t=time.time(); ok=False
while time.time()-t<240 and p.poll() is None and not ok: time.sleep(1); ok='Done (' in read()
print('열림' if ok else '안 열림',round(time.time()-t),'초',flush=True)
if ok:
    for n,c in CH.items(): [say(f'forceload add {(x+i)*16} {(z+j)*16}') for x,z in c for i in(-1,0,1) for j in(-1,0,1)]
    time.sleep(8)
    for i,(n,c) in enumerate(CH.items()):
        for a,b in c: say(f'execute if loaded {a*16} 0 {b*16} run say 열_{i}_{a}_{b}')
    say('gamerule random_tick_speed 600'); say('gamerule randomTickSpeed 600'); time.sleep(30); say('gamerule random_tick_speed 3'); say('gamerule randomTickSpeed 3'); say('time query gametime'); say('save-all flush'); time.sleep(6); say('stop')
try: p.wait(120)
except subprocess.TimeoutExpired: p.kill()
s=read(); print('띄운 청크',len(set(re.findall(r'열_\d_\d+_\d+',s))),'/',sum(map(len,CH.values())),'종료',p.returncode); bad=[l for l in s.splitlines() if re.search(r'ERROR|WARN|Exception|Failed|corrupt|Unknown|Incorrect',l) and not l.startswith('WARNING')]; print('오류·경고 줄',len(bad)); print('\n'.join(l[:200] for l in bad[:14]))
T_=BASE/'w/dimensions/minecraft/overworld/region'
for n in NN:
    c=np.load(f'합_{n}.npz')['c']; lo,hi=c.min(0)-3,c.max(0)+4; b=(lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]); a=rdw(*map(int,b)); v=CC.C.load_box(T_,*map(int,b))[:a.shape[0],:a.shape[1],:a.shape[2]]; m=np.zeros(a.shape,bool); m[c[:,1]-lo[1],c[:,2]-lo[2],c[:,0]-lo[0]]=True; d=a!=v
    k=lambda m_:collections.Counter(f'{q}→{w}' for q,w in zip(names(a[d&m_]).tolist(),names(v[d&m_]).tolist())).most_common(9); print(n,'새 칸 가운데 달라짐',int((d&m).sum()),k(m),'| 둘레',int((d&~m).sum()),k(~m))
