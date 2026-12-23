"""정본 사본(고친 리전만)에서 실제 입구로 드나들기. 인자: 새 폴더"""
import sys,os,glob,re,time,subprocess,pathlib,shutil; R=pathlib.Path(sys.argv[1]); HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); import 사당설치 as S
W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); w=R/'w'; w.mkdir(parents=True); reg=[p for p in W.rglob('r.5.4.mca') if p.parent.name=='region']; print('리전 폴더',[str(p.parent.relative_to(W)) for p in reg])
[shutil.copy2(p,w/p.name) for p in W.iterdir() if p.is_file() and p.name!='session.lock']; shutil.copytree(W/'datapacks',w/'datapacks',ignore=shutil.ignore_patterns('bt_shrine'))
if (W/'data').exists(): shutil.copytree(W/'data',w/'data')
for p in reg:
    d=w/p.parent.relative_to(W); d.mkdir(parents=True); [shutil.copy2(p.parent/f'r.{q}.mca',d) for q in('5.4','5.5','6.6','6.5')]
S.go(w/'datapacks',True); A={k:S.I.자리(k) for k in(1,2)}
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25594\ngamemode=creative\nspawn-monsters=false\npause-when-empty-seconds=-1\nmax-tick-time=-1\n')
L=R/'out.log'; p=subprocess.Popen([J,'-Xmx3G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(HERE.parents[1]/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
t0=time.time(); n=0; rd=lambda: L.read_text(encoding='utf8',errors='replace')
def ask(*c):
    global n; n+=1; a=len(rd()); p.stdin.write(''.join(x+'\n' for x in c)+f'say 끝{n}끝\n'); p.stdin.flush(); e=time.time()
    while time.time()-e<15:
        s=rd()[a:]
        if f'끝{n}끝' in s: return s
        time.sleep(.05)
    return ''
def wait(f,s=12):
    e=time.time()
    while time.time()-e<s:
        if f(): return True
        time.sleep(.2)
    return False
ok=lambda t,c,x='':print('통과' if c else '실패',t,x,flush=True); inr=lambda q:'passed' in ask(f'execute as @e[type=mannequin,tag={q}] at @s if dimension bt_shrine:room').lower(); pos=lambda q:tuple(float(v) for v in re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',ask(f'data get entity @e[type=mannequin,tag={q},limit=1] Pos')+'[0d, 0d, 0d]').groups())
errs=lambda: [l[-260:] for l in rd().splitlines() if re.search('Failed to load|Whilst parsing|Couldn.t|ERROR|Exception',l) and not re.search('Perflib|oshi|key layers',l)]
try:
    while 'Done (' not in rd() and p.poll() is None and time.time()-t0<150: time.sleep(.5)
    print('서버 열림',round(time.time()-t0)); print('오류',errs()[:6]); print(ask('datapack list enabled')[-400:])
    for k in(1,2):
        x,y,z,bx,by,bz,_=A[k]; ask(f'execute in overworld run forceload add {int(x)-20} {int(z)-20} {int(x)+20} {int(z)+20}'); time.sleep(2); q=f'm{k}'
        ask(f'summon mannequin {bx} {by} {bz} {{Tags:["{q}"],Invulnerable:1b}}'); time.sleep(1.5); a=pos(q); ok(f'{k}호 돌아올 자리가 맨땅 위',abs(a[1]-by)<.01,a); ask(f'tp @e[tag={q}] {x} {y} {z}'); time.sleep(.4); a=pos(q); ok(f'{k}호 원판 위에 섬',abs(a[1]-y)<.01,a)
        ok(f'{k}호 입장',wait(lambda:inr(q)),pos(q))
        if k==1: ask(f'execute in bt_shrine:room run tp @e[tag={q}] 256 60 288'); ok('구덩이에 떨어지면 놀이 단으로',wait(lambda:pos(q)[2]<275 and pos(q)[1]>=64,5),pos(q))
        ask(f'scoreboard players set @e[tag={q}] bt_quit 1'); ok(f'{k}호 포기 → 입구',wait(lambda:not inr(q)),pos(q)); time.sleep(4); ok(f'{k}호 돌아온 뒤 다시 끌려가지 않음',not inr(q))
    shutil.rmtree(w/'datapacks/bt_shrine'); S.go(w/'datapacks',False); a=len(rd()); ask('reload'); time.sleep(4); e=[l[-260:] for l in rd()[a:].splitlines() if re.search('Failed|Whilst|Couldn.t|ERROR',l)]; ok('정본용(@a) 데이터팩 읽기 오류 0',not e,e[:5])
finally:
    p.stdin.write('stop\n'); p.stdin.flush()
    try: p.wait(60)
    except Exception: p.kill()
print('끝 오류',errs()[:6],round(time.time()-t0),'초')
