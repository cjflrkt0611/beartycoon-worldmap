"""37-9 빈 서버 시험: 필요한 리전만 복사, 플레이어 대신 tag=P 표식. 수·자리·움직임·돌아봄·대화·걷기를 잼. python 서버39.py <새 폴더> <묶음> <모두> [번호…]"""
import glob,os,pathlib,re,shutil,subprocess,sys,time,json,math; from 카드 import G,M
N=json.load(open('팩/셈.json',encoding='utf8')); ST,CNT,WAY=N['사람'],N['수'],N['길']; PART,OF=int(sys.argv[2]),int(sys.argv[3]); only=set(map(int,sys.argv[4:])); GA=[g for g in G if not only or g['번호'] in only]
G=sorted(GA,key=lambda g:(list(g['사람'].values())[0][0]//512,list(g['사람'].values())[0][2]//512))[PART*len(GA)//OF:(PART+1)*len(GA)//OF]
B=pathlib.Path(sys.argv[1]); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRC=pathlib.Path('../09-4b/srv').resolve(); D='dimensions/minecraft/overworld'
RG={((int(v[0])+a)>>9,(int(v[2])+b)>>9) for g in G for v in [*g['사람'].values(),g['보기']] for a in(-24,24) for b in(-24,24)}
(B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place')); shutil.copytree(B.parent/'시험팩',B/'w/datapacks')
for s in os.listdir(W/D):
    p=W/D/s
    if s in('region','entities','poi'): (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(p/f'r.{a}.{b}.mca',B/'w'/D/s) for a,b in RG if (p/f'r.{a}.{b}.mca').exists()]
    elif p.is_dir(): shutil.copytree(p,B/'w'/D/s)
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text(f'level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={25596+PART}\npause-when-empty-seconds=-1\nview-distance=4\nsimulation-distance=4\n')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
L=B/'out.log'; R=lambda:L.read_text(encoding='utf8',errors='replace'); p=subprocess.Popen([J,'-Xmx3G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
say=lambda c,t=.012:(p.stdin.write(c+'\n'),p.stdin.flush(),time.sleep(t)); t0=time.time()
while time.time()-t0<70 and p.poll() is None and 'Done (' not in R(): time.sleep(.5)
say('gamerule minecraft:send_command_feedback true')
pos=lambda k,w='b':say(f'data get entity @e[tag=bt_npc_{w}_{k},limit=1] Pos'); rot=lambda k,w='b':say(f'data get entity @e[tag=bt_npc_{w}_{k},limit=1] Rotation'); tra=lambda k:[say(f'data get entity @e[tag=bt_npc_p_{k}_{q},limit=1] transformation.left_rotation') for q in('body','ar','al','head')]
_n=[0]
def sync():   # 서버가 밀린 일을 다 할 때까지
    for _ in range(3):
        _n[0]+=1; k=f'동기{_n[0]}끝'; t=time.time(); say('say '+k)
        while k not in R() and time.time()-t<30: time.sleep(.05)
        if time.time()-t<.25: return
        time.sleep(.3)
P1={}   # 자리마다 표식 하나씩, 모두 한꺼번에
for g in G:
    n=g['번호']; v=list(g['사람'].values())[0]; x,z=int(v[0]),int(v[2]); say(f'forceload add {x-22} {z-22} {x+22} {z+22}'); d=(9,6) if any(k in WAY for k in g['사람']) else (6.4,5); P1[n]=(v[0]+d[0],v[1]+d[1],v[2]+d[0])
time.sleep(1); sync(); time.sleep(1); sync()
for g in G: n=g['번호']; a=P1[n]; say(f'summon marker {a[0]} {a[1]} {a[2]} {{Tags:["P","P{n}"]}}')
sync(); time.sleep(2.6); sync(); time.sleep(.6)
def cnt(w):
    for g in G: say(f'say @{w} {g["번호"]}'); say(f'execute if entity @e[tag=bt_npc_g{g["번호"]}]')
KS=[(g,k) for g in G for k in g['사람']]
cnt(1)
for g,k in KS: say(f'say @자리 {k}'); pos(k); say(f'say @일a {k}'); tra(k)
for i in range(3):
    time.sleep(.8)
    for g,k in KS: say(f'say @일{i} {k}',.004); tra(k)
WK=[k for g,k in KS if k in WAY]; t1=time.time()
while WK and time.time()-t1<30:
    t2=time.time()
    for k in WK: say(f'say @걷기 {k}',.002); pos(k)
    time.sleep(max(0,.3-(time.time()-t2)))
for g in G: k=list(g['사람'])[0]; v=g['사람'][k]; say(f'execute at @e[tag=bt_npc_b_{k},limit=1] positioned ~ {v[1]} ~ run tp @e[tag=P{g["번호"]}] ^1.2 ^ ^2.6')
sync(); time.sleep(.8)
for g,k in KS: say(f'say @가까이 {k}'); pos(k); rot(k); ST[k]['고개'] and rot(k,'h'); say(f'data get entity @e[tag=P{g["번호"]},limit=1] Pos')
for i in range(3):
    for g in G: n=g['번호']; say(f'tag @e[tag=P{n}] add bt_npc_now',.004); say(f'execute as @e[tag=P{n}] at @s run function bt_npc:g{n}/click',.004); say(f'tag @e[tag=P{n}] remove bt_npc_now',.004)
    for g,k in KS: say(f'say @말{i} {k}',.004); say(f'data get entity @e[tag=bt_npc_t_{k},limit=1] text',.004); say(f'scoreboard players get #f_{k} bt_npc',.004)
    time.sleep(.5)
cnt(2); say('tp @e[tag=P] 0 0 0')
time.sleep(2); say('say @치움'); say('execute if entity @e[tag=bt_npc]',.5); say('stop',0)
try: p.wait(60)
except subprocess.TimeoutExpired: p.kill()
s=[re.sub(r'^\[[\d:]+\] \[[^\]]*/(\w+)\]: ',r'\1 ',l) for l in R().splitlines()]; json.dump(s,open(B/'s.json','w',encoding='utf8'),ensure_ascii=False); sec={}; cur=None
for l in s:
    m=re.search(r'\[Server\] @(\S+)(?: (\S+))?',l)
    if m: cur=(m[1],m[2]); 
    elif cur: sec.setdefault(cur,[]).append(l)
num=lambda l:[float(v) for v in re.findall(r'(-?[\d.]+(?:E-?\d+)?)[df]',l.split('data:')[-1])]; bad=[]; U=.9375/16
get=lambda a,k:[num(l) for l in sec.get((a,k),[]) if 'data:' in l]
for g in G:
    n=str(g['번호'])
    for w in '12':
        q=[re.search(r'ount: (\d+)',l) for l in sec.get((w,n),[])]; c=next((int(m[1]) for m in q if m),0)
        if c!=CNT[n]: bad.append(f'{n} 수{w} {c}/{CNT[n]}')
    for k,v in g['사람'].items():
        a=get('자리',k)
        if not a or (k not in WAY and max(abs(a[0][0]-v[0]),abs(a[0][2]-v[2]))>.02): bad.append(f'{n} {k} 자리 {a}')
        T=[get(f'일{i}',k) for i in('a',0,1,2)]
        if not any(T[0]!=t for t in T[1:]): bad.append(f'{n} {k} 안 움직임 ({ST[k]["무엇"]})')
        if k in WAY and k==[q for q in g['사람'] if q in WAY][0]:
            x0,z0,x1,z1,_=WAY[k]; P=get('걷기',k); L_=math.hypot(x1-x0,z1-z0); t=[((q[0]-x0)*(x1-x0)+(q[2]-z0)*(z1-z0))/L_**2 for q in P]; off=max(abs((q[0]-x0)*(z1-z0)-(q[2]-z0)*(x1-x0))/L_ for q in P)
            if max(t)<.98 or min(t)>.02 or off>.05: bad.append(f'{n} {k} 걷기 {min(t):.2f}~{max(t):.2f} 벗어남 {off:.2f}')
        c=get('가까이',k)
        if ST[k]['돌아봄'] and k==list(g['사람'])[0] and len(c)>2: 
            pp=c[-1]; bx=c[0]; want=math.degrees(math.atan2(-(pp[0]-bx[0]),pp[2]-bx[2])); d=abs((c[1][0]-want+180)%360-180)
            if d>8: bad.append(f'{n} {k} 안 돌아봄 {d:.0f}도')
    nt=[l for k in g['사람'] for l in sec.get(('말0',k),[]) if 'data:' in l]
    if not all(M[k]['이름'] in ''.join(nt) for k in g['사람']): bad.append(f'{n} 이름표 {nt}')
    fs=[int(m[1]) for i in range(3) for k in g['사람'] for l in sec.get((f'말{i}',k),[]) for m in [re.search(r'has (\d+) \[',l)] if m]
    if not any(q>=200 for q in fs): bad.append(f'{n} 말 동작 없음 {fs}')
err=[l[:220] for l in s if re.search('ERROR|Exception|Failed to load|Unknown|Invalid|Incorrect|overloaded',l)]
print([(k,sec.get(('가까이',k)),ST[k]) for g in G for k in g['사람'] if any(f' {k} 안 돌' in b for b in bad)]) if bad else 0; print('묶음',PART,'자리',len(G),'사람',sum(len(g['사람']) for g in G),'틀림',len(bad),bad[:40],'오류',len(err),err[:5],'치움',sec.get(('치움',None),['?'])[:1],'초',round(time.time()-t0))
