"""실내를 시험 세계에 써서 서버로 45초 돌리고, 저장된 세계를 다시 읽어 8,500칸 전수 대조. python 실내시험.py <새 폴더>"""
import glob,os,pathlib,re,shutil,subprocess,sys,time,json,collections
H=pathlib.Path(__file__).resolve().parent; B=pathlib.Path(sys.argv[1]).resolve(); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRC=(H/'../09-4b/srv').resolve(); D='dimensions/minecraft/overworld'; os.chdir(H)
F=json.load(open('실내목록.json',encoding='utf8')); RG={(q['x']>>9,q['z']>>9) for q in F}
(B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place'))
for s in('region','entities','poi'): (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(W/D/s/f'r.{a}.{b}.mca',B/'w'/D/s) for a,b in RG if (W/D/s/f'r.{a}.{b}.mca').exists()]
for s in os.listdir(W/D):
    if (W/D/s).is_dir() and s not in('region','entities','poi'): shutil.copytree(W/D/s,B/'w'/D/s)
shutil.copytree(B.parent/'시험팩',B/'w/datapacks',ignore=shutil.ignore_patterns('bt_npc*')); shutil.copytree('../37-1/팩/bt_npc',B/'w/datapacks/bt_npc')
print(subprocess.run([sys.executable,'-X','utf8','실내넣기.py',str(B/'w'),'write'],capture_output=True,text=True,encoding='utf8').stdout[-700:])
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25590\npause-when-empty-seconds=-1\nview-distance=4\n')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
L=B/'out.log'; R=lambda:L.read_text(encoding='utf8',errors='replace'); p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
say=lambda c,t=.03:(p.stdin.write(c+'\n'),p.stdin.flush(),time.sleep(t)); t0=time.time()
while time.time()-t0<60 and p.poll() is None and 'Done (' not in R(): time.sleep(.5)
C={(q['x']>>4,q['z']>>4) for q in F}; [say(f'forceload add {a*16} {b*16}') for a,b in C]; say('gamerule random_tick_speed 60'); time.sleep(22)
S=json.load(open('실내물건.json',encoding='utf8')); [say(f'data get block {q[0]} {q[1]} {q[2]} Items') for q in S[::57]]; bn=[q for q in F if '_banner' in q['후']][:3]; [say(f"data get block {q['x']} {q['y']} {q['z']}") for q in bn]; say('execute if entity @e[type=item]'); say('save-all flush',4); say('stop')
try: p.wait(60)
except subprocess.TimeoutExpired: p.kill()
T=R().splitlines(); print(len([l for l in T if 'has the following block data' in l]),[l[33:190] for l in T if 'has the following block data' in l][:4],[l[33:190] for l in T if 'has the following block data' in l][-2:]); print([l[:220] for l in T if re.search('ERROR|Exception|Test (passed|failed)',l)][:8])
sys.argv=['x']; sys.path.insert(0,str(H.parents[1]/'Source')); import b31_io as io, numpy as np
bad=collections.Counter(); ex=[]; by=collections.defaultdict(list); [by[(q['x']>>4,q['z']>>4)].append(q) for q in F]; raw={r:(B/'w'/D/f'region/r.{r[0]}.{r[1]}.mca').read_bytes() for r in RG}; n=0
for (a,b),Q in by.items():
    v=io.chunk_volume(io.parse(io.payload(raw[a>>5,b>>5],(b&31)*32+(a&31)))[1])
    for q in Q:
        k=io.REG.keys[v[q['y']+64,q['z']&15,q['x']&15]]; n+=1
        if k!=q['후'] and k.split('[')[0]!=q['후'].split('[')[0]: bad[q['후'].split('[')[0],k.split('[')[0]]+=1; ex.append((q['x'],q['y'],q['z']))
        elif k!=q['후']: bad['상태만',q['후'].split('[')[0]]+=1; len(ex)<9 and ex.append((q['후'],k))
print('대조',n,'달라짐',dict(bad),ex[:6],'초',round(time.time()-t0))
