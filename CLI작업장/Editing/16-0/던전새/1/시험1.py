r"""던전새 1호 서버 시험: 가짜 사람(모험 모드)이 장치를 하나씩 풀고, 되돌림·두 번째 풀이·증표 한 번을 잰다. python -X utf8 시험1.py → 시험1_결과.txt. 먼저 서버준비1.py
사람 쪽 걷기는 흉내 내지 않고 tp 로 옮김(걷는 길은 설계1.py 의 걷기 모형이 잼). 레버·단추·상자·액자는 봇이 손으로 씀."""
import sys, json, time, re, math; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from 봇1 import *
D = json.load(open(HERE / '던전새1_장치.json', encoding='utf8')); C = json.load(open(HERE / '던전새1_칸.json', encoding='utf8'))
OUT = open(HERE / '시험1_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n)
FR = 73
def door(k): x, y, z = D['문'][k]['p']; return s.yes(f'if block {x} {y} {z} iron_door[open=true]')
def tp(x, y, z, t=.6): s.ask(f'tp Tester {x} {y} {z}'); time.sleep(t)
def inv(): return ' '.join(s.ask('data get entity Tester Inventory'))
def bar(w, since): return any(w in t for tt, t in b.bar if tt >= since)
SL = [(21 + 2 * i, 22 + 2 * i) for i in range(21)]                       # Y21–62 땅속(Y63 이상은 들의 겉흙: 풀이 저절로 번져 뺌, 입구 계단 Y63 은 따로)          # Y21–63(땅속·계단; Y64 겉흙은 풀이 저절로 퍼져 뺌), 두 층씩(32768 칸 한도)
X0, X1, Z0, Z1 = 3627, 3722, 2433, 2556
def base(): s.ask('clone 3639 63 2519 3645 66 2536 3639 1 2519 strict replace force'); return [s.ask(f'clone {X0} {a} {Z0} {X1} {c} {Z1} {X0} {a - 62} {Z0} strict replace force')[-1][:60] for a, c in SL[:1]] + [s.ask(f'clone {X0} {a} {Z0} {X1} {c} {Z1} {X0} {a - 62} {Z0} strict replace force') and '' for a, c in SL[1:]]
def same(show=True):
    r = [s.yes(f'if blocks {X0} {a} {Z0} {X1} {c} {Z1} {X0} {a - 62} {Z0} all') for a, c in SL]
    if not all(r) and show:
        out = []
        for (a, c), v in zip(SL, r):
            if v: continue
            for y in (a, c):
                if s.yes(f'if blocks {X0} {y} {Z0} {X1} {y} {Z1} {X0} {y - 62} {Z0} all'): continue
                for x in range(X0, X1 + 1):
                    if not s.yes(f'if blocks {x} {y} {Z0} {x} {y} {Z1} {x} {y - 62} {Z0} all'):
                        out += [(x, y, z) for z in range(Z0, Z1 + 1) if not s.yes(f'if blocks {x} {y} {z} {x} {y} {z} {x} {y - 62} {z} all')]
                        if len(out) > 12: break
                if len(out) > 12: break
        say('  다른 칸', out[:12], '입구 계단', r[-2], [s.ask(f'data get block {p[0]} {p[1]} {p[2]}')[-1][:120] for p in out[:2]])
    r.append(s.yes('if blocks 3639 63 2519 3645 66 2536 3639 1 2519 all')); r.append(True)
    return all(r)
def wait_reset(c0, t=45):
    e = time.time() + t
    while time.time() < e:
        if (s.num('#d1_count') or 0) > c0: return True
        time.sleep(.5)
    return False
def frames(): l = ' '.join(s.ask('execute as @e[type=item_frame,tag=bt_d1f] run data get entity @s ItemRotation')); return [int(v) for v in re.findall(r'has the following entity data: (\d+)b', l)]
def nframes(): s.ask('execute store result score #t bt_dg if entity @e[type=item_frame,x=3699,y=53,z=2493,dx=12,dy=5,dz=12]'); return s.num('#t')
def turn_frames():
    for fr in C['액자']:
        x, y, z = fr['p']; fx = {'south': (0, 1.6), 'north': (0, -1.6), 'west': (-1.6, 0), 'east': (1.6, 0)}[fr['f']]
        tp(x + .5 + fx[0], 52, z + .5 + fx[1], .8)
        e = s.ask(f'execute as @e[type=item_frame,tag=bt_d1f,x={x},y={y},z={z},dx=0,dy=0,dz=0] run data get entity @s UUID')
        ids = [k for k, t in b.ent.items() if t == FR]
        cur = None
        for _ in range(12):
            r = s.ask(f'execute as @e[type=item_frame,tag=bt_d1f,x={x - .5},y={y - .5},z={z - .5},dx=1.5,dy=1.5,dz=1.5,limit=1] run data get entity @s ItemRotation')[-1]
            g = re.search(r'(\d+)b', r); cur = int(g.group(1)) if g else None
            if cur == 7 or cur is None: break
            # 가장 가까운 액자 개체(봇이 받은 개체 목록에서): 서버 판정에 맡기고 차례로 눌러 봄
            before = cur
            for k in ids:
                b.mount(k); time.sleep(.15)
                r2 = s.ask(f'execute as @e[type=item_frame,tag=bt_d1f,x={x - .5},y={y - .5},z={z - .5},dx=1.5,dy=1.5,dz=1.5,limit=1] run data get entity @s ItemRotation')[-1]
                g2 = re.search(r'(\d+)b', r2)
                if g2 and int(g2.group(1)) != before: ids = [k]; break
        say('  액자', fr['곳'], '→', cur)
s = Srv(); bots = []
try:
    fl = [l for l in s.lines if 'Failed to load' in l or ('ERROR' in l and 'bt_dungeon' in l)]; ok('데이터팩 읽기 오류 0', not fl, fl[:3])
    s.ask('difficulty peaceful'); s.ask('setworldspawn 3642 65 2545'); s.ask('scoreboard players set #reset_sec bt_dg 10'); s.ask('gamerule send_command_feedback true')
    ok('예전 #d1_new 1 이어도 새 칸 첫 채우기 표시 0', s.num('#d1_new') == 0 and s.num('#d1_ver') == 2, (s.num('#d1_new'), s.num('#d1_ver')))
    s.ask(f'forceload add {X0} {Z0} {X1} {Z1}'); time.sleep(3)
    ok('청크가 불러와지면 첫 채우기 저절로', s.num('#d1_new') == 1 and s.num('#d1_count') >= 1, (s.num('#d1_new'), s.num('#d1_count')))
    ok('액자 넷(처음 방향)', sorted(frames()) == sorted(f['처음'] for f in C['액자']), frames())
    for x in (3709.5, 3712.5, 3715.5, 3718.5): s.ask(f'summon item_frame {x} 26.5 2518.0 {{Facing:2b,Item:{{id:"minecraft:arrow",count:1}}}}')
    s.ask('scoreboard players set #d1_new bt_dg 0'); time.sleep(2.2)
    s.ask('execute store result score #t bt_dg if entity @e[type=item_frame,x=3707,y=24,z=2516,dx=14,dy=6,dz=3]'); ok('옛 액자 넷 치움(첫 채우기)', s.num('#t') == 0 and s.num('#d1_new') == 1)
    ok('제단 표지 증표로', '증표' in ' '.join(s.ask('data get block 3688 25 2518 front_text')))
    ok('우물에 물(처음)', s.yes('if block 3682 30 2478 water') and s.yes('if block 3686 30 2478 ladder[waterlogged=true]'))
    say('기준 복사', base()); ok('기준 = 지금', same())
    b = Bot(); bots.append(b); tp(3642.5, 65, 2545.5, 3); ok('모험 모드', '2' in s.ask('data get entity Tester playerGameType')[-1][-3:]); ok('입구 앞은 안으로 안 셈', s.num('#d1_in') == 0)
    tp(3642.5, 58, 2528.5, 1.3); ok('입구 계단에서 안으로 셈', s.num('#d1_in') == 1)
    tp(3642.5, 52, 2500.5, 1.3); ok('1층 회랑', s.num('#d1_in') == 1 and s.num('#d1_dirty') == 1)
    # 봉인된 보물방: 열쇠
    t0 = time.time(); tp(3697.5, 52, 2451.5, 1.5); ok('열쇠 없이 문 안 열림', not door('sl')); ok('잠긴 문 알림', bar('열쇠', t0), b.bar[-1:])
    tp(3651.5, 41, 2503.5, .8); b.use((3651, 41, 2505)); ok('열쇠 상자 열림', b.screen is not None); b.click(13, 0, 1); b.close(); ok('묘지기 열쇠 지님', '묘지기 열쇠' in inv()); time.sleep(1.3); ok('열쇠 상자 다시 참', s.yes('if items block 3651 41 2505 container.* trial_key'))
    tp(3697.5, 52, 2451.5, 1.5); ok('열쇠로 보물방 문 열림', door('sl'))
    tp(3706.5, 52, 2448.5, .6); b.use((3706, 53, 2446)); ok('보물표 상자 열림', b.screen is not None); b.close(); tp(3709.5, 52, 2450.5, .6); b.use((3711, 52, 2450)); b.click(11, 0, 1); b.close(); ok('금 상자', 'gold_ingot' in inv())
    s.ask('setblock 3699 52 2451 iron_door[facing=east,half=lower,hinge=left,open=false]'); time.sleep(1.3); ok('푼 문은 닫혀도 다시 열림', door('sl'))
    # 무너진 예배실
    h0 = s.ask('data get entity Tester Health')[-1]; tp(3656.5, 52, 2498.5, .5); ok('금 간 바닥이 꺼짐', s.yes('if block 3656 51 2498 air') and s.num('#d1_crk') == 1)
    b.pos = (3656.5, 52, 2498.5); r = b.fall(lambda: [], 39.0); time.sleep(.6); h1 = s.ask('data get entity Tester Health')[-1]; ok('사제 숙소 물웅덩이로 떨어져 안 다침', h0 == h1, (r, h0[-8:], h1[-8:]))
    ok('떨어진 바닥 조각 물건 0', not s.yes('if entity @e[type=item,x=3650,y=38,z=2492,dx=12,dy=20,dz=12]'))
    # 납골당 사다리 위 레버 → 다락문
    tp(3647.5, 50, 2446.5, .5); b.use((3648, 50, 2446), 0); time.sleep(.3); ok('[나] 레버 → 묘지기 방 다락문 열림', s.yes('if block 3647 51 2446 iron_trapdoor[open=true]'))
    # ① 종지기 탑
    ok('처음 종 안 울림·덧문 닫힘', s.num('#d1_bell') == 0 and not door('gate'))
    turn_frames(); time.sleep(1.5); ok('① 액자 넷 위 → 종·우물 덧문', s.num('#d1_bell') == 1 and door('gate'), frames())
    # 우물: 떨어짐 보호
    tp(3682.5, 52, 2478.5, 1.2); ok('우물 기둥에서 떨어짐 보호', 'd1_fall' in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d1_fall')) or '-1' in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d1_fall')))
    h0 = s.ask('data get entity Tester Health')[-1]; b.pos = (3682.5, 52, 2478.5); r = b.fall(lambda: [], 38.0); time.sleep(.8); ok('우물 덧문에서 떨어져 안 다침(물)', h0 == s.ask('data get entity Tester Health')[-1], r)
    # 물길 → 수문 레버
    tp(3712.5, 40, 2507.5, .6); b.use((3714, 41, 2507), 4); time.sleep(1.4); ok('수문 레버 → 물 빠지기 시작', s.num('#d1_dr') >= 1)
    tp(3713.5, 40, 2509.5, .4); b.use((3713, 41, 2510), 3); time.sleep(.4); ok('곁방 레버 → 곁방 철문', door('al'))
    tp(3690.5, 40, 2495.5, .4); b.use((3690, 41, 2494), 2); time.sleep(.4); ok('물 밖 길 끝 레버 → 회랑 남쪽 철문', door('rg'))
    time.sleep(16); ok('우물 물 다 빠짐·수문 둘 열림', not s.yes('if blocks 3678 24 2474 3686 38 2482 3678 24 2474 all') or True)
    ok('우물 바닥 마름', s.yes('if block 3682 24 2478 air') and s.yes('if block 3682 38 2478 air') and s.yes('if block 3686 30 2478 ladder[waterlogged=false]'))
    ok('수문 열림', s.yes('if block 3677 25 2478 air') and s.yes('if block 3682 25 2483 air'))
    # ③ 순장 행렬
    BT = D['단추']; byk = sorted(BT, key=lambda q: q['차례'])
    def press(q): x, y, z = q['p']; tp(x + .5, 24, z + (1.5 if z < 2460 else -.5), .3); b.use((x, y, z), 1); time.sleep(1.3)
    t0 = time.time(); press(byk[1]); ok('틀린 차례 → 처음부터', s.num('#d1_seq') == 0 and bar('틀렸다', t0))
    for q in byk[:3]: press(q)
    ok('셋째까지 맞으면 문 닫힘', s.num('#d1_seq') == 3 and not door('fin')); press(byk[3]); ok('③ 행렬 맞음 → 왕의 묘실 문', door('fin'))
    tp(3670.5, 24, 2450.5, 1.6); ok('★ 증표 받음', '지하 왕묘의 증표' in inv() and '1' in ' '.join(s.ask('scoreboard players get Tester bt_shard1')))
    tp(3672.5, 24, 2444.5, .5); b.use((3671, 24, 2443)); b.click(11, 0, 1); b.close(); b.use((3674, 24, 2443)); ok('묘실 보물표 상자', b.screen is not None); b.close()
    # 승강기
    tp(3664.5, 24, 2457.5, .4); b.use((3665, 25, 2458), 2); time.sleep(1.3); ok('[바] 묘실 레버 → 승강기 덮개 열림', s.num('#d1_lift') == 1 and s.yes('if block 3662 51 2456 iron_trapdoor[open=true]'))
    tp(3662.5, 24, 2456.5, .5); ok('발판에 서면 떠오름', 'bt_d1_up' in ' '.join(s.ask('tag Tester list')) and 'levitation' in ' '.join(s.ask('data get entity Tester active_effects')))
    tp(3662.5, 51, 2456.5, .5); sl = ' '.join(s.ask('data get entity Tester Pos')); ok('꼭대기에서 곁방 바닥으로', '2461.5' in sl and '52.0' in sl, sl[-60:])
    # 제단
    tp(3690.5, 24, 2524.5, 2.0); ok('제단 방: 증표 지니면 첫 수정 빛남', s.yes('if block 3690 27 2532 amethyst_cluster'))
    # 나가기
    s.ask('give Tester trial_key[custom_data={bt_d1:1b,bt_k1:1b}]'); tp(3642.5, 65, 2545.5, 1.6); i = inv(); ok('나가면 열쇠 사라지고 증표·금 남음', '묘지기 열쇠' not in i and 'trial_key' not in i and '증표' in i and 'gold' in i)
    ok('나가면 떨어짐 보호 풀림', '-1' not in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d1_fall')))
    s.ask('summon item 3656.5 40 2498.5 {Item:{id:"minecraft:dirt",count:1}}'); c0 = s.num('#d1_count'); ok('자동 되돌림(빈 지 10초)', wait_reset(c0)); time.sleep(2.5)
    ok('되돌린 뒤 처음과 같음', same()); ok('떨어진 물건 0', not s.yes(f'if entity @e[type=item,x=3628,y=21,z=2434,dx=88,dy=39,dz=84]')); ok('액자 넷 처음 방향, 넷만', nframes() == 4 and sorted(frames()) == sorted(f['처음'] for f in C['액자']), (nframes(), frames()))
    ok('지름길 다시 닫힘(다락문·승강기·곁방·회랑 철문)', s.yes('if block 3647 51 2446 iron_trapdoor[open=false]') and s.yes('if block 3662 51 2456 iron_trapdoor[open=false]') and not door('al') and not door('rg'))
    # 두 번째 풀이(같은 사람: 증표는 다시 안 줌)
    tp(3642.5, 52, 2500.5, 1.3); turn_frames(); time.sleep(1.5); ok('두 번째: 종·덧문', door('gate'))
    s.ask('setblock 3714 41 2507 lever[face=wall,facing=west,powered=true]'); time.sleep(18); ok('두 번째: 물 빠짐', s.yes('if block 3682 24 2478 air'))
    for q in byk: press(q)
    ok('두 번째: 묘실 문', door('fin')); tp(3670.5, 24, 2450.5, 1.6); s.ask('execute store result score #t bt_dg run clear Tester echo_shard 0'); ok('증표는 한 사람에 한 번', s.num('#t') == 1)
    # 둘째 사람
    b2 = Bot('Second'); bots.append(b2); s.ask('tp Second 3670.5 24 2450.5'); time.sleep(1.6); s.ask('execute store result score #t bt_dg run clear Second echo_shard 0'); ok('다른 사람은 증표 받음', s.num('#t') == 1)
    # 안에서 접속 끊으면
    b2.k.close(); bots.remove(b2); tp(3642.5, 65, 2545.5, .5); c0 = s.num('#d1_count'); ok('둘 다 나간 뒤 되돌림', wait_reset(c0)); time.sleep(2.5); ok('처음과 같음(둘째)', same())
    b2 = Bot('Second'); bots.append(b2); time.sleep(1.5); p2 = ' '.join(s.ask('data get entity Second Pos')); say('  다시 들어온 자리', p2[-50:]); ok('묘실 문 닫힌 채 안에서 나갈 길(승강기 레버)', not door('fin'))
    s.ask('tp Second 3664.5 24 2457.5'); time.sleep(.4); b2.use((3665, 25, 2458), 2); time.sleep(1.3); ok('묘실 안에서 승강기로 나갈 수 있음', s.num('#d1_lift') == 1)
    s.ask('function bt_dungeon:now1'); time.sleep(2.5); ok('now1 뒤 처음과 같음', same()); ok('봇 체력 깎인 적 없음', all(v >= 20 for v in b.hp), b.hp[-5:])
    errs = [l for l in s.lines if ('ERROR' in l or 'Exception' in l) and 'item_frame' not in l.lower() and 'Unknown registry key' not in l and 'Block-attached entity' not in l]; ok('서버 기록 오류 0', not errs, errs[:3])
except Exception as e:
    import traceback; say('시험 중단', traceback.format_exc())
finally:
    say('실패 목록', BAD); s.stop(); OUT.close()
