"""시험 서버에서 두 사당을 끝까지 풀어 봄. 인자: 새 폴더  테트리스|촛불|구조  포트"""
import sys,os,glob,re,time,subprocess,pathlib,json; HERE=pathlib.Path(__file__).resolve().parent; WS=HERE.parents[1]; sys.path.insert(0,str(HERE)); import 사당팩 as K
R=pathlib.Path(sys.argv[1]); what=sys.argv[2]; port=sys.argv[3]; (R/'w/datapacks').mkdir(parents=True); DO={1:(.5,-60,.5,.5,-60,9.5,0),2:(100.5,-60,.5,100.5,-60,9.5,0)}; K.만들기(R/'w/datapacks/bt_shrine',DO,8 if what=='구조' else 2,'@e[type=minecraft:mannequin]',40)
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text(f'level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={port}\ngamemode=creative\nspawn-monsters=false\npause-when-empty-seconds=-1\nview-distance=4\nmax-tick-time=-1\n')
L=R/'out.log'; p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(WS/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
t0=time.time(); N=[0,0]; bad=[]; fh=None
def rd(): return L.read_text(encoding='utf8',errors='replace')
def say(*c): p.stdin.write(''.join(x+'\n' for x in c)); p.stdin.flush()
def ask(*cmd):
    N[0]+=1; b=f'끝{N[0]}끝'; say(*cmd,'say '+b); e=time.time(); s=''
    while time.time()-e<15:
        with open(L,'rb') as f: f.seek(N[1]); s=f.read().decode('utf8','replace')
        if b in s: N[1]+=len(s[:s.index(b)+len(b)].encode()); return s.split(b)[0]
        time.sleep(.004)
    return '응답 없음'
def score(n,*o): s=ask(*[f'scoreboard players get {n} {q}' for q in o]); v=[int(a) for a in re.findall(r'has (-?\d+) \[',s)]; return (v if len(v)==len(o) else [None]*len(o)) if len(o)>1 else (v[0] if v else None)
def pos(n): m=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',ask(f'data get entity @e[type=mannequin,tag={n},limit=1] Pos')); return tuple(float(v) for v in m.groups()) if m else None
def dim(n): return 'passed' in ask(f'execute as @e[type=mannequin,tag={n}] at @s if dimension bt_shrine:room').lower()
def has(c): return 'passed' in ask('execute in bt_shrine:room '+c).lower()
def ok(t,c,x=''): print('통과' if c else '실패',t,x,flush=True); bad.append(t) if not c else None
def step(n):
    s0=score('#tk','bt_s') or 0; say(f'tick step {n}')
    while (score('#tk','bt_s') or 0)<s0+n: time.sleep(.002)
def wait(f,s=8):
    e=time.time()
    while time.time()-e<s:
        if f(): return True
        time.sleep(.1)
    return False
core=lambda s,n=1:f'@e[type=marker,tag=bt_core,x={n*256},y=64,z={s*256},distance=..3,limit=1]'; CS=lambda s,*o:score_in(core(s),*o)
def score_in(sel_,*o): s=ask(*[f'execute in bt_shrine:room run scoreboard players get {sel_} {q}' for q in o]); v=[int(a) for a in re.findall(r'has (-?\d+) \[',s)]; return (v if len(v)==len(o) else [None]*len(o)) if len(o)>1 else (v[0] if v else None)
def to(n,x,y,z,s=1,k=1): return f'execute in bt_shrine:room run tp @e[type=mannequin,tag={n}] {k*256+x} {64+y} {s*256+z}'
def enter(n,s):
    say(f'summon minecraft:mannequin {DO[s][0]} -60 {DO[s][2]} {{Tags:["{n}"],Invulnerable:1b,NoGravity:1b}}'); return wait(lambda:dim(n),12)
def 테트리스():
    ok('원판에 3초 서면 던전으로',enter('a',1),pos('a')); (R/'w/datapacks/t').mkdir(); d=R/'w/datapacks/t'
    say(to('a',0,0,22)); ok('흰 판에 서면 시작',wait(lambda:CS(1,'bt_st')==1)); say('tick freeze'); time.sleep(.3)
    board=[[0]*10 for _ in range(18)]; PAD={'L':(2,22),'R':(-2,22),'T':(0,24),'D':(0,20),'N':(0,22)}; lines=0; pieces=0; ov=0; miss=0
    fit=lambda q,c,r: all(0<=c+a<10 and 0<=r+b<18 and not board[r+b][c+a] for a,b in q)
    def drop(q,c,B_=None):
        r=16
        if not fit(q,c,r): return None
        while fit(q,c,r-1): r-=1
        return r
    def ev(q,c,r):
        b=[l[:] for l in board]; [b[r+y].__setitem__(c+x,1) for x,y in q]; f=[l for l in b if not all(l)]; n=18-len(f); f+=[[0]*10]*n; h=[max((i+1 for i in range(18) if f[i][k]),default=0) for k in range(10)]; ho=sum(1 for k in range(10) for i in range(h[k]) if not f[i][k]); return -.51*sum(h)+.76*n*2-.7*ho*1.6-.18*sum(abs(h[k]-h[k+1]) for k in range(9))
    def press(k,n): 
        x,z=PAD[k]
        for _ in range(n): ask(to('a',x,0,z)); step(1); ask(to('a',0,0,22)); step(1)
    while pieces<90 and time.time()-t0<250:
        ty,ln,st=CS(1,'bt_ty','bt_ln','bt_st')
        if st==2: break
        best=max(((ev(K.ROT[ty][r],c,drop(K.ROT[ty][r],c)),r,c) for r in range(4) for c in range(-1,11) if drop(K.ROT[ty][r],c) is not None),default=None)
        if best is None: ov+=1; break
        _,r,c=best; press('T',r); press('L' if c<4 else 'R',abs(c-4)); q=K.ROT[ty][r]; rr=drop(q,c); ask(to('a',0,0,20)); g0=pieces; k=0
        while k<70:
            step(4); k+=1; m=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d',ask('execute in bt_shrine:room run data get entity @e[type=marker,tag=bt_pc,limit=1] Pos'))
            ro,hd,st=CS(1,'bt_ro','bt_hd','bt_st'); y=float(m[2])-64.5 if m else 99
            if st==2 or (k>1 and y>=15.5) : break
        ask(to('a',0,0,22)); step(1); [board[rr+b].__setitem__(c+a,1) for a,b in q]; f=[l for l in board if not all(l)]; lines+=18-len(f); board[:]=f+[[0]*10 for _ in range(18-len(f))]; pieces+=1
        if CS(1,'bt_ln')!=lines: miss+=1; print('어긋남',pieces,CS(1,'bt_ln'),lines); break
        if pieces in(5,15): 
            S=ask(*[f'execute in bt_shrine:room unless block {256+4-a} {64+b} {256+39} minecraft:air run say 칸_{a}_{b}_' for a in range(10) for b in range(13)]); G={tuple(map(int,e)) for e in re.findall(r'칸_(\d+)_(\d+)_',S)}; W_={(a,b) for b in range(13) for a in range(10) if board[b][a]}; ok(f'조각 {pieces}개 뒤 놀이판이 계산과 같음',G==W_,sorted(G^W_)[:6])
    ok('일곱 줄을 지워 길이 열림',CS(1,'bt_st')==2,f'조각 {pieces} 줄 {lines}'); ok('줄 수·판이 계산과 어긋난 적 없음',miss==0 and ov==0); ok('등 일곱이 켜지고 여덟째는 없음',has('if block 265 71 295 minecraft:sea_lantern') and not has('if block 265 72 295 minecraft:redstone_lamp') and has('if block 265 65 295 minecraft:sea_lantern')); ok('다리와 문',has('if block 255 63 283 minecraft:sea_lantern if block 255 64 295 minecraft:air if block 255 65 296 minecraft:air'))
    say('tick unfreeze',to('a',0,0,45)); time.sleep(.3)
    # 두 번째 던전: 가득 차면 되돌아감
    ok('두 번째 사람은 다른 던전',enter('b',1) and pos('b')[0]>500,pos('b')); c2=core(1,2); say(to('b',0,0,22,1,2)); wait(lambda:score_in(c2,'bt_st')==1); say(f'execute in bt_shrine:room run scoreboard players set {c2} bt_ln 6','execute in bt_shrine:room run fill 507 64 295 515 80 295 minecraft:stone'); say(to('b',0,0,20,1,2)); ok('판이 가득 차면 비우고 넉 줄로 되돌아감',wait(lambda:score_in(c2,'bt_ln')==4,12),score_in(c2,'bt_ln')); say('tag @e[tag=b] add b2'); ok('비운 뒤 이어서 할 수 있음',score_in(c2,'bt_st')==1 and has('if block 510 64 295 minecraft:air'))
    say(to('a',0,5,50.5)); ok('제단 빛판 → 입구로',wait(lambda:not dim('a')),pos('a')); ok('해결 기록',score('@e[tag=a,limit=1]','bt_done1')==1); ok('해결한 사람의 던전만 비워짐',wait(lambda:score('#st_1_1','bt_s')==0) and dim('b'))
    say(to('b',0,0,-8,1,2)); ok('붉은 판에 3초 → 포기하고 입구로',wait(lambda:not dim('b')),pos('b')); ok('포기는 해결 기록 없음',score('@e[tag=b,limit=1]','bt_done1') is None)
def 걷기():
    import numpy as np; from collections import deque
    for s,m in((1,K.B.방1()),(2,K.B.방2())):
        V=m.V.copy(); key=K.B.io.REG.keys; at=lambda x,y,z:key[V[y+m.Y0,z+12,x+15]].split(':')[-1]; air=K.B.AIR
        def box(x0,y0,z0,x1,y1,z1,i): V[y0+m.Y0:y1+1+m.Y0,z0+12:z1+13,x0+15:x1+16]=i
        if s==1: box(-3,0,39,2,7,40,air); box(-3,-1,27,2,-1,40,K.B.pol); box(-3,0,27,2,19,27,air)
        else: [box(-2,0,e+2,1,4,e+2,air) for e in m.ends]
        nm=[k.split(':')[-1].split('[')[0] for k in key]; free=np.array([n in('air','light','white_candle','water') for n in nm])[V]; Q=deque([(0,0,0)]); S={(0,0,0)}
        ft=lambda x,y,z: free[y+m.Y0,z+12,x+15] and free[y+m.Y0+1,z+12,x+15]
        while Q:
            x,y,z=Q.popleft()
            for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
                X,Z=x+dx,z+dz
                if not(-15<=X<15 and -12<=Z<V.shape[1]-12): continue
                for Y in(y+1,y,y-1):
                    if ft(X,Y,Z) and not free[Y-1+m.Y0,Z+12,X+15] and (Y<=y or free[y+2+m.Y0,z+12,x+15]):
                        if (X,Y,Z) not in S: S.add((X,Y,Z)); Q.append((X,Y,Z))
                        break
        g=[q for q in S if at(q[0],q[1]-1,q[2]).startswith('pearlescent')]; ok(f'{s}호 도착 자리에서 증표판까지 걸어서 이어짐',len(g)>0,(len(S),max(q[2] for q in S)))
        # 밝기
        L_=np.zeros(V.shape,int); src={'sea_lantern':15,'pearlescent_froglight':15,'shroomlight':15,'campfire':15,'soul_campfire':10}
        lv=np.array([src.get(n,int(re.search(r'level=(\d+)',k)[1]) if n=='light' else 0) for n,k in zip(nm,key)])[V]; op=np.array([n in('air','light','water','barrier','white_candle','campfire','soul_campfire') or 'glass' in n or 'slab' in n or 'stairs' in n or 'wall' in n for n in nm])[V]; L_=lv.copy()
        for _ in range(15):
            q=np.pad(L_,1); nb=np.maximum.reduce([q[2:,1:-1,1:-1],q[:-2,1:-1,1:-1],q[1:-1,2:,1:-1],q[1:-1,:-2,1:-1],q[1:-1,1:-1,2:],q[1:-1,1:-1,:-2]])-1; L_=np.where(op,np.maximum(L_,nb),lv)
        l=np.array([L_[y+m.Y0,z+12,x+15] for x,y,z in S]); dk=[q for q in S if L_[q[1]+m.Y0,q[2]+12,q[0]+15]<4]; ok(f'{s}호 어두운 자리(빛 0~3) 3% 아래',(l<4).mean()<.03,(round((l<4).mean()*100,1),sorted(dk,key=lambda q:q[2])[:6]))
def 촛불():
    D=K.B.판(); ok('원판에 3초 서면 던전으로',enter('a',2),pos('a')); O=lambda b,z0,c:(256+K.B.cell(b,z0,c)[0]+.5,512+K.B.cell(b,z0,c)[1]+.5)
    clk=lambda b,z0,c:'execute in bt_shrine:room positioned %s 64 %s as @e[type=interaction,tag=bt_c,distance=..0.4] run data merge entity @s {interaction:{player:[I;1,2,3,4],timestamp:1L}}'%O(b,z0,c)
    for s,(b,(a,z0)) in enumerate(zip(D,K.B.STG),1):
        ok(f'{s}번 방 초 {b["초"]}개로 시작',CS(2,'bt_st','bt_b')==[s,b['초']]); door=f'if block 255 65 {512+K_ends[s-1]+2} minecraft:light_blue_stained_glass'; ok('  문이 닫혀 있음',has(door))
        sol=[tuple(c) for k in b['풀이'] for c in k]; ask(to('a',0,0,K_ends[s-1]+4,2)); ok('  닫힌 문을 넘으면 그 방으로 되돌려 보냄',wait(lambda:pos('a')[2]<512+a+2,3),pos('a'))
        ask(clk(b,z0,sol[0])); time.sleep(.2); ask(clk(b,z0,sol[0])); time.sleep(.2); ask(clk(b,z0,sol[0])); time.sleep(.6); ok('  누르고 있어도 초 하나만 놓임',CS(2,'bt_b')==b['초']-1); ask(clk(b,z0,sol[0])); time.sleep(.5); ok('  초 거두기',CS(2,'bt_b')==b['초'])
        if s==3:      # 두 불을 일부러 맞닿게: 붉은 불씨 옆에서 푸른 불씨 옆까지 한 줄
            from collections import deque; bd={tuple(c) for c in b['막힘']}|{tuple(c) for t in b['나무'] for c in t['목표']}; r,z=[tuple(t['샘']) for t in b['나무']]; P={r:None}; q=deque([r])
            while q:
                c=q.popleft()
                for e in K_nb(c,b['W'],b['H']):
                    if e not in P and e not in bd: P[e]=c; q.append(e)
            c=P[z]; path=[]
            while c!=r: path.append(c); c=P[c]
            ask(*[clk(b,z0,c) for c in path]); ok('  두 불이 맞닿으면 꺼짐',wait(lambda:CS(2,'bt_cl')==1,12)); ask(to('a',b['W']/2+2.5,0,a+1,2)); ok('  노란 판에 2초 → 초를 모두 거둠',wait(lambda:CS(2,'bt_b')==b['초'],6)); ok('  다시 켤 수 있는 상태',CS(2,'bt_cl')==0); ask(to('a',0,0,a,2))
        ask(*[clk(b,z0,c) for c in sol[:-1]]); time.sleep(3+.15*len(sol)); ok('  하나 모자라면 안 열림',CS(2,'bt_st','bt_b')==[s,1] and has(door),CS(2,'bt_st','bt_b')); ask(clk(b,z0,sol[-1])); ok('  풀이대로 놓으면 문이 열림',wait(lambda:CS(2,'bt_st')==s+1,14) and not has(door))
    say(to('a',0,5,K_za+1+8.5,2)); ok('제단 빛판 → 입구로',wait(lambda:not dim('a')),pos('a')); ok('해결 기록',score('@e[tag=a,limit=1]','bt_done2')==1); ok('던전이 비워짐',wait(lambda:score('#st_2_1','bt_s')==0))
def 구조():
    n=[f'p{i}' for i in range(1,10)]; ok('여덟 명이 들어감',all([enter(q,1) for q in n[:8]])); ok('서로 다른 던전',len({pos(q)[0] for q in n[:8]})==8); say(f'summon minecraft:mannequin .5 -60 .5 {{Tags:["p9"],Invulnerable:1b}}'); time.sleep(6); ok('아홉째는 입구에서 기다림',not dim('p9'))
    [say(to(q,0,0,22,1,i+1)) for i,q in enumerate(n[:8])]; ok('여덟 곳이 한꺼번에 놀이 중',wait(lambda:all(score_in(core(1,i),'bt_st')==1 for i in range(1,9)))); time.sleep(6); print('  여덟 곳 놀이 중 한 틱:',re.findall(r'Average time per tick: [\d.]+ms|P9\d: [\d.]+ms',ask('tick query')))
    say('execute in bt_shrine:room run setblock 768 66 270 minecraft:diamond_block','scoreboard players set @e[tag=p3] bt_quit 1'); ok('/trigger 포기 → 입구로',wait(lambda:not dim('p3')),pos('p3')); ok('기다리던 아홉째가 저절로 들어감',wait(lambda:dim('p9'),12) and pos('p9')[0]==768,pos('p9')); ok('앞사람 흔적 없음',has('if block 768 66 270 minecraft:air'))
    say('execute as @e[tag=p5] in minecraft:overworld run tp @s 40 -60 20'); time.sleep(.6); ok('밖으로 나가면 기록만 지움',score('@e[tag=p5,limit=1]','bt_room') is None)
    say('tag @e[tag=p6] add keep','scoreboard players set #st_1_6 bt_s 0','scoreboard players set #run_1_6 bt_s 0'); ok('끊긴 사이 비워진 던전에 돌아온 사람 → 입구로',wait(lambda:not dim('p6'),4),pos('p6'))
    say(*[f'summon minecraft:mannequin {100.2+i*.4} -60 .5 {{Tags:["q{i}"],Invulnerable:1b}}' for i in range(3)]); ok('함께 선 셋은 같은 던전',wait(lambda:all(dim(f'q{i}') for i in range(3)),12) and len({pos(f'q{i}') for i in range(3)})==1)
if what=='걷기': p.kill(); 걷기(); sys.exit()
try:
    while 'Done (' not in rd() and p.poll() is None and time.time()-t0<120: time.sleep(.4)
    print('서버 열림',round(time.time()-t0)); r2=K.B.방2(); K_ends,K_za=r2.ends,r2.za; from 촛불판 import nb as K_nb
    e=[l[-300:] for l in rd().splitlines() if re.search('Failed to load|Whilst parsing|Couldn.t|ERROR',l) and 'Perflib' not in l and 'key layers' not in l]; print('읽기 오류',len(e),*e[:8],sep='\n')
    d=R/'w/datapacks/zz/data'; [(d/q).mkdir(parents=True) for q in('minecraft/tags/function','zz/function')]; (d.parent/'pack.mcmeta').write_text('{"pack":{"description":"t","min_format":[107,1],"max_format":[107,1]}}'); (d/'minecraft/tags/function/tick.json').write_text('{"values":["zz:t"]}'); (d/'zz/function/t.mcfunction').write_text('scoreboard players add #tk bt_s 1\n'); say('forceload add -32 -32 130 32','gamerule minecraft:max_entity_cramming 0','reload'); time.sleep(2); say('datapack enable "file/zz"'); time.sleep(1.5)
    if not e and what!='걷기': globals()[what]()
finally:
    say('stop')
    try: p.wait(40)
    except Exception: p.kill()
e=[l[-240:] for l in rd().splitlines() if re.search('ERROR|Exception|Unknown|Incorrect',l) and not re.search('Perflib|key layers|jna',l)]; print('오류 줄',len(e),*e[:6],sep='\n'); print(what,'실패 목록',bad,round(time.time()-t0),'초')
