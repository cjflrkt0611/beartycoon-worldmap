r"""던전7호 서버 시험: 가짜 사람(모험 모드)이 처음부터 끝까지 푼다. python -X utf8 시험7.py → 시험7_결과.txt. 먼저 서버준비.py"""
import sys, io as _io, contextlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from 봇 import *
import importlib.util
with contextlib.redirect_stdout(_io.StringIO()): sp = importlib.util.spec_from_file_location('d7', HERE / '던전7호_설계.py'); D7 = importlib.util.module_from_spec(sp); sp.loader.exec_module(D7)
MC = json.load(open(S / '보고/reports/registries.json'))['minecraft:entity_type']['entries']['minecraft:minecart']['protocol_id']
OUT = open(HERE / '시험7_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n)
def cell(b): x, y, z = b.pos; return (math.floor(x), math.floor(y + 1e-4), math.floor(z))
def route(a, b, **k):
    w = D7.W(**k); w.walk(a)
    if b != a and b not in w.par: return None
    p = [b]
    while p[-1] != a: p.append(w.par[p[-1]])
    return [(x + .5, y + (.5 if 'slab' in D7.after((x, y, z)) else 0), z + .5) for x, y, z in reversed(p)]
def walk(b, t, **k):
    r = route(cell(b), t, **k)
    if r is None: return None
    g = b.go(r); time.sleep(.15); return g and cell(b) == t
def sync(b): l = ' '.join(s.ask(f'data get entity {b.name} Pos')); b.pos = tuple(float(v) for v in re.findall(r'(-?[\d.]+)d', l)); return b.pos
def door(n): p = D7.DOOR[n][0]; return s.yes(f'if block {p[0]} {p[1]} {p[2]} iron_door[open=true]')
def shapes(): return [s.yes(f'if block {x} {y} {z} rail[shape={j["꺾어"]}]') for j in D7.J for x, y, z in [j['p']]]
LV = [False] * 3
def levers(b, want):
    for i, j in enumerate(D7.J):
        if LV[i] != want[i]: walk(b, (j['L'][0], 64, 4404)); b.use(j['L']); LV[i] = want[i]
def cart():
    l = ' '.join(s.ask('execute as @e[type=minecart,tag=bt_d7cart] run data get entity @s Pos')); v = re.findall(r'(-?[\d.]+)d', l); return tuple(round(float(q), 1) for q in v[:3]), len(v) // 3
def ride(b):
    walk(b, (2940, 62, 4401)); e = [k for k, t in b.ent.items() if t == MC]; b.mount(e[-1]); 
    if not b.riding: say('  (손으로 타기 안 됨 → ride 명령)'); s.ask(f'ride {b.name} mount @e[type=minecart,tag=bt_d7cart,limit=1]'); time.sleep(.3)
    return bool(b.riding)
def off(b): b.sneak = True; time.sleep(.3); b.sneak = False; time.sleep(.2); sync(b); return not b.riding
def travel(tmax=25):
    far = (2940.5, 62, 4400.5); t0 = time.time(); left = False; tr = []
    while time.time() - t0 < tmax:
        c, n = cart(); tr.append(c); d = abs(c[0] - 2940.5) + abs(c[2] - 4400.5)
        if d > abs(far[0] - 2940.5) + abs(far[2] - 4400.5): far = c
        if d > 2: left = True
        if left and d < .8: return '돌아옴', far, round(time.time() - t0, 1)
        if c[0] > 2973 and c[2] > 4410 and len(tr) > 3 and tr[-3] == c: return '종점', c, round(time.time() - t0, 1)
        time.sleep(.2)
    return '멈춤/시간 넘음', c, tmax
def inv(b): l = ' '.join(s.ask(f'data get entity {b.name} Inventory')); return l
def slot_of(b, word):                                    # 상자 화면에서의 칸 번호
    l = inv(b); 
    for m in re.finditer(r'Slot: (\d+)b', l):
        a = l.rfind('{', 0, m.start()); 
    ents = re.findall(r'(\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})', l[l.find('['):])
    for e in ents:
        if word in e: i = int(re.search(r'Slot: (\d+)b', e).group(1)); return 54 + i if i < 9 else 18 + i, i
    return None, None
def take(b, p, slots):
    b.use(p); 
    if b.screen is None: return False
    for i in slots: b.click(i, 0, 1)
    b.close(); return True
def put(b, p, what):                                     # {'화약': 3} 을 통에
    b.use(p)
    for w, n in what.items():
        q, _ = slot_of(b, w); b.click(q)
        for _ in range(n): b.click(list(what).index(w), 1)
        b.click(q)
    b.close()
def lit(i): x, y, z = D7.BARR[i]['등']; return s.yes(f'if block {x} {y} {z} waxed_copper_bulb[lit=true]')
def gates(b): return [y + 3 / 16 for y in D7.GATE if b.blocks.get((2940, y, 4421), ('', {'open': 'false'}))[1].get('open') == 'false']
def jump(b, delay):                                      # 셋째 등이 켜진 뒤 delay 틱에 발이 구멍으로
    L3 = (2940, 59, 4419); e = time.time() + 12
    while b.blocks.get(L3, (0, {'lit': 'false'}))[1]['lit'] == 'true' and time.time() < e: time.sleep(.005)
    while b.blocks.get(L3, (0, {'lit': 'false'}))[1]['lit'] == 'false' and time.time() < e: time.sleep(.005)
    if delay >= 0: time.sleep(delay * .05)
    else: time.sleep(5 + delay * .05)                    # 다음 박자에서 그만큼 먼저
    x, y, z = b.pos
    for zz in (4422.3, 4422.05, 4421.6): b.pos = (2940.1, y, zz); time.sleep(.05)
    return b.fall(lambda: gates(b), 42.4)
SL = [(40, 58), (59, 74)]                             # 땅속만(겉은 풀이 저절로 자라 비교 안 됨)
def base(): return [s.ask(f'clone 2935 {a} 4392 2977 {c} 4430 2935 {a - 90} 4392 strict replace force')[-1] for a, c in SL]
def same():
    r = [s.yes(f'if blocks 2935 {a} 4392 2977 {c} 4430 2935 {a - 90} 4392 all') for a, c in SL]
    if not all(r):                                       # 다른 칸 찾기
        out = []
        for (a, c), v in zip(SL, r):
            if v: continue
            for y in range(a, c + 1):
                if s.yes(f'if blocks 2935 {y} 4392 2977 {y} 4430 2935 {y - 90} 4392 all'): continue
                for x in range(2935, 2978):
                    if not s.yes(f'if blocks {x} {y} 4392 {x} {y} 4430 {x} {y - 90} 4392 all'): out += [(x, y, z) for z in range(4392, 4431) if not s.yes(f'if blocks {x} {y} {z} {x} {y} {z} {x} {y - 90} {z} all')]
        say('  다른 칸', out[:12])
    return all(r)
def wait_reset(c0, t=40):
    e = time.time() + t
    while time.time() < e:
        if s.num('#d7_count') > c0: return True
        time.sleep(.5)
    return False


s = Srv(); bots = []
try:
    ok('데이터팩 읽기 오류 0(7호)', not [l for l in s.lines if 'Failed to load' in l], [l for l in s.lines if 'Failed to load' in l])
    s.ask('setworldspawn 2954 64 4413'); s.ask('difficulty peaceful'); s.ask('scoreboard players set #reset_sec bt_dg 10'); ok('사람 오기 전 첫 채우기 표시 0', s.num('#d7_new') == 0)
    b = Bot(); bots.append(b); s.ask('tp Tester 2955.5 82 4412.5'); time.sleep(4)
    ok('첫 채우기 저절로', s.num('#d7_new') == 1 and s.num('#d7_count') == 1); ok('입구 앞은 굴 안으로 안 셈', s.num('#d7_in') == 0); ok('모험 모드', '2' in s.ask('data get entity Tester playerGameType')[-1][-2:])
    ok('수레 하나', cart()[1] == 1, cart()); say('기준 복사', base()); ok('기준 = 지금', same())
    ok('바깥 → 들머리 걸음', walk(b, (2954, 64, 4413))); time.sleep(1.2); ok('안에 사람 셈', s.num('#d7_in') == 1)
    ok('선로 마당 걸음', walk(b, (2953, 64, 4404)))
    b2r = walk(b, (2972, 62, 4411)); ok('걸어서 종점', b2r); time.sleep(1.2); ok('걸어오면 문 1 안 열림', not door(1)); r = b.go([(2972.5, 62, 4413.2), (2972.5, 62, 4415.5)]); time.sleep(.2); ok('닫힌 문은 몸으로 못 지나감', r is False or b.pos[2] < 4414.5, b.pos)
    sync(b); ok('마당으로 되돌아옴', walk(b, (2953, 64, 4404)))
    for c in [(0, 0, 0), (0, 1, 1), (1, 0, 0), (1, 1, 1), (0, 0, 1), (0, 1, 0), (1, 0, 1)]:
        levers(b, [bool(v) for v in c]); time.sleep(.2); sh = shapes(); t = ride(b); res = travel(); g = off(b); w = D7.route(c)
        ok(f'레버 {c}', sh == [bool(v) for v in c] and t and res[0] == '돌아옴' and g and not door(1), f'{res} 설계 {w[0]} {w[1]}')
    levers(b, [True, True, False]); ride(b); time.sleep(3.6); f1 = cart(); s.ask('setblock 2954 65 4403 lever[face=floor,facing=north,powered=false]'); time.sleep(.2); ok('달리는 동안 선로 잠김', shapes()[1], f1); s.ask('setblock 2954 65 4403 lever[face=floor,facing=north,powered=true]')
    res = travel(); ok('맞는 길 → 종점', res[0] == '종점', res); ok('문 1 열림', door(1)); ok('내림', off(b), b.pos); say('  자리', b.pos, b.bar[-1:])
    s.ask('tp Tester 2972.5 62 4411.5'); time.sleep(5.5); c = cart(); ok('빈 수레 승강장으로, 하나', c[1] == 1 and abs(c[0][0] - 2940.5) < 1, c)
    ok('창고로 걸음', walk(b, (2970, 62, 4420), doors=(1,)))
    # ② 통
    walk(b, (2975, 62, 4421), doors=(1,)); ok('화물 꺼냄(손으로)', take(b, (2976, 62, 4421), (11, 13, 15)), inv(b)[:0]); ok('화물 지님', all(w in inv(b) for w in ('화약', '가죽', '설탕')))
    walk(b, (2967, 62, 4426), doors=(1,)); put(b, (2967, 62, 4428), {'화약': 2, '가죽': 2}); time.sleep(1.3); ok('덜 넣으면 안 켜짐', not lit(0)); 
    b.use((2967, 62, 4428)); q, _ = slot_of(b, '화약'); b.click(q); b.click(0, 1); b.click(q); b.close(); time.sleep(1.3); ok('붉은 통 맞음', lit(0))
    walk(b, (2970, 62, 4426), doors=(1,)); put(b, (2970, 62, 4428), {'설탕': 5, '화약': 1}); time.sleep(1.3); ok('더 넣으면 안 켜짐', not lit(1)); b.use((2970, 62, 4428)); b.click(0, 1); time.sleep(.1); b.click(0, 1); b.click(0, 1); b.close(); time.sleep(1.5); say('  통2', s.ask('data get block 2970 62 4428 Items')[-1][:300])
    s.ask('execute store result score #t bt_dg if items block 2970 62 4428 container.* sugar')
    n = s.num('#t'); b.use((2970, 62, 4428)); 
    if n != 4: [b.click(0, 0, 1)]; time.sleep(.2); q, _ = slot_of(b, '설탕'); b.click(q); [b.click(0, 1) for _ in range(4)]; b.click(q)
    b.close(); time.sleep(1.5); ok('노란 통 맞음', lit(1)); ok('둘만 맞으면 문 2 닫힘', not door(2))
    walk(b, (2973, 62, 4426), doors=(1,)); b.use((2973, 62, 4428))
    for w in ('화약', '가죽', '설탕'): b.click(slot_of(b, w)[0], 0, 1)
    b.close(); time.sleep(1.5); ok('푸른 통(나머지 모두)', lit(2)); ok('문 2 열림', door(2)); say('  화물 수', [s.num('#d7_t' + k) for k in 'gls'])
    # 2층
    ok('열쇠 방 걸음', walk(b, (2952, 58, 4427), doors=(1, 2))); walk(b, (2940, 58, 4424), doors=(1, 2)); time.sleep(1.5); ok('열쇠 없으면 알림', any('열쇠가 없다' in t for _, t in b.bar)); ok('낙하 보호 켜짐', 'd7_fall' in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d7_fall')) or '-1' in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d7_fall')))
    walk(b, (2952, 58, 4428), doors=(1, 2)); ok('열쇠 꺼냄', take(b, (2952, 58, 4429), (13,)) and '열쇠' in inv(b)); time.sleep(1.3); ok('열쇠 상자 다시 참', s.yes('if items block 2952 58 4429 container.* trial_key'))
    walk(b, (2940, 58, 4424), doors=(1, 2)); sweep = {}
    for dl in (-36, -28, -20, -12, -4, 0, 6, 10, 14, 18, 22, 26, 34):
        h0 = s.ask('data get entity Tester Health')[-1]; r = jump(b, dl); time.sleep(.4); sync(b); won = b.pos[1] < 47; sweep[dl] = ('내려감' if won else '되돌아옴', r[0]); h1 = s.ask('data get entity Tester Health')[-1]
        if h0 != h1: ok(f'뛰기 {dl} 다침 없음', False, h0 + h1)
        if not won and b.pos[2] < 4422: say('   갇힘?', b.pos); time.sleep(2.2); sync(b)
        s.ask('tp Tester 2940.5 58 4423.5'); time.sleep(.4)
    say('  박자(셋째 등 뒤 틱 → 결과)', sweep); ok('일찍·늦게 뛰면 되돌아오고 맞추면 내려감', sweep[0][0] == '내려감' and sweep[-36][0] == '되돌아옴' and sweep[34][0] == '되돌아옴')
    r = jump(b, 4); time.sleep(.3); sync(b); ok('③ 물웅덩이로', b.pos[1] < 47, (r, b.pos)); s.ask('tp Tester 2940.5 43 4424.5'); time.sleep(.3)
    # ④
    ok('금고 앞방 걸음', walk(b, (2957, 43, 4410))); s.ask('clear Tester trial_key'); b.hold(0); b.use((2958, 43, 4410)); ok('열쇠 없이 안 열림', b.screen is None); s.ask('item replace entity Tester weapon.mainhand with trial_key'); b.use((2958, 43, 4410)); ok('다른 시련 열쇠로 안 열림', b.screen is None); b.close()
    s.ask('clear Tester'); s.ask('item replace entity Tester weapon.mainhand from block 2952 58 4429 container.13'); time.sleep(.2); b.use((2958, 43, 4410)); ok('금고 열쇠로 열림', b.screen is not None); ok('문 3 아직 닫힘', not door(3)); b.click(13, 0, 1); b.close(); ok('인장 지님', '인장' in inv(b))
    walk(b, (2952, 43, 4407)); time.sleep(.4); ok('문 3 열림', door(3)); ok('금고로 걸음', walk(b, (2952, 43, 4401), doors=(3,))); time.sleep(1.3); ok('조각 받음', '밀수굴의 조각' in inv(b)); ok('조각 점수', '1' in ' '.join(s.ask('scoreboard players get Tester bt_shard7')))
    walk(b, (2951, 43, 4397), doors=(3,)); ok('보물 상자', take(b, (2951, 43, 4396), (11,)) and 'gold_ingot' in inv(b)); walk(b, (2953, 43, 4397), doors=(3,)); b.use((2953, 43, 4396)); ok('보물표 상자 열림', b.screen is not None); b.close(); say('  보물표', s.ask('data get block 2953 43 4396 Items')[-1][:160])
    time.sleep(1.2); s.ask('execute store result score #t bt_dg run clear Tester echo_shard 0'); ok('조각은 한 번만', s.num('#t') == 1)
    ok('돌음 계단 맨 위까지 걸음', walk(b, (2950, 59, 4416), doors=(3,)), b.pos); b.use(D7.LEV, 0); ok('레버 → 다락문', s.yes('if block 2951 63 4416 iron_trapdoor[open=true]')); ok('다락문으로 들머리', walk(b, (2950, 64, 4416), trap=1), b.pos)
    time.sleep(11); ok('다락문 10초 뒤 닫힘', s.yes('if block 2951 63 4416 iron_trapdoor[open=false]')); ok('들머리 → 바깥', walk(b, (2955, 82, 4412))); time.sleep(1.5); i = inv(b); ok('나가면 열쇠·인장 사라지고 조각·금은 남음', '인장' not in i and '열쇠' not in i and '조각' in i and 'gold' in i)
    ok('낙하 보호 풀림', 'no modifier' in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d7_fall')).lower() or "doesn" in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d7_fall')).lower() or 'has no' in ' '.join(s.ask('attribute Tester minecraft:fall_damage_multiplier modifier value get bt_dungeon:d7_fall')).lower())
    s.ask('summon item 2952.5 43 4401.5 {Item:{id:"minecraft:dirt",count:1}}'); ok('자동 되돌림(10초)', wait_reset(1)); time.sleep(1.5); LV = [False] * 3; ok('되돌린 뒤 처음과 같음', same()); ok('떨어진 물건 0', not s.yes('if entity @e[type=item,x=2936,y=40,z=4393,dx=40,dy=30,dz=36]')); ok('수레 하나(되돌림 뒤)', cart()[1] == 1, cart())
    # 둘이서, 나갔다 오기, 안쪽 단추
    b2 = Bot('Second'); bots.append(b2); s.ask('tp Second 2955.5 82 4412.5'); time.sleep(1); walk(b, (2953, 64, 4404)); levers(b, [True, True, False]); walk(b2, (2953, 64, 4404)); ride(b); ok('둘째 풀이: 종점', travel()[0] == '종점' and door(1)); off(b); s.ask('tp Tester 2972.5 62 4411.5')
    ok('둘째 사람 걸어서 창고', walk(b2, (2970, 62, 4420), doors=(1,))); walk(b2, (2975, 62, 4421), doors=(1,)); take(b2, (2976, 62, 4421), (11, 13, 15)); walk(b2, (2955, 82, 4412), doors=(1,)); time.sleep(1.5); ok('화물 들고 나가면 사라짐', '화약' not in inv(b2)); s.ask('tp Tester 2970.5 62 4420.5'); time.sleep(26); ok('화물 다시 참(6·5·6)', [s.num('#d7_t' + k) for k in 'gls'] == [6, 5, 6], [s.num('#d7_t' + k) for k in 'gls'])
    for p, w in (((2967, 62, 4428), {'g': 3, 'l': 2}), ((2970, 62, 4428), {'g': 1, 's': 4}), ((2973, 62, 4428), {'g': 2, 'l': 3, 's': 2})):
        for i, (k, n) in enumerate(w.items()): s.ask(f'item replace block {p[0]} {p[1]} {p[2]} container.{i} with {D7.ITEM[k][0]}[custom_data={{bt_d7:1b,bt_c7:"{k}"}}] {n}')
    time.sleep(1.5); ok('둘째 풀이: 문 2', door(2)); ok('2층', walk(b, (2952, 58, 4425), doors=(1, 2)))
    b.k.close(); bots.remove(b); s.ask('tp Second 2955.5 82 4412.5'); time.sleep(.5); c0 = s.num('#d7_count'); ok('안에서 접속 끊은 사이 되돌림', wait_reset(c0)); time.sleep(1); ok('처음과 같음(둘째)', same())
    b = Bot(); bots.append(b); time.sleep(1); sync(b); ok('다시 들어오면 2층', 57 < b.pos[1] < 60, b.pos); ok('문 2 닫힌 채', not door(2)); walk(b, (2962, 62, 4425), doors=(2,)); b.use((2962, 63, 4424), 4); ok('안쪽 단추 → 문 2', door(2)); ok('창고로 나옴', b.go([(2963.5, 62, 4425.5), (2964.5, 62, 4425.5)]) and b.pos[0] > 2964); time.sleep(1.5); ok('문 2 다시 닫힘', not door(2))
    walk(b, (2972, 62, 4415)); b.use((2971, 63, 4415), 3); ok('안쪽 단추 → 문 1', door(1)); ok('종점으로 나옴', b.go([(2972.5, 62, 4414.5), (2972.5, 62, 4413.5)])); time.sleep(1.5)
    s.ask('tp Tester 2952.5 43 4403.5'); time.sleep(.5); walk(b, (2952, 43, 4405)); b.use((2951, 44, 4405), 2); ok('안쪽 단추 → 문 3', door(3)); time.sleep(1.5); ok('문 3 다시 닫힘', not door(3)); s.ask('execute store result score #t bt_dg run clear Tester echo_shard 0'); ok('조각 두 번째는 안 줌', s.num('#t') == 1)
    s.ask('tp Tester 2940.5 43 4424.5'); time.sleep(.4); s.ask('clear Tester trial_key'); ok('열쇠 없이 3층에서 바깥으로', walk(b, (2950, 59, 4416)) and (b.use(D7.LEV, 0) or True) and walk(b, (2955, 82, 4412), trap=1), b.pos)
    s.ask('kill @e[type=minecart,tag=bt_d7cart]'); walk(b, (2954, 64, 4413)); time.sleep(2.5); ok('수레 없어지면 다시 놓음', cart()[1] == 1, cart()); s.ask('summon minecart 2945.5 62.1 4400.5 {Tags:["bt_d7cart"]}'); time.sleep(2); ok('옛 수레가 나타나면 하나만 남김', cart()[1] == 1, cart())
    s.ask('execute as @e[type=minecart,tag=bt_d7cart] run tp @s 2955.5 62.1 4401.5'); time.sleep(6); ok('선로 밖 수레 되돌아옴', abs(cart()[0][0] - 2940.5) < 1, cart())
    walk(b, (2940, 62, 4401)); h = [k for k, t in b.ent.items() if t == MC]; [b.send('attack', vi(h[-1])) for _ in range(12)]; time.sleep(1); ok('맨손으로 쳐도 수레 안 부서짐', cart()[1] == 1 and not s.yes('if entity @e[type=item,x=2936,y=40,z=4393,dx=40,dy=30,dz=36]'))
    s.ask('function bt_dungeon:now7'); time.sleep(1.5); ok('now7 뒤 처음과 같음', same()); ok('봇 체력 깎인 적 없음', all(v >= 20 for v in b.hp), b.hp[-5:])
except Exception as e:
    import traceback; say('시험 중단', traceback.format_exc())
finally:
    say('실패 목록', BAD); s.stop(); OUT.close()
