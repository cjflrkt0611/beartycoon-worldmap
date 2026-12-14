r"""던전새 6호 서버 시험: 가짜 사람(모험 모드)이 걸어서 들어가 풀고, 되돌림·두 번째 풀이·증표를 본다.
먼저 python -I -X utf8 서버준비6.py, 그다음 python -X utf8 시험6.py → 시험6_결과.txt (서버는 끝에 이 스크립트가 끔)"""
import sys, json, math, re, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from 봇 import Srv, Bot, HERE
import numpy as np
from 걷기6 import World, nm
OUT = open(HERE / '시험6_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n); return v
CELLS = {(c['x'], c['y'], c['z']): c['후'] for c in json.load(open(HERE / '던전새6_칸.json', encoding='utf8'))['칸']}
DV = json.load(open(HERE / '던전새6_장치.json', encoding='utf8')); DEVS = DV['장치']
d = np.load(HERE / '판독_6.npz'); VV, X0, Z0 = d['V'], int(d['X0']), int(d['Z0']); KEYS = json.load(open(HERE / 'names_6.json', encoding='utf8'))
def now(p): return KEYS[VV[p[1] + 64, p[2] - Z0, p[0] - X0]]
def worldf(op):
    over = {}
    for k, v in DEVS.items():
        for p, s_ in v['열림' if k in op else '닫힘'].items(): over[tuple(map(int, p.split(',')))] = 'minecraft:' + s_
    def g(p):
        v = over.get(p) or CELLS.get(p) or now(p)
        return 'minecraft:stone' if 'candle[' in v else v               # 봇은 턱을 못 넘으므로 촛불 칸은 돌아감(사람은 넘음)
    return World(g, (500, 38, 2695, 600, 86, 2785))
OPEN = set(DV['처음열림'])
def cell(b): x, y, z = b.pos; return (math.floor(x), math.floor(y + 1e-4), math.floor(z))
def sync(b):
    l = ' '.join(s.ask(f'data get entity {b.name} Pos')); b.pos = tuple(float(v) for v in re.findall(r'(-?[\d.]+)d', l)[:3]); return b.pos
def walk(b, t, op=None):
    w = worldf(OPEN if op is None else op); a = cell(b)
    if not w.stand(a):                                     # 벽에 붙어 소수점이 벽 칸으로 넘어간 때: 옆 칸
        x, y, z = b.pos; c_ = [(math.floor(x + dx), math.floor(y + 1e-4), math.floor(z + dz)) for dx in (0, -.4, .4) for dz in (0, -.4, .4)]
        a = next((q for q in c_ if w.stand(q)), a)
        if w.stand(a): b.go([(a[0] + .5, a[1], a[2] + .5)])
    seen, _ = w.reach([a])
    if t not in seen: say('  길 없음(모델)', a, '→', t); return False
    p = w.path(seen, t); r = [(x + .5, y + (.0625 if 'carpet' in nm(w.b((x, y, z))) else 0), z + .5) for x, y, z in p]
    g = b.go(r); time.sleep(.2); sync(b); return g and cell(b) == t
def blk(p, s_): return s.yes(f'if block {p[0]} {p[1]} {p[2]} {s_}')
def door(k): lo = [p for p, b in DEVS[k]['닫힘'].items() if 'half=lower' in b][0]; return blk(tuple(map(int, lo.split(','))), 'iron_door[open=true]')
def devopen(k): p, b = next(iter(DEVS[k]['열림'].items())); return blk(tuple(map(int, p.split(','))), 'minecraft:' + b.split('[')[0])
SL = [(a, min(a + 3, 68)) for a in range(38, 69, 4)]                # 땅속(겉은 풀·잎이 저절로 바뀔 수 있어 문집만 따로)
def base(): return [s.ask(f'clone 505 {a} 2700 598 {c} 2781 505 {a - 100} 2700 strict replace force')[-1][:60] for a, c in SL] + [s.ask('clone 509 74 2737 517 82 2745 509 -20 2737 strict replace force')[-1][:60]]
def same():
    r = [s.yes(f'if blocks 505 {a} 2700 598 {c} 2781 505 {a - 100} 2700 all') for a, c in SL]
    g = s.yes('if blocks 509 74 2737 517 82 2745 509 -20 2737 all')
    if not g: say('  문집이 다름', [(x, y, z) for x in range(509, 518) for y in range(74, 83) for z in range(2737, 2746) if not s.yes(f'if blocks {x} {y} {z} {x} {y} {z} {x} {y - 94} {z} all')][:12])
    if not all(r):
        out = []
        for (a, c), v in zip(SL, r):
            if v: continue
            for y in range(a, c + 1):
                if s.yes(f'if blocks 505 {y} 2700 598 {y} 2781 505 {y - 100} 2700 all'): continue
                for x in range(505, 599):
                    if not s.yes(f'if blocks {x} {y} 2700 {x} {y} 2781 {x} {y - 100} 2700 all'): out += [(x, y, z) for z in range(2700, 2782) if not s.yes(f'if blocks {x} {y} {z} {x} {y} {z} {x} {y - 100} {z} all')]
                    if len(out) > 20: break
        say('  다른 칸', out[:20], [s.ask(f'data get block {x} {y} {z}')[-1][:120] for x, y, z in out[:3]])
    return all(r) and g
def wait_reset(c0, t=40):
    e = time.time() + t
    while time.time() < e:
        if s.num('#d6_count') > c0: return True
        time.sleep(.5)
    return False
WCOMP = 'minecraft:item_name="돌 추",minecraft:max_stack_size=1,minecraft:custom_data={bt_w6:1b,bt_d6:1b}'
def weights(n):
    for i in range(n): s.ask('summon item 537.5 62.3 2770.5 {Item:{id:"minecraft:flint",count:1,components:{"minecraft:item_name":"돌 추","minecraft:max_stack_size":1,"minecraft:custom_data":{bt_w6:1b,bt_d6:1b}}},PickupDelay:32767}'); time.sleep(.3)
BOOK = lambda c: 'minecraft:written_book[minecraft:written_book_content={title:"%s 책",author:"시험",pages:["시험"],resolved:1b},minecraft:custom_data={bt_b6:"%s",bt_d6:1b}]' % (c, c)
LEC = {l['c']: tuple(l['p']) for l in DV['독서대']}; BX = {c['키']: c for c in DV['상자']}
s = Srv(); bots = []
try:
    er = [l for l in s.lines if 'Failed to load' in l or 'Unknown function' in l or ('ERROR' in l and 'bt_dungeon' in l)]
    ok('시작 로그: 함수 읽기 오류 0', not er, er[:3]); say('  (로그 ERROR 줄 전체)', len([l for l in s.lines if 'ERROR' in l]))
    s.ask('difficulty peaceful'); s.ask('gamerule doDaylightCycle false') if False else None
    ok('사람 오기 전 첫 채우기 0', s.num('#d6_new') == 0)
    b = Bot(); bots.append(b); s.ask('gamemode adventure Tester'); s.ask('tp Tester 553.5 100 2741.5 -90 0'); time.sleep(6); sync(b)
    ok('다가가면 첫 채우기 저절로', s.num('#d6_new') == 1 and s.num('#d6_count') == 1, (s.num('#d6_new'), s.num('#d6_count')))
    ok('입구 앞은 안으로 안 셈', s.num('#d6_in') == 0)
    ok('안내 상자 채워짐', s.yes('if items block 525 63 2738 container.13 minecraft:written_book'))
    ok('표지 글 들어감', '뿌리 서고' in ' '.join(s.ask('data get block 508 76 2738 front_text.messages')))
    say('기준 복사', base()); ok('기준 = 지금', same())
    s.ask('tp Tester 503.5 74 2741.5 -90 0'); time.sleep(2); sync(b)
    # ---------------- 걸어 들어감
    ok('뿌리 문 → 열람 마당 걸음', walk(b, (532, 63, 2741))); time.sleep(1.3); ok('안에 사람 셈', s.num('#d6_in') == 1)
    ok('북쪽 목록실 걸음', walk(b, (534, 63, 2713)))
    ok('책장 틈 → 미끄럼(물)으로 잉크 공방', walk(b, (523, 52, 2712)) or walk(b, (524, 52, 2713)), b.pos)
    h = s.ask('data get entity Tester Health')[-1]; ok('떨어져도 안 다침(체력 20)', '20.0f' in h, h)
    ok('잉크 공방 → 뿌리 기둥 둘레', walk(b, (552, 53, 2733)))
    ok('뿌리 계단 올라 열람 마당', walk(b, (532, 63, 2741)))
    ok('남쪽 목록실', walk(b, (535, 63, 2766)))
    # ① 접시
    weights(2); time.sleep(1.5); ok('추 2개: 문 닫힘', not door('문_목록'), s.num('#d6_w'))
    weights(2); time.sleep(1.5); ok('추 4개: 문 닫힘', not door('문_목록'), s.num('#d6_w'))
    s.ask('kill @e[type=item,x=537,y=62,z=2770,dx=0,dy=0,dz=0]'); time.sleep(.3); weights(3); time.sleep(1.5); ok('추 3개: 남쪽 목록실 문 열림', door('문_목록'), s.num('#d6_w'))
    s.ask('kill @e[type=item,x=537,y=62,z=2770,dx=0,dy=0,dz=0]'); time.sleep(1.5); ok('추 치워도 열린 채', door('문_목록'))
    ok('굴 지나 발코니', walk(b, (571, 63, 2741), OPEN | {'문_목록'}))
    ok('발코니 숨은 책장은 닫힘', not devopen('책장_발코니'))
    ok('발코니 → 남쪽 목록실 → 마당(문 열린 채)', walk(b, (532, 63, 2741), OPEN | {'문_목록'}))
    # 뿌리 틈(떨어짐) → 뿌리 굴 → 사다리 레버
    ok('뿌리 기둥 둘레', walk(b, (552, 53, 2733)))
    ok('뿌리 틈으로 떨어짐 → 물웅덩이', walk(b, (557, 42, 2744)) or walk(b, (556, 42, 2744)), b.pos)
    h = s.ask('data get entity Tester Health')[-1]; ok('떨어져도 안 다침', '20.0f' in h, h)
    ok('수문은 닫힘(물·창살)', blk((568, 44, 2757), 'water') and blk((568, 44, 2753), 'iron_bars'))
    ok('굽은 굴 → 뿌리 굴', walk(b, (528, 43, 2710)))
    ok('사다리 밑', walk(b, (530, 49, 2705)) or walk(b, (530, 50, 2705)), b.pos)
    ok('다락문 처음 닫힘', not blk((530, 52, 2705), 'iron_trapdoor[open=true]'))
    b.use(tuple(DV['레버']['다락문']), 4); time.sleep(1.3); ok('사다리 꼭대기 레버 → 다락문 열림', blk((530, 52, 2705), 'iron_trapdoor[open=true]'))
    ok('사다리로 잉크 공방', walk(b, (528, 53, 2708), OPEN | {'문_목록', '다락문'}))
    # 열쇠 → 지도실
    s.ask('tp Tester 535.5 53 2765.5'); time.sleep(1.5); ok('열쇠 없이 문 앞: 닫힘', not door('문_지도'))
    s.ask('tp Tester 522.5 53 2714.5'); time.sleep(.5); sync(b)
    b.use((521, 53, 2716)); ok('열쇠 상자 열림(모험)', b.screen is not None); b.click(13, 0, 1); b.close(); time.sleep(.3)
    ok('잉크 열쇠 지님', s.yes('if items entity Tester container.* minecraft:tripwire_hook[minecraft:custom_data~{bt_k6:1b}]'))
    ok('지도실 문 앞까지 걸음', walk(b, (535, 53, 2765), OPEN | {'문_목록', '다락문'}))
    inv = ' '.join(s.ask('data get entity Tester Inventory')); mk = re.search(r'Slot: (\d+)b, id: "minecraft:tripwire_hook"', inv); say('  열쇠 칸', mk and mk.group(1))
    if mk and int(mk.group(1)) < 9: b.hold(int(mk.group(1)))
    else: s.ask('item replace entity Tester weapon.mainhand from entity Tester container.%s' % (mk.group(1) if mk else 0))
    time.sleep(1.5); ok('열쇠 들고 서면 지도실 문 열림', door('문_지도'))
    ok('지도실 안', walk(b, (527, 53, 2770), OPEN | {'문_목록', '다락문', '문_지도'}))
    # ② 북동 미로: 천장 뿌리 따라 끝, 책 둘
    op = OPEN | {'문_목록', '다락문', '문_지도'}
    m1 = DV['미로']['북동']; cx = lambda c: (m1['x0'] + 3 * c[0], 53, m1['z0'] + 3 * c[1])
    ok('북동 미로 들목', walk(b, (568, 53, 2722), op))
    for k in 'rb':
        c = BX[k]; p = (c['x'], c['y'], c['z'])
        ok(f'{k} 책 막다른 곳', walk(b, (p[0], 53, p[2] - 1), op), (b.pos, p))
        b.use(p); scr = b.screen
        if scr is not None: b.click(13, 0, 1); b.close(); ok(f'{k} 책 꺼냄', scr is not None and s.yes(f'if items entity Tester container.* minecraft:written_book[minecraft:custom_data~{{bt_b6:"{k}"}}]'))
    e = tuple(m1['길'][-1]); ok('바른 길 끝(붉은 책등)', walk(b, (cx(e)[0] + 1, 53, cx(e)[2] + 1), op), b.pos)
    ok('책장 문 처음 닫힘', not devopen('책장_북동'))
    b.use(tuple(DV['단추']['북동']), 3); time.sleep(.5); ok('붉은 책등 단추 → 책장 문 열림', devopen('책장_북동'))
    op |= {'책장_북동'}
    # ③ 남동 미로: 책장 바뀜
    ok('남동 미로 들목', walk(b, (568, 53, 2758), op))
    m2 = DV['미로']['남동']; p = (BX['g']['x'], 53, BX['g']['z'])
    ok('초록 책 막다른 곳(처음 상태 A)', walk(b, (p[0], 53, p[2] - 1), op), (b.pos, p))
    b.use(p)
    if b.screen is not None: b.click(13, 0, 1); b.close()
    ok('초록 책 꺼냄', s.yes('if items entity Tester container.* minecraft:written_book[minecraft:custom_data~{bt_b6:"g"}]'))
    ok('출구 책장 처음 닫힘', not devopen('책장_gX'))
    e2 = tuple(m2['길'][-1]); ok('남동 미로 끝 칸', walk(b, (m2['x0'] + 3 * e2[0], 53, m2['z0'] + 3 * e2[1]), op), b.pos)
    bt = DV['단추']['남동'][0]; b.use(tuple(bt), 2); time.sleep(.5)
    ok('단추 → 출구 책장 열림·책 쪽 닫힘·발코니 책장 열림', devopen('책장_gX') and not devopen('책장_gK') and devopen('책장_발코니'))
    op = (op - {'책장_gK'}) | {'책장_gX', '책장_발코니'}
    ok('계단 올라 발코니(지름길)', walk(b, (571, 63, 2741), op))
    ok('발코니 → 계단 → 남동 미로(되돌아감)', walk(b, (589, 53, 2758), op))
    b.use(tuple(bt), 2); time.sleep(.5); ok('다시 누르면 책 쪽 열림·출구 닫힘(발코니 책장은 열린 채)', devopen('책장_gK') and not devopen('책장_gX') and devopen('책장_발코니'))
    b.use(tuple(bt), 2); time.sleep(.5); op = (op - {'책장_gK'}) | {'책장_gX'}
    # ④ 봉인 서고
    ok('북동 미로 끝 → 계단 → 봉인 서고', walk(b, (579, 43, 2712), op), b.pos)
    ok('봉인 문 처음 닫힘', not door('문_봉인'))
    say('  지닌 책', [s.yes(f'if items entity Tester container.* minecraft:written_book[minecraft:custom_data~{{bt_b6:"{k}"}}]') for k in 'rbg'])
    s.ask('clear Tester written_book')
    s.ask(f'item replace entity Tester hotbar.0 with {BOOK("b")}')
    walk(b, (575, 43, 2710), op); b.hold(0); b.use(LEC['r'], 1); time.sleep(1.3)
    ok('모험 모드로 독서대에 책 올림', blk(LEC['r'], 'lectern[has_book=true]'))
    ok('다른 색 책(푸른 책을 붉은 독서대에): 안 열림', not door('문_봉인') and s.num('#d6_ps') == 0)
    s.ask(f'setblock {LEC["r"][0]} {LEC["r"][1]} {LEC["r"][2]} air'); s.ask(f'setblock {LEC["r"][0]} {LEC["r"][1]} {LEC["r"][2]} lectern[facing=south]'); s.ask('clear Tester written_book')
    [s.ask(f'item replace entity Tester hotbar.{i} with {BOOK(k)}') for i, k in enumerate('rbg')]; slot = lambda k: 'rbg'.index(k)
    for k in 'rbg':
        sync(b); walk(b, (LEC[k][0], 43, 2710), op); b.hold(slot(k)); b.use(LEC[k], 1); time.sleep(.6)
        if k != 'g': ok(f'{k} 맞음, 아직 닫힘', not door('문_봉인'))
    time.sleep(1.2); ok('책 셋 맞음 → 봉인 문 열림', door('문_봉인')); ok('수문 물 빠짐', blk((568, 44, 2757), 'cave_air') and blk((568, 44, 2753), 'cave_air'))
    op |= {'문_봉인', '수문'}
    ok('첫 책의 방 걸음', walk(b, (579, 43, 2765), op)); time.sleep(1.5)
    ok('증표 받음(점수 1)', '1' in ' '.join(s.ask('scoreboard players get Tester bt_shard6')))
    s.ask('execute store result score #t bt_dg run clear Tester minecraft:echo_shard[minecraft:custom_data~{bt_shard:6b}] 0'); ok('증표 1개', s.num('#t') == 1)
    ok('수문 굴 → 뿌리 밑(물 빠진 길)', walk(b, (560, 43, 2752), op) or walk(b, (565, 43, 2750), op), b.pos)
    ok('다시 첫 책의 방', walk(b, (579, 43, 2765), op)); time.sleep(1.5); s.ask('execute store result score #t bt_dg run clear Tester minecraft:echo_shard 0'); ok('두 번 들어가도 증표 1개', s.num('#t') == 1)
    ok('승강 처음 꺼짐', not blk((537, 50, 2747), 'bubble_column'))
    walk(b, (572, 43, 2770), op); b.use(tuple(DV['레버']['승강']), 5); time.sleep(1.4)
    ok('레버 → 물기둥·마당 다락문 열림', blk((537, 50, 2747), 'bubble_column[drag=false]') and blk((537, 62, 2747), 'iron_trapdoor[open=true]') and blk((537, 42, 2747), 'soul_sand'))
    op |= {'승강'}
    ok('승강 밑 문까지 걸음', walk(b, (537, 43, 2749), op))
    ok('물기둥 칸들 지나 마당까지(몸 부딪힘 없음, 물리는 흉내 아님)', walk(b, (536, 63, 2746), op), b.pos)
    sync(b); ok('밖으로 걸어 나감', walk(b, (504, 74, 2741), op)); time.sleep(1.5); s.ask('tp Tester 553.5 100 2741.5'); time.sleep(2)
    s.ask('execute store result score #t bt_dg run clear Tester *[minecraft:custom_data~{bt_d6:1b}] 0'); ok('나가면 서고 물건 사라짐(증표는 남음)', s.num('#t') == 0 and '1' in ' '.join(s.ask('execute store result score #t bt_dg run clear Tester minecraft:echo_shard 0')) or s.num('#t') == 1)
    # ---------------- 되돌림
    c0 = s.num('#d6_count'); s.ask('scoreboard players set #reset_sec bt_dg 10'); t0 = time.time()
    ok('10초 뒤 저절로 되돌림', wait_reset(c0, 40), round(time.time() - t0, 1)); time.sleep(1.5)
    ok('되돌린 뒤 = 처음(clone 기준과 블록·상자 내용까지)', same())
    ok('문·책장·승강·수문 처음', not door('문_목록') and not door('문_지도') and not door('문_봉인') and not devopen('책장_북동') and devopen('책장_gK') and not devopen('책장_gX') and not devopen('책장_발코니') and blk((568, 44, 2757), 'water') and not blk((537, 50, 2747), 'bubble_column'))
    # ---------------- 두 번째 풀이(다른 사람 흉내: 명령·단추)
    s.ask('scoreboard players set #reset_sec bt_dg 300'); b2 = Bot('Second'); bots.append(b2); s.ask('gamemode adventure Second'); s.ask('tp Second 535.5 63 2766.5'); time.sleep(1.5)
    weights(3); time.sleep(1.5); ok('두 번째: 접시 문 열림', door('문_목록'))
    s.ask('tp Second 589.5 53 2705.5'); time.sleep(.8); sync(b2); b2.use(tuple(DV['단추']['북동']), 3); time.sleep(.5); ok('두 번째: 붉은 책등', devopen('책장_북동'))
    s.ask('tp Second 579.5 43 2711.5'); time.sleep(.5); s.ask('clear Second')
    for i, k in enumerate('rbg'): s.ask(f'item replace entity Second hotbar.{i} with {BOOK(k)}')
    for i, k in enumerate('rbg'): s.ask(f'tp Second {LEC[k][0]}.5 43 2710.5'); time.sleep(.4); sync(b2); b2.hold(i); b2.use(LEC[k], 1); time.sleep(.5)
    time.sleep(1.2); ok('두 번째: 봉인 풀림', door('문_봉인') and blk((568, 44, 2757), 'cave_air'))
    s.ask('tp Second 579.5 43 2765.5'); time.sleep(1.5); ok('두 번째 사람도 증표 한 번', '1' in ' '.join(s.ask('scoreboard players get Second bt_shard6')))
    c0 = s.num('#d6_count'); s.ask('function bt_dungeon:now6'); time.sleep(1); ok('now6 → 처음', s.num('#d6_count') == c0 + 1 and same())
finally:
    say('실패:', BAD)
    for b_ in bots:
        try: b_.k.close()
        except Exception: pass
    s.stop(); say('서버 끔')
