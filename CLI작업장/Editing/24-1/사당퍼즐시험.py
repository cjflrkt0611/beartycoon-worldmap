"""사당 3~20호를 시험 서버에서 끝까지 풀어 봄. 인자: 새 폴더 사당번호 포트. 번호가 없으면(all) 넷씩 나란히"""
import sys,os,glob,re,time,subprocess,pathlib,math,random; HERE=pathlib.Path(__file__).resolve().parent; WS=HERE.parents[1]
if sys.argv[2:3]==['all']:
    from concurrent.futures import ThreadPoolExecutor as TE; ks=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else range(3,21)
    def go(k): r=subprocess.run([sys.executable,'-X','utf8',__file__,sys.argv[1]+f'/{k}',str(k),str(25600+k)],capture_output=True,text=True,encoding='utf8'); return f'── {k}\n'+'\n'.join(l for l in (r.stdout+r.stderr[-900:]).splitlines() if not l.startswith('통과'))+f'\n   통과 {r.stdout.count(chr(10)+"통과")}'
    with TE(5) as ex: [print(q,flush=True) for q in ex.map(go,ks)]
    sys.exit()
sys.path.insert(0,str(HERE)); import 사당팩 as K, 사당퍼즐 as Q, 사당퍼즐2
R=pathlib.Path(sys.argv[1]); s=int(sys.argv[2]); port=sys.argv[3]; (R/'w/datapacks').mkdir(parents=True); m=K.만들기(R/'w/datapacks/bt_shrine',{s:(.5,-60,.5,.5,-60,9.5,0)},1,'@e[type=minecraft:mannequin]',40)[s]
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text(f'level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={port}\nspawn-monsters=false\npause-when-empty-seconds=-1\nview-distance=4\nmax-tick-time=-1\n')
L=R/'out.log'; p=subprocess.Popen([J,'-Xmx1500M','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(WS/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
t0=time.time(); N=[0,0]; bad=[]; X0,Z0=256,s*256
def rd(): return L.read_text(encoding='utf8',errors='replace')
def say(*c): p.stdin.write(''.join(x+'\n' for x in c)); p.stdin.flush()
def ask(*cmd):
    N[0]+=1; b=f'끝{N[0]}끝'; say(*cmd,'say '+b); e=time.time()
    while time.time()-e<15:
        with open(L,'rb') as f: f.seek(N[1]); q=f.read().decode('utf8','replace')
        if b in q: N[1]+=len(q[:q.index(b)+len(b)].encode()); return q.split(b)[0]
        time.sleep(.003)
    return '응답 없음'
IN='execute in bt_shrine:room '; ME='@e[type=mannequin,tag=a,limit=1]'; CORE=f'@e[type=marker,tag=bt_core,x={X0},y=64,z={Z0},distance=..3,limit=1]'
def num(t): v=[int(a) for a in re.findall(r'has (-?\d+) \[',t)]; return v[0] if v else None
def sc(sel,o): return num(ask(IN+f'run scoreboard players get {sel} {o}'))
def st(): return sc(CORE,'bt_st')
def pos(): g=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',ask(f'data get entity {ME} Pos')); v=[float(a) for a in g.groups()]; return v[0]-X0,v[1]-64,v[2]-Z0
def has(c): return 'passed' in ask(IN+c).lower()
def blk(x,y,z,b): return has(f'if block {X0+math.floor(x)} {64+math.floor(y)} {Z0+math.floor(z)} minecraft:{b}')
def inroom(): return 'passed' in ask(f'execute as {ME} at @s if dimension bt_shrine:room').lower()
def to(x,y,z,r=''): return IN+f'run tp {ME} {X0+x} {64+y} {Z0+z} {r}'.strip()
def ok(t,c,x=''): print('통과' if c else '실패',t,x,flush=True); bad.append(t) if not c else None; return c
def wait(f,t=8):
    e=time.time()
    while time.time()-e<t:
        if f(): return True
        time.sleep(.03)
    return False
def tk(): return num(ask('scoreboard players get #tk bt_s')) or 0
def step(n):
    a=tk(); say(f'tick step {n}')
    while tk()<a+n: time.sleep(.002)
QS=lambda k,i,e='':f'@e[type=interaction,tag=q{s},tag=g{k},tag=i{i}{e},x={X0},y=64,z={Z0},distance=..115,limit=1]'
def ticks(n): a=tk(); wait(lambda:tk()>=a+n,20)
def click(k,i,e=''): ask(IN+f'as {QS(k,i,e)} run data merge entity @s {{interaction:{{player:[I;1,2,3,4],timestamp:1L}}}}'); ticks(8)
door=lambda k:blk(0,1,m.st[k-1][1]+2,Q.THEME[s][0]+'_stained_glass')
def opened(k,t=8): ok(f'{k}단계 풀림, 문 열림',wait(lambda:st()==k+1,t) and not door(k),st())
D=Q.J(s) if s in range(3,36) else None
def S3(k,a,e):
    od=D[k-1]['차례']; inv=sorted(range(5),key=lambda i:od[i]); w=inv[::-1]; [click(k,i) for i in w]; ok('틀린 차례는 꺼짐',wait(lambda:sc(CORE,'bt_n')==0) and st()==k and all(sc(QS(k,i),'bt_v')==-1 for i in range(5))); [click(k,i) for i in inv]
def S4(k,a,e):
    say('tick freeze'); bad_=[]; f=lambda i,r:(Q.LX[i],-1,a+5+4*r)
    for i,r,t in D[k-1]['길']:
        n=0
        while sc(CORE,'bt_t')!=t and n<90: step(1); n+=1
        for h in(0,4):          # 닿을 때와 네 틱 뒤에도 굳어 있음
            if blk(*f(i,r),'air') and (h==0): bad_.append((i,r,t))
    say('tick unfreeze'); ok('풀이 길의 발판이 디딜 때마다 굳어 있음',not bad_,bad_); ask(to(0,-4,a+12)); ok('용암에 빠지면 방 앞으로',wait(lambda:pos()[2]<a+3 and pos()[1]>=0),pos()); ask(to(0,0,e-1))
def S5(k,a,e):
    d=D[k-1]; w=[(i,(o!=n)) for i,(o,n) in enumerate(zip(d['처음'],d['답'][0]))]; w=[i for i,c in w if c]; [click(k,i) for i in w[:-1]]; ok('하나 모자라면 안 열림',st()==k); click(k,w[-1])
def S6(k,a,e):
    d=D[k-1]
    def run(od,spd):
        say('tick freeze'); P=[(x+.5,z+.5) for x,z in d['발판']]; c=P[od[0]]; ask(to(c[0],0,a+c[1])); step(3)
        def walk(q,cut=0):
            nonlocal c
            L_=max(math.dist(c,q)-cut,0); n=max(1,math.ceil(L_/spd*20)) if L_ else 0
            if n: step(n)
            c=q; ask(to(c[0],0,a+c[1])); step(1)
        for i in od[1:]: walk(P[i],1.4)
        walk((0,11.5)); r=True
        for g in range(len(P)):
            walk((0,13+2*g-.6)); 
            if not blk(0,0,a+13+2*g,'air'): r=False; break
        if r: walk((0,e-a+.4)); step(2)
        say('tick unfreeze'); return r
    od=d['차례']; ok('거꾸로 차례는 막힘',not run(od[::-1],5.6)); ask(to(0,0,a+11)); ticks(170); ok('시간이 지나면 문이 모두 닫힘',not any(blk(0,0,a+13+2*g,'air') for g in range(len(od)))); ok('알맞은 차례로 달리면 통과',run(od,5.6))
def S7(k,a,e):
    d=D[k-1]; L_=[(i,v) for i,v in enumerate(d['답'])]; [click(k,i) for i,v in L_[:-1] for _ in range(v)]; ok('추가 남으면 안 열림',st()==k); [click(k,L_[-1][0]) for _ in range(L_[-1][1])]
def S8(k,a,e):
    say(f'data merge entity {ME} {{NoGravity:0b}}'); g=D[k-1]['길']; ask(to(Q.WX[g[0]],-2,a+6)); ok('맞는 고리에서 떠오름',wait(lambda:pos()[1]>5,6),pos()); w=next(i for i in range(4) if i!=g[1]); ask(to(Q.WX[w],3,a+11)); ok('틀린 고리는 떨어져 방 앞으로',wait(lambda:pos()[2]<a+4 and pos()[1]>=-.1,8),pos()); say(f'data merge entity {ME} {{NoGravity:1b}}')
    for r,i in enumerate(g): ask(to(Q.WX[i],3,a+6+5*r)); ok(f'  {r+1}째 줄 바람',wait(lambda:has(f'if entity @e[type=mannequin,tag=a,tag=bt_air]'),2))
    ask(to(0,0,e-1))
def S9(k,a,e):
    d=D[k-1]; n=d['n']; L_=[]
    for i in range(n):
        for r in range(n):
            v=d['처음'][i][r]; c=0
            while v!=d['답'][i][r]: v=Q.ROT(v); c+=1
            L_+=[i*n+r]*c
    [click(k,q) for q in L_[:-1]]; ticks(40); ok('하나 모자라면 안 열림',st()==k); click(k,L_[-1])
def S10(k,a,e): V=D[k-1]['수']; [click(k,i) for i,v in enumerate(V) for _ in range(v-(i==0))]; ok('하나 모자라면 안 열림',st()==k); click(k,0)
def S11(k,a,e):
    d=D[k-1]; h=d['n']//2; ask(to(d['들']-h+.5,0,a+2.5)); ticks(3); ask(to(d['들']-h+.5,0,a+3.5)); mv=0
    def rest():
        q=[None]
        def f(): o=q[0]; q[0]=pos(); return sc(ME,'bt_dr')==0 and o==q[0]
        return wait(f,6)
    rest()
    for v in d['답']:
        x,y,z=pos(); ask(to(x+Q.D4[v][0],0,z+Q.D4[v][1])); rest()
    ok('답대로 미끄러져 출구 칸에 닿음',pos()[2]>=a+3+d['n'],pos()); ask(to(0,0,e-.5))
def S12(k,a,e):
    d=D[k-1]; n=d['n']; h=n//2; B=[tuple(q) for q in d['덩이']]; c0=B[:]
    def one(q,v): i=B.index(tuple(q)); ask(IN+f'as {QS(k,i)} at @s run function bt_shrine:s12/go{v}'); wait(lambda:not has(f'if entity @e[type=interaction,tag=q12,tag=mv]')); g=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',ask(IN+f'run data get entity {QS(k,i)} Pos')); x,_,z=[float(a) for a in g.groups()] if g else [X0,0,Z0]; B[i]=(math.floor(x-X0)+h,math.floor(z-Z0)-a-3)
    A=d['답']; one(*A[0]); one(*A[1]); x,z=m.rs[k]; ask(to(x,0,z)); ok('노란 판이 처음으로 되돌림',wait(lambda:all(blk(i-h,1,a+3+r,'packed_ice') for i,r in c0),6)); B[:]=c0; ask(to(0,0,a)); [one(*q) for q in A[:-1]]; ok('하나 모자라면 안 열림',st()==k); one(*A[-1])
def S13(k,a,e): A=D[k-1]['답']; [click(k,j) for j in A[:-1]]; ok('하나 모자라면 안 열림',st()==k); click(k,A[-1])
def S14(k,a,e):
    d=D[k-1]; click(k,99,',tag=btn'); ok('길이 틀리면 구슬이 되돌아옴',wait(lambda:sc(CORE,'bt_n')==0,15) and st()==k)
    for g,c in enumerate(d['답']):
        i=next(i*d['H']+r for i in range(d['W']) for r in range(d['H']) if d['무리'][i][r]==g); [click(k,i,',tag=tl') for _ in range(c)]
    click(k,99,',tag=btn')
def S15(k,a,e):
    d=D[0]; A=d['답']; f=lambda c:(-10+4*c[0]+.5,a+4+4*c[1]+.5); ask(to(*[f(A[0][0])[0],0,f(A[0][0])[1]])); w=[]; pr=None
    for (c,b),(c2,b2) in zip(A,A[1:]):
        x,z=f(c)
        if b!=b2:
            if pr is None: ask(to(x+1.2,0,z)); ticks(2); ask(to(x,0,z)); ticks(3)
        else:
            x2,z2=f(c2)
            if not blk((x+x2)/2,1,(z+z2)/2,'air'): w.append((c,c2))
            q=[b3 for (c3,b3) in A if c3==c2]; P=any(c2==[u,v] for u,v,_ in d['발판']); ask(to(x2+(1.2 if P else 0),0,z2)); ticks(2)
    ok('답 길이 모두 뚫려 있음',not w,w); ask(to(0,0,e-.5))
def S16(k,a,e):
    ask(to(0,0,a+2))
    for r,l in enumerate(D[0]['길이']):
        ok(f'가락 {r+1} 들려준 뒤 차례가 옴',wait(lambda:sc(CORE,'bt_n')==0 and sc(CORE,'bt_ln')==r,20)); M=[sc(CORE,f'bt_m{q}') for q in range(l)]
        if r==0: click(1,(M[0]+1)%5); ok('틀리면 다시 들려줌',sc(CORE,'bt_n')==-1); wait(lambda:sc(CORE,'bt_n')==0,20)
        for v in M: click(1,v)
def S17(k,a,e): n=D[k-1]['n']; A=D[k-1]['답']; [click(k,i*n+r) for i,r in A[:-1]]; ok('하나 모자라면 안 열림',st()==k); click(k,A[-1][0]*n+A[-1][1])
def S18(k,a,e):
    pt=lambda:sum(not blk(9-u,1+v,e,'black_concrete') for u in range(5) for v in range(5)); ask(to(0,0,a+1)); ticks(3); z=pt(); ask(to(7,0,a+8)); ticks(4); y=pt(); ask(to(-6,0,a+8)); ticks(4); ok('초록 판에 설 때만 무늬가 보임',z==0 and y>0 and pt()==0,(z,y,pt())); V=[sc(QS(k,i),'bt_a') for i in range(25)]; [click(k,i) for i,v in enumerate(V) for _ in range(v)]
def S19(k,a,e):
    for i,p_ in enumerate(D[k-1]):
        ex_,ez=p_['눈']; X,Y,Z=p_['가운데']; ask(to(ex_+2,0,a+ez,f'facing {X0+X} {64+Y} {Z0+a+Z}')); ticks(45); no=not has(f'if entity @e[type=marker,tag=k19,tag=g{k},tag=i{i},tag=ok]'); ask(to(ex_,0,a+ez,f'facing {X0+X} {64+Y} {Z0+a+Z}')); ok(f'  {p_["이름"]}: 비킨 자리는 안 되고 맞는 자리는 됨',no and wait(lambda:has(f'if entity @e[type=marker,tag=k19,tag=g{k},tag=i{i},tag=ok]'),4))
def S20(k,a,e):
    d=D[k-1]; f=lambda q:to(2*q[0]-d['n']+1,0,a+4+2*q[1]); A=d['답']; [(ask(f(q)),ticks(3)) for q in A[:4]]; ok('지나온 판이 사라짐',blk(2*A[0][0]-d['n'],-1,a+3+2*A[0][1],'air')); ask(to(0,-6,a+9)); ok('떨어지면 앞으로, 판이 되돌아옴',wait(lambda:pos()[2]<a+3 and not blk(2*A[0][0]-d['n'],-1,a+3+2*A[0][1],'air'),4),pos()); [(ask(f(q)),ticks(3)) for q in A]
Q2=__import__('사당퍼즐2')
def near(x,z,f=''): ask(to(float(x),0,float(z),f))
def tag(t): return has(f'if entity {ME[:-1]},tag={t}]')
def cell(): p=pos(); return math.floor(p[0]),math.floor(p[2])
def back(a): return wait(lambda:pos()[2]<a+4 and pos()[1]>-.6,4)
def S21(k,a,e):
    d=D[k-1]; ask(to(0,-7,a+9)); ok('떨어지면 방 앞으로',back(a),pos())
    if k==1: P=[(Q2.P1(a,c)[0]+.5,Q2.P1(a,c)[1]+.5) for c in d['답']]; ok('답 길이 이어져 있음',all(not blk(P[i][0]+(P[i+1][0]-P[i][0])*t/4,-1,P[i][1]+(P[i+1][1]-P[i][1])*t/4,'air') for i in range(len(P)-1) for t in range(5)))
    else:
        P=[(Q2.P2(a,c)[0]+1,Q2.P2(a,c)[1]+1) for c in d['길']]; b=next((i,r) for i in range(6) for r in range(d['H']) if [i,r] not in d['길']); X,Z=Q2.P2(a,b); near(X+1,Z+1); ok('거짓 바닥이 무너짐',wait(lambda:blk(X,-1,Z,'air') and blk(X+1,-1,Z+1,'air'))); ask(to(0,-7,a+9)); back(a); ok('  다시 메워짐',not blk(X,-1,Z,'air'))
    near(*P[0]); ok('앞이 안 보임',wait(lambda:'blindness' in ask(f'data get entity {ME} active_effects')))
    for x,z in P: near(x,z); ticks(3)
    ok('  답 자리는 무너지지 않음',not any(blk(x-.5,-1,z-.5,'air') for x,z in P)) if k>1 else None
    ask(to(0,0,e-1)); ok('  건너면 다시 보임',wait(lambda:'blindness' not in ask(f'data get entity {ME} active_effects')))
def S22(k,a,e):
    d=D[k-1]; ticks(60); ok('처음에는 안 열림',st()==k)
    for j in d['답'][:-1]: click(k,j)
    ticks(60); ok('하나 모자라면 안 열림',st()==k); click(k,d['답'][-1])
def S23(k,a,e):
    d=[Q2.J(23)[0],Q2.J(23)[2]][k-1]; z0=a+4; at=lambda w:(Q2.RX(w[0])[0]+Q2.PO[w[1]][0]+.5,-6,z0+1+Q2.RX(w[0])[1]+Q2.PO[w[1]][1]+.5); near(0,a+2); w=lambda b:(lambda X,Z:(X-.5<pos()[0]<X+6.5 and z0+1+Z-.5<pos()[2]<z0+Z+7.5 and pos()[1]<-5))(*Q2.RX(b)); ok('들어가는 돌판 → 첫 방',wait(lambda:w(d['들']))); cur=d['들']; bad_=[]
    for p in d['답']:
        q=next((v if u==p else u) for u,v in d['짝'] if p==u or (not d['한쪽'] and p==v))
        ask(to(*[v+.0 for v in (Q2.RX(cur)[0]+3,-6,z0+1+Q2.RX(cur)[1]+1.5)])); ticks(3); ask(to(*at(p))); 
        if not wait(lambda:w(q[0]),3): bad_.append((p,q,pos()))
        cur=q[0]
    ok('답대로 방을 옮겨 감',not bad_,bad_); X,Z=Q2.RX(d['날']); ask(to(X+1.5,-6,z0+1.8+Z)); ticks(3); ask(to(X+3,-6,z0+4+Z))
def S24(k,a,e):
    d=D[k-1]; h=d['n']//2; near(d['들']-h+.5,a+2.5); ticks(3); x,z=d['들']-h,a+3; near(x+.5,z+.5); ticks(3)
    for i,v in enumerate(d['답']):
        wait(lambda:not tag('bt_sl')); x,z=cell(); near(x+Q.D4[v][0]+.5,z+Q.D4[v][1]+.5); ticks(4)
    ok('답대로 출구 칸에 닿음',wait(lambda:not tag('bt_sl') and cell()==(d['날']-h,a+3+d['n']),6),(cell(),(d['날']-h,a+3+d['n']))); ask(to(0,0,e-.4))
def S25(k,a,e):
    d=D[k-1]; R=d['R']; ctr=lambda c:(Q2.IX[c[0]]+2,Q2.IZ(a,c[1])+1.5) if 0<=c[1]<R else (0,a+1 if c[1]<0 else e-1); H_=lambda c:Q2.HY(d['높이'][c[0]][c[1]]) if 0<=c[1]<R else 0; cur=[1,-1]; bad_=[]; lv=lambda:sc(CORE,'bt_hl')
    ask(to(4.,-5.,a+4.5)); 
    def press(L):
        if cur[1]<0: ask(to(3,0,a+1.5)); ticks(3); ask(to(6,0,a+1.5))
        else: x,z=ctr(cur); ask(to(x-1.6,H_(cur),z)); ticks(3); ask(to(x,H_(cur),z))
        ticks(3)
    ticks(5); ok('물에 빠지면 방 앞으로',back(a),pos())
    for m_ in d['답']:
        L=lv()
        if m_[0]=='걷기': t=m_[1]
        else:
            press(m_[1])
            if m_[0]=='타기':
                t=m_[2]; x0,z0,x1,z1=Q2.raft(a,e,R,cur,t); Y=Q2.HY(L); x,z=(x0+x1+1)/2,(z0+z1+1)/2; 
                if not blk(x,Y-1,z,'barrier'): bad_.append(('뗏목 없음',m_,L))
                ask(to(x,Y,z))
            wait(lambda:lv()==m_[1] and sc(CORE,'bt_g')==0,8); ticks(4)
            if m_[0]=='타기':
                q=pos()
                if abs(q[1]-Q2.HY(m_[1]))>.05 or math.hypot(q[0]-x,q[2]-z)>.1: bad_.append(('함께 안 움직임',m_,q)); break
            else: continue
        x0,z0,x1,z1=Q2.raft(a,e,R,cur,t); Y=Q2.HY(lv()); 
        if not blk((x0+x1+1)/2,Y-1,(z0+z1+1)/2,'barrier') or H_(t)!=Y: bad_.append(('높이 안 맞음',m_,lv()))
        cur=t; x,z=ctr(cur)
        if cur[1]<R: ask(to(x-1.6,H_(cur),z)); ticks(2)
        if pos()[2]<a+2 and cur[1]>=0: bad_.append(('빠짐',m_)); break
    ok('답대로 뗏목을 타고 건넘',not bad_,bad_); ask(to(0,0,e-.5)); wait(lambda:st()==k+1,3)
def S26(k,a,e):
    d=D[k-1]; n=d['n']; x,z=Q2.FX(n,d['들'][0]),a+4; near(x+.5,z-.5); ticks(3); near(x+.5,z+.5); ticks(3); PU=f'@e[type=armor_stand,tag=pg{k},x={X0},y=64,z={Z0},distance=..115,limit=1]'; ok('인형이 따라 하는 사람으로 정해짐',tag('bt_drv')); p=list(d['들']); q=list(d['인형들']); bad_=[]
    for v in d['답']:
        dx,dz=Q.D4[v]; p=[p[0]+dx,p[1]+dz]; u=[q[0]-dx,q[1]+(-dz if d['세로뒤집힘'] else dz)]; q=u if 0<=u[0]<n and 0<=u[1]<n and u not in d['인형벽'] else q; near(Q2.FX(n,p[0])+.5,a+4.5+p[1]); ticks(3)
        g=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',ask(IN+f'run data get entity {PU} Pos')); g=[float(t) for t in g.groups()]; w=(Q2.GX(n,q[0]),a+4+q[1]); r=(math.floor(g[0]-X0),math.floor(g[2]-Z0)-0)
        if r!=w and st()==k: bad_.append((v,p,w,r)); break
    ok('인형이 계산대로 움직임',not bad_,bad_)
def S27(k,a,e):
    d=D[k-1]; zc=a+14; hd=lambda:(sc(CORE,'bt_hl'),sc(CORE,'bt_hr')); ok('바늘 처음 자리',hd()==(d['긴'],d['짧은']),hd()); bad_=[]; loc=4; near(0,a+1)
    def bridge(i): return all(not blk(x,-1,zc+z,'air') for x,z in Q2.HMAT(i))
    for m_ in d['답']:
        if m_=='누름': x,z=Q2.PLT(loc); near(x-2,zc+z) if loc!=4 else near(0,a+1); ticks(3); h=hd(); near(x,zc+z); ticks(4); p=d['판'][loc]; w=((h[0]+p[0])%8,(h[1]+p[1])%8); wait(lambda:hd()==w,2); hd()==w or bad_.append((loc,h,w,hd()))
        elif m_=='가운데로': bridge(loc) or bad_.append(('다리 없음',loc,hd())); near(0,zc)
        else: loc=int(m_[0]); bridge(loc) or bad_.append(('다리 없음',loc,hd()))
        if bad_: break
    ok('바늘 다리로 건너편까지',not bad_ and loc==0,bad_); ask(to(0,0,e-.5))
def S28(k,a,e):
    d=D[k-1]
    for t in range(2):
        v=sc(CORE,'bt_k'); q=d['판'][v]['답']
        if t==0 and k==1: click(k,(q+1)%d['n']); ok('틀리면 말이 바뀌고 쉼',sc(CORE,'bt_k')!=v and sc(CORE,'bt_t')>0); click(k,0); ok('  쉬는 동안은 안 받음',sc(CORE,'bt_n')==0); wait(lambda:sc(CORE,'bt_t')==0,8); v=sc(CORE,'bt_k'); q=d['판'][v]['답']
        click(k,q)
        if t==0: ok('한 번으로는 안 열림',st()==k and sc(CORE,'bt_n')==1)
def S29(k,a,e):
    d=D[k-1]; H=d['H']; M=[(sc(CORE,f'bt_m{j}'),sc(CORE,f'bt_m{j+3}')) for j in range(d['수'])]; ok('숨은 자리가 서로 다름',len(set(M))==len(M),M); no=[(i,r) for i in range(d['W']) for r in range(H) if (i,r) not in M]
    if k<3:
        i,r=no[0]; click(k,i*H+r); w=min(abs(i-x)+abs(r-z) for x,z in M); t=ask(IN+f'run data get entity @e[type=text_display,tag=ng{k},x={X0+Q2.PX(d["W"],i)+.5},y=65.45,z={Z0+a+3.5+3*r},distance=..0.6,limit=1] text'); ok('칸 수가 맞게 나옴',f'"{w}"' in t,(w,t[-60:])); [click(k,i*H+r) for i,r in no[1:Q2.TRY(d)]]; ok('다 쓰면 옮겨 감',sc(CORE,'bt_b')==Q2.TRY(d)); M=[(sc(CORE,f'bt_m{j}'),sc(CORE,f'bt_m{j+3}')) for j in range(d['수'])]
    [click(k,i*H+r) for i,r in M]
def S30(k,a,e):
    d=D[k-1]; P={(i,r):(Q2.KX[i],Q2.KZ(a,r)) for i,r,*_ in d['쪽']}; bad_=[]; ask(to(0,-7,a+9)); ok('떨어지면 방 앞으로',back(a)); near(Q2.KX[d['들']]+.5,a+1.5); wait(lambda:tag('bt_sl'),4); wait(lambda:not tag('bt_sl'),6); cur=min((c for c in P if c[0]==d['들']),key=lambda c:c[1]); rot=0
    def on(c): p=pos(); return abs(p[0]-P[c][0]-.5)<.1 and abs(p[2]-P[c][1]+.5)<.1 and abs(p[1])<.05
    on(cur) or bad_.append(('첫 섬',cur,pos()))
    for m_ in d['답']:
        if bad_: break
        x,z=P[cur]
        if m_=='돌림': near(x+1.5,z-.5); ticks(3); near(x-.5,z+1.5); ticks(4); rot+=1
        else:
            i,r,q,red,sw=next(c for c in d['쪽'] if tuple(c[:2])==cur); q=(q+rot*red)%4; near(x+.5,z+.5); wait(lambda:tag('bt_sl'),4) or bad_.append('안 쏨'); wait(lambda:not tag('bt_sl'),8); u=list(cur)
            while 1:
                u=[u[0]+Q.D4[q][0],u[1]+Q.D4[q][1]]
                if tuple(u) in P or not(0<=u[0]<4 and 0<=u[1]<d['R']): break
            cur=tuple(u)
            if cur in P: on(cur) or bad_.append((m_,cur,pos()))
    ok('답대로 섬을 건너감',not bad_ and cur[1]==d['R'],bad_); wait(lambda:st()==k+1,3)
def S31(k,a,e):
    d=D[k-1]; h=d['W']//2; B=[tuple(b) for b in d['바위']]; X_=lambda c:(c[0]-h,a+4+c[1]); A=d['답']
    def one(b,q):
        i=B.index(tuple(b)); ask(IN+f'as {QS(k,i)} at @s run function bt_shrine:s31/go{q}'); ticks(2); t=(b[0]+Q.D4[q][0],b[1]+Q.D4[q][1]); x,z=X_(t)
        if t[1] in d['용암'] and not blk(x,0,z,'mossy_cobblestone'): B[i]=(-9,-9); return blk(x,-1,z,'cobblestone')
        B[i]=t; return blk(x,0,z,'mossy_cobblestone')
    r=[one(*q) for q in A]; ok('답대로 밀림',all(r),r); x,z=m.rs[k]; ask(to(x,0,z)); ok('노란 판이 처음으로 되돌림',wait(lambda:all(blk(X_(b)[0],0,X_(b)[1],'mossy_cobblestone') for b in d['바위']) and blk(X_((0,d['용암'][0]))[0],-1,X_((0,d['용암'][0]))[1],'air'),6)); B[:]=[tuple(b) for b in d['바위']]; [one(*q) for q in A]
    S={tuple(d['들'])}; q=list(S)
    while q:
        c=q.pop()
        for u,v in Q.D4:
            t=(c[0]+u,c[1]+v)
            if t not in S and 0<=t[0]<d['W'] and 0<=t[1]<d['H'] and blk(X_(t)[0],0,X_(t)[1],'air') and not blk(X_(t)[0],-1,X_(t)[1],'air'): S.add(t); q.append(t)
    ok('건너편까지 걸어짐',any(r==d['H']-1 for _,r in S)); ask(to(0,-2.2,a+4+d['용암'][0]+.5)); ok('용암에 빠지면 방 앞으로',back(a)); ask(to(0,0,e-.5))
def S32(k,a,e):
    d=D[k-1]; f=lambda c:(Q2.CX(c[0])+1,a+4+2*c[1]); L=d['빛'][0]; near(*f(L[0])); ok('붉은 자리에 서면 들켜 방 앞으로',wait(lambda:pos()[2]<a+2.6,4),pos()); near(0,a+1); say('tick freeze'); ticks0=0
    while sc(CORE,'bt_t')!=0: step(1)
    c=d['들']; near(*f(c)); bad_=[]
    for i,v in enumerate(d['답']):
        if v<4: c=[c[0]+Q.D4[v][0],c[1]+Q.D4[v][1]]
        step(6); near(*f(c)); step(6)
        if math.dist((pos()[0],pos()[2]),f(c))>.3: bad_.append((i,v,c,pos(),sc(CORE,'bt_t'))); break
    say('tick unfreeze'); ok('답대로 들키지 않고 건넘',not bad_,bad_); ask(to(0,0,e-.5))
def S33(k,a,e):
    d=D[k-1]; kinds=[0]*d['흰']+[1]*d['검']; T=lambda i:f'@e[type=sheep,tag=sh{k},tag=n{i},x={X0},y=64,z={Z0},distance=..115,limit=1]'
    def sp(i): g=re.search(r'\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d\]',ask(IN+f'run data get entity {T(i)} Pos')); v=[float(q) for q in g.groups()]; return v[0]-X0,v[2]-Z0
    p0=sp(0); near(p0[0],p0[1]-2); ticks(20); p1=sp(0); ok('다가가면 달아남',p1[1]>p0[1]+1,(p0,p1)); near(0,a)
    for i,b in enumerate(kinds):
        gx=8.5 if b==0 else -8.5; way=[(gx,e-9.5),(gx,e-3)]; t0_=time.time()
        while time.time()-t0_<22 and not has(f'if entity {T(i)[:-1]},tag=in]'):
            x,z=sp(i); w=(x,e-13) if z>e-7.4 and abs(x-gx)>3.4 else way[0] if (abs(x-gx)>1.2 and z<e-6) or z<e-10 else way[1]; dx,dz=w[0]-x,w[1]-z; n=max(.1,math.hypot(dx,dz)); near(x-dx/n*2.4,z-dz/n*2.4); ticks(3)
        ok(f'  양 {i+1} 우리에 들어감',has(f'if entity {T(i)[:-1]},tag=in]') or st()!=k,sp(i)); near(0,a) if i<len(kinds)-1 else None
def S34(k,a,e):
    d=D[k-1]; n=d['칸']; c_=lambda:[sc(CORE,f'bt_m{s}') for s in range(n)]; C_=c_(); cur=[0]*n
    def put(g):
        for s in range(n):
            while cur[s]!=g[s]: click(k,s); cur[s]=(cur[s]+1)%d['색']
        click(k,20)
    g=[(v+1)%d['색'] for v in C_]; g[0]=C_[0]; r0=sc(CORE,'bt_n'); put(g); ex=sum(x==y for x,y in zip(g,C_)); to_=sum(min(g.count(v),C_.count(v)) for v in range(d['색'])); PX_=lambda j:(10-n-1-j) if n==3 else 3-j if 0 else (10-n-1-j if n==3 else 3-j); y=1
    G=[Q2.PG(n,j,'x') for j in range(n)]; xs=[int(re.search('~(-?\\d+)',q)[1]) for q in G]; gr=sum(blk(x,y,e,'verdant_froglight') for x in xs); yl=sum(blk(x,y,e,'ochre_froglight') for x in xs); ok('초록·노랑 수가 맞음',(gr,yl)==(ex,to_-ex),((gr,yl),(ex,to_-ex),C_,g)); ok('  고른 색이 줄에 남음',all(blk(11-s,y,e,Q2.KC[g[s]]+'_concrete') for s in range(n)))
    if 1: [click(k,20) for _ in range(7)]; ok('여덟 번이면 새 조합',sc(CORE,'bt_n')==0); C_=c_(); ok('  칠판이 비워짐',all(blk(x,y,e,'black_concrete') for x in range(3,12) for y in range(1,9)) and all(blk(x,y,e,'air') for x in(-2,-1,0,1) for y in(1,3)))
    if st()==k: put(C_)
def S35(k,a,e):
    d=D[k-1]; n=d['n']; G=Q2.lines35(d); f=lambda c:(3*c[0]-6,a+3+3*c[1]+2); P=[f(c) for c in d['답']]; P=[(P[0][0],a+2.5)]+P+[(P[-1][0],a+19.5)]; bad_=[q for q,w in zip(P,P[1:]) for t in range(7) if blk(q[0]+(w[0]-q[0])*t/6,0,q[1]+(w[1]-q[1])*t/6,'barrier')]; ok('답 길에 벽이 없음',not bad_,bad_); w=sum(blk(x-8,0,a+3+z,'barrier')!=bool(G[x,z]) for x in range(0,16,3) for z in range(16)); ok('보이지 않는 벽이 설계대로',w==0,w); ask(to(0,0,e-.5))
exec((HERE/'시험3.py').read_text(encoding='utf8'))          # 12/24 수정한 방
try:
    while 'Done (' not in rd() and p.poll() is None and time.time()-t0<150: time.sleep(.4)
    e_=[l[-300:] for l in rd().splitlines() if re.search('Failed to load|Whilst parsing|Couldn.t|ERROR',l) and 'Perflib' not in l and 'key layers' not in l]; print('읽기 오류',len(e_),*e_[:6],sep='\n')
    d=R/'w/datapacks/zz/data'; [(d/q).mkdir(parents=True) for q in('minecraft/tags/function','zz/function')]; (d.parent/'pack.mcmeta').write_text('{"pack":{"description":"t","min_format":[107,1],"max_format":[107,1]}}'); (d/'minecraft/tags/function/tick.json').write_text('{"values":["zz:t"]}'); (d/'zz/function/t.mcfunction').write_text('scoreboard players add #tk bt_s 1\n'); say('forceload add -32 -32 32 32','reload'); time.sleep(2); say('datapack enable "file/zz"'); time.sleep(1.5)
    say('tick rate 100','summon minecraft:mannequin .5 -60 .5 {Tags:["a"],Invulnerable:1b,NoGravity:1b}')
    if ok('원판에 서면 던전으로',wait(inroom,20)):
        time.sleep(.5)
        for k,(a,e) in enumerate(m.st,1):
            ask(to(0,0,a)); ok(f'{k}단계 시작, 문 닫힘',st()==k and door(k),st()); ask(to(0,0,e+4)); ok('  문을 넘으면 되돌림',wait(lambda:pos()[2]<e-1,3),pos()); globals()[f'S{s}'](k,a,e); opened(k)
            if st()!=k+1: break
        ask(to(0,5,m.za+1+8.5)); ok('제단 → 입구',wait(lambda:not inroom()),pos()); ok('해결 기록',num(ask(f'scoreboard players get {ME} bt_done{s}'))==1); ok('던전 비움',wait(lambda:num(ask(f'scoreboard players get #st_{s}_1 bt_s'))==0))
        print('  틱',re.findall(r'Average time per tick: [\d.]+ms',ask('tick query')))
finally:
    say('stop')
    try: p.wait(40)
    except Exception: p.kill()
e=[l[-240:] for l in rd().splitlines() if re.search('ERROR|Exception|Unknown|Incorrect',l) and not re.search('Perflib|key layers|jna|oshi',l)]; print('오류 줄',len(e),*e[:4],sep='\n'); print(s,'실패 목록',bad,round(time.time()-t0),'초')
