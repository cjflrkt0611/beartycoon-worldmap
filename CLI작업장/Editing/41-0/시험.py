"""합_물길동굴을 세계 복사본(리전 하나)에 써서 서버로 돌리고 다시 읽어 대조. python 시험.py <새 폴더>"""
import glob,os,pathlib,re,shutil,subprocess,sys,time,json,collections,importlib.util
H=pathlib.Path(__file__).resolve().parent; B=pathlib.Path(sys.argv[1]).resolve(); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); D='dimensions/minecraft/overworld'; os.chdir(H)
sys.argv=['x']; SRCP=H.parents[1]/'Source'; sys.path.insert(0,str(SRCP)); import numpy as np
sp=importlib.util.spec_from_file_location('bw',SRCP/'22-7_배열쓰기.py'); M=importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
(B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place'))
for s in('region','entities','poi'):
    (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(f,B/'w'/D/s) for f in [W/D/s/'r.6.6.mca'] if f.exists()]
for s in os.listdir(W/D):
    if (W/D/s).is_dir() and s not in('region','entities','poi'): shutil.copytree(W/D/s,B/'w'/D/s)
M.L.AR=B/'w'/D/'region'; assert str(W) not in str(M.L.AR); print('복사본에 씀',M.work(('write','시험',['합_물길동굴.npz'],6,6)),flush=True)
SRC=(H/'../09-4b/srv').resolve(); (B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25591\npause-when-empty-seconds=-1\nview-distance=4\n')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
L=B/'out.log'; R=lambda:L.read_text(encoding='utf8',errors='replace'); p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
say=lambda c,t=.03:(p.stdin.write(c+'\n'),p.stdin.flush(),time.sleep(t)); t0=time.time()
while time.time()-t0<50 and p.poll() is None and 'Done (' not in R(): time.sleep(.5)
say('forceload add 3104 3152 3343 3247'); time.sleep(4)
# 물 가장자리를 건드려 정말로 안 흐르는지: 수면 위 빈칸에 돌을 놓았다 지움
d=np.load('합_물길동굴.npz',allow_pickle=True); k=[str(q) for q in d['keys']]; c=d['c']; wa=c[(np.array([q.startswith('minecraft:water') for q in k])[d['a']])&(c[:,1]==89)]
for x,y,z in wa[::6]: say(f'setblock {x} 90 {z} stone keep',.002)
time.sleep(1); [say(f'fill {x} 90 {z} {x} 90 {z} air replace stone',.002) for x,y,z in wa[::6]]
say('gamerule random_tick_speed 40'); time.sleep(14)
for q in('falling_block','item'): say(f'execute if entity @e[type={q}]')
say('save-all flush',4); say('stop')
try: p.wait(40)
except subprocess.TimeoutExpired: p.kill()
T=R().splitlines(); print([l[33:150] for l in T if 'Test ' in l or 'Marked' in l]); print('오류',[l[:200] for l in T if re.search('ERROR|Exception',l)][:8])
io=M.io; raw=(M.L.AR/'r.6.6.mca').read_bytes(); bad=collections.Counter(); ex={}; A=M.ids(d['keys'])[d['a']]; ci=((c[:,2]&511)>>4)*32+((c[:,0]&511)>>4)
for i in np.unique(ci):
    v=io.chunk_volume(io.parse(io.payload(raw,int(i)))[1]); m=ci==i; q=c[m]; now=v[q[:,1]+64,q[:,2]&15,q[:,0]&15]; 
    for a,b,e in zip(A[m],now,q):
        if a!=b: t=(io.REG.keys[a][10:],io.REG.keys[b][10:]); bad[t]+=1; ex.setdefault(t,e.tolist())
print('대조',len(c),'달라짐',sum(bad.values()),[(k_,n,ex[k_]) for k_,n in bad.most_common(14)],'초',round(time.time()-t0))
