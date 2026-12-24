"""끊었다 돌아오기·두 사람. 인자: 이름 포트 끊김기다림틱 사당들"""
from sn import *
nm,port,gr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ks=[int(v) for v in sys.argv[4].split(',')]; s=S2(nm,port,ks,2,gr)
def state(n): return dict(태그=s.tags(n).split('tags:')[-1].strip()[-90:] ,안=s.dim(n),탄것='RootVehicle' in s.ask(f'data get entity {n}'),점프=re.findall(r'is ([\d.]+)',s.ask(f'attribute {n} minecraft:jump_strength get')),효과=re.findall(r'id: "minecraft:(\w+)"',s.ask(f'data get entity {n} active_effects')))
def leave(b): b.close(); s.wait(lambda:'No entity' in s.ask(f'data get entity {b.name} Pos'),8)
def sleds(): return len(re.findall('Tags',s.ask(IN+'run execute as @e[type=block_display,tag=sled] run data get entity @s')))
def out(*bs):
    for b in bs: b.phys=False; s.ask(f'scoreboard players set {b.name} bt_quit 1')
    s.wait(lambda:not any(s.dim(b.name) for b in bs),6); time.sleep(.8)
def K24(k,m):
    global a; A,e=m.st[0]; d=m.D[0]; h=d['n']//2; i,r=next((i,r) for i in range(d['n']) for r in range(d['n']) if d['판'][i][r]>=4 and sum(1 for _ in [0]) and 0<=i+Q.D4[d['판'][i][r]-4][0]<d['n'] and 0<=r+Q.D4[d['판'][i][r]-4][1]<d['n'] and d['판'][i+Q.D4[d['판'][i][r]-4][0]][r+Q.D4[d['판'][i][r]-4][1]]==0)
    s.to(a,k,i-h+.5,0,A+3.5+r); s.wait(lambda:'bt_sl' in s.tags('pA'),2); leave(a); pr(24,'타는 중 끊음'); time.sleep(gr/20+2 if gr<200 else 1); a=s.join('pA'); time.sleep(1.5); pr('  돌아온 뒤',state('pA'),s.rel(a,k),'썰매',sleds())
def K30(k,m):
    global a; A,e=m.st[0]; d=m.D[0]; s.to(a,k,Q2.KX[d['들']]+.5,0,A+1.5); s.wait(lambda:'bt_sl' in s.tags('pA'),4); time.sleep(.2); leave(a); pr(30,'나는 중 끊음'); time.sleep(gr/20+2 if gr<200 else 1); a=s.join('pA'); time.sleep(2.2); pr('  돌아온 뒤',state('pA'),s.rel(a,k),'썰매',sleds())
def K25(k,m):
    global a; A,e=m.st[0]; d=m.D[0]; x0,z0,x1,z1=Q2.raft(A,e,d['R'],[1,-1],[1,0]); s.ask(IN+f'run scoreboard players set {s.core(k)} bt_g 0'); s.to(a,k,(x0+x1+1)/2,Q2.HY(d['처음']),(z0+z1+1)/2); s.ask(IN+'run scoreboard players set #n bt_s 2',IN+f'as {s.core(k)} at @s run function bt_shrine:s25/set'); s.wait(lambda:'bt_sl' in s.tags('pA'),6); time.sleep(.2); leave(a); pr(25,'뗏목과 오르는 중 끊음'); time.sleep(gr/20+2 if gr<200 else 1); a=s.join('pA'); time.sleep(2.2); pr('  돌아온 뒤',state('pA'),s.rel(a,k),'썰매',sleds())
def K21(k,m):
    global a; A,e=m.st[0]; s.to(a,k,.5,0,A+9); s.to(a,k,-1.5,0,A+4.5); time.sleep(.4); pr(21,state('pA')); leave(a); time.sleep(gr/20+2 if gr<200 else 1); a=s.join('pA'); time.sleep(1.5); pr('  끊고 돌아온 뒤',state('pA'),s.rel(a,k))
def K26(k,m):
    global a; A,e=m.st[0]; d=m.D[0]; n=d['n']; PU='@e[type=armor_stand,tag=pg1,x=256,y=64,z=%d,distance=..115,limit=1]'%(k*256); g=lambda:tuple(float(v) for v in re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d',s.ask(IN+f'run data get entity {PU} Pos')).groups()); X=lambda i:Q2.FX(n,i)+.5
    s.to(a,k,X(3),0,A+4.5); time.sleep(.3); b=s.join('pB'); s.ask(f'scoreboard players operation pB bt_run = pA bt_run','scoreboard players operation pB bt_room = pA bt_room',IN+f'run tp pB 256 64 {k*256+A+1}'); time.sleep(1); s.to(b,k,X(3),0,A+4.5); time.sleep(.3); pr(26,'둘째 사람은 못 몲:','bt_drv' not in s.tags('pB'))
    if gr<200: out(a); return
    leave(a); time.sleep(.5); pr('  몰던 이가 끊으면 다른 이가 이어받음','bt_drv' in s.tags('pB')); a=s.join('pA'); time.sleep(1); pr('  돌아온 뒤 몰이꾼 표식 A/B','bt_drv' in s.tags('pA'),'bt_drv' in s.tags('pB')); p=g(); s.to(a,k,X(2),0,A+4.5); time.sleep(.2); q=g(); s.to(b,k,X(2),0,A+4.5); time.sleep(.2); r=g(); pr('  A 한 칸, B 한 칸 걸음에 인형',p,q,r); out(b)
def K34(k,m): pass
try:
    a=s.join('pA')
    for k in ks:
        pr('입장',k,s.enter(k,a)); time.sleep(1.2)
        try: globals()[f'K{k}'](k,s.rooms[k])
        except Exception: import traceback; pr(traceback.format_exc()[-600:])
        if s.dim('pA'): out(a)
        pr('  포기한 뒤',state('pA'))
finally: s.stop()
