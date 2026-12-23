"""시험 서버(새 평지 세계)에서 개인 던전 구조 확인. 인자: 새 시험 폴더"""
import sys,os,glob,re,time,subprocess,pathlib; HERE=pathlib.Path(__file__).resolve().parent; WS=HERE.parents[1]; sys.path.insert(0,str(HERE)); from 개인던전팩 import 만들기
B=pathlib.Path(sys.argv[1]); (B/'w/datapacks').mkdir(parents=True); 만들기(B/'w/datapacks/bt_shrine',{1:(0,-60,0),2:(100,-60,0)},8,'@e[type=minecraft:mannequin]',40)
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25597\ngamemode=creative\nspawn-monsters=false\npause-when-empty-seconds=-1\nview-distance=4\n')
L=B/'out.log'; p=subprocess.Popen([J,'-Xmx3G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(WS/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
rd=lambda:L.read_text(encoding='utf8',errors='replace'); t=time.time(); K=[0]; bad=[]
def say(*c): [p.stdin.write(x+'\n') for x in c]; p.stdin.flush()
def ask(cmd):       # 명령 하나 돌리고 그 출력만 받음
    K[0]+=1; a,b=f'가{K[0]}끝',f'나{K[0]}끝'; say('say '+a,cmd,'say '+b); e=time.time()
    while time.time()-e<15:
        s=rd()
        if b in s: return s.split(a,1)[1].split(b,1)[0]
        time.sleep(.05)
    return '응답 없음'
def score(n,o='bt_s'): m=re.search(r'has (-?\d+) ',ask(f'scoreboard players get {n} {o}')); return int(m[1]) if m else None
def pos(n): m=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',ask(f'data get entity @e[type=mannequin,tag={n},limit=1] Pos')); return tuple(round(float(v)) for v in m.groups()) if m else None
def dim(n): return 'passed' in ask(f'execute as @e[type=mannequin,tag={n}] at @s if dimension bt_shrine:room').lower()
def ok(t,c,x=''): print('통과' if c else '실패',t,x,flush=True); bad.append(t) if not c else None
try:
    while 'Done (' not in rd() and p.poll() is None and time.time()-t<150: time.sleep(.5)
    print('서버 열림',round(time.time()-t),'초'); print([l[-220:] for l in rd().splitlines() if re.search('ERROR|Exception|Failed to load',l)][:8])
    say('forceload add -32 -32 130 32','gamerule minecraft:max_entity_cramming 0'); time.sleep(1.5); names=[f'p{i}' for i in range(1,11)]
    w=lambda s=1.2: time.sleep(s)
    for i,n in enumerate(names[:9]):         # 아홉 명이 한 사람씩 들어감(칸은 여덟)
        say(f'summon minecraft:mannequin 0.5 -60 0.5 {{Tags:["{n}"],Invulnerable:1b}}'); w(.3); say('function bt_shrine:s1/enter'); w(.3)
        if i==8: break
        for _ in range(20):
            if score(f'#st_1_{i+1}')==2: break
            w(.2)
    w(); P={n:pos(n) for n in names[:9]}; print(P)
    ok('여덟 명이 서로 다른 던전에 들어감',len({P[n] for n in names[:8]})==8 and all(dim(n) for n in names[:8]))
    ok('아홉째는 자리가 없어 입구에 그대로',not dim('p9') and P['p9'][0] in(0,1))
    say('execute in bt_shrine:room run setblock 768 66 256 minecraft:diamond_block'); w(.3)       # 3번 칸에 앞사람 흔적
    say('execute as @e[tag=p3] run function bt_shrine:s1/solve'); w(3); a=pos('p3'); ok('해결 → 입구로 돌아옴',not dim('p3') and a[2] in(5,6) and abs(a[0])<=1,a); ok('해결 기록이 남음',score('@e[tag=p3,limit=1]','bt_done1')==1); ok('나간 뒤 자리가 비워짐',score('#st_1_3')==0)
    ok('다른 사람은 그대로 안에 있음',all(dim(n) for n in names[:8] if n!='p3'))
    say('function bt_shrine:s1/enter'); w(2); ok('기다리던 아홉째가 빈 자리에 들어감',dim('p9') and pos('p9')[0]==768 or dim('p9') and pos('p9')[0]==769,pos('p9'))
    ok('앞사람 흔적이 지워지고 새로 지어짐','passed' in ask('execute in bt_shrine:room if block 768 66 256 minecraft:air').lower())
    say('scoreboard players set @e[tag=p4] bt_quit 1'); w(.8); a=pos('p4'); ok('포기 → 입구로 돌아옴',not dim('p4') and a[2] in(5,6),a); ok('포기는 해결로 치지 않음',score('@e[tag=p4,limit=1]','bt_done1') is None)
    say('execute as @e[tag=p5] in minecraft:overworld run tp @s 40 -60 20'); w(.8); ok('죽거나 밖으로 옮겨지면 기록만 지움',score('@e[tag=p5,limit=1]','bt_room') is None and pos('p5')[0]==40)
    # 끊김: 칸 번호는 남고 그 칸이 다른 사람에게 넘어간 뒤 돌아온 꼴
    say('scoreboard players set @e[tag=p6] bt_run 0'); w(.8); a=pos('p6'); ok('끊긴 사이 자리가 넘어간 사람 → 입구로',not dim('p6') and a[2] in(5,6),a)
    w(2.5); say(*[f'summon minecraft:mannequin {100+i}.5 -60 0.5 {{Tags:["q{i}"],Invulnerable:1b}}' for i in range(3)]); w(.5); say('function bt_shrine:s2/enter'); w(2.5); q=[pos(f'q{i}') for i in range(3)]
    ok('원판에 함께 선 셋은 같은 던전에 들어감',len(set(q))==1 and dim('q0'),q); ok('다른 사당의 던전과 겹치지 않음',q[0][2]>=500)
    say('execute as @e[tag=q0] run function bt_shrine:s2/home'); w(2.5); ok('한 명이 나가도 남은 둘은 계속함',dim('q1') and dim('q2') and score('#st_2_1')==2)
    m=re.search(r'[\d.]+\s*ms',ask('tick query')); print('서버 한 틱',ask('tick query')[-260:].strip())
finally:
    say('stop'); 
    try: p.wait(40)
    except Exception: p.kill()
e=[l[-260:] for l in rd().splitlines() if re.search('ERROR|Exception|Failed|Unknown|Incorrect',l)]; print('오류 줄',len(e),e[:8]); print('실패',bad)
