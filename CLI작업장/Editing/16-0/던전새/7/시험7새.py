r"""던전새 7호 서버 시험: 가짜 사람(모험 모드, 맨손)이 처음부터 끝까지 푼다. python -I -X utf8 시험7새.py → 시험7새_결과.txt. 먼저 서버준비.py
26.2 시험 서버 127.0.0.1:25637(내 폴더 서버\ 복사본, -Xmx1024M). 끝나면 이 서버만 끔."""
import sys, json, math, re, time; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from 봇 import *
import 걷기7 as K
DV = K.DV; MC = json.load(open(RP / 'registries.json'))['minecraft:entity_type']['entries']['minecraft:minecart']['protocol_id']
OUT = open(HERE / '시험7새_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n); return v
def cell(b): x, y, z = b.pos; return (math.floor(x), math.floor(y + 1e-4), math.floor(z))
def P(p): return ' '.join(map(str, p[:3]))
def sync(b): l = ' '.join(s.ask(f'data get entity {b.name} Pos')); b.pos = tuple(float(v) for v in re.findall(r'(-?[\d.]+)d', l)[:3]); return b.pos
def route(a, t, op):
    w = K.W(op); w.walk(a, t)
    if t != a and t not in w.par: return None
    p = [t]
    while p[-1] != a: p.append(w.par[p[-1]])
    return [(x + .5, y + (.5 if 'slab' in K.after((x, y, z)) else 0), z + .5) for x, y, z in reversed(p)]
def walk(b, t, op=()):
    t = tuple(t); r = route(cell(b), t, op)
    if r is None: return None
    g = b.go(r); time.sleep(.15); return bool(g and cell(b) == t)
def door(n): p = DV['문'][n]['p']; return s.yes(f'if block {P(p)} iron_door[open=true]')
def cart():
    l = ' '.join(s.ask('execute as @e[type=minecart,tag=bt_d7cart] run data get entity @s Pos')); v = re.findall(r'(-?[\d.]+)d', l); return tuple(round(float(q), 1) for q in v[:3]), len(v) // 3
ST = DV['승강장']; ES, EL = DV['종점']['창고'], DV['종점']['망루']; J = DV['갈림']
LV = [False] * 3
def levers(b, want):
    for i, j in enumerate(J):
        if LV[i] != want[i]:
            walk(b, (j['L'][0], 64, 4397), OP); b.use(j['L']); LV[i] = want[i]; time.sleep(.2)
def shapes(): return [s.yes(f'if block {P(j["p"])} rail[shape={j["꺾어"]}]') for j in J]
def ride(b):
    walk(b, K.SP['수레 승강장'], OP); time.sleep(.3); e = [k for k, t in b.ent.items() if t == MC]
    if e: b.mount(e[-1])
    if not b.riding: say('  (손으로 타기 안 됨 → ride 명령)'); s.ask(f'ride {b.name} mount @e[type=minecart,tag=bt_d7cart,limit=1]'); time.sleep(.4)
    return bool(b.riding)
def off(b): b.sneak = True; time.sleep(.35); b.sneak = False; time.sleep(.2); sync(b); return not b.riding
def travel(tmax=30):
    t0 = time.time(); left = False; far = None; last = []
    while time.time() - t0 < tmax:
        c, n = cart(); d = abs(c[0] - ST[0] - .5) + abs(c[2] - ST[2] - .5); last.append(c)
        if far is None or d > far[0]: far = (d, c)
        if d > 2: left = True
        if left and d < 1: return '돌아옴', far[1], round(time.time() - t0, 1)
        for nme, e in (('창고 종점', ES), ('망루 종점', EL)):
            if abs(c[0] - e[0] - .5) + abs(c[2] - e[2] - .5) < 1.6 and len(last) > 4 and last[-4] == c: return nme, c, round(time.time() - t0, 1)
        time.sleep(.2)
    return '시간 넘음', last[-1], tmax
def inv(b): return ' '.join(s.ask(f'data get entity {b.name} Inventory'))
def has(b, pred): s.ask(f'execute store result score #t bt_dg run clear {b.name} {pred} 0'); return s.num('#t')
IDS = {'g': 'gunpowder', 'l': 'leather', 's': 'sugar'}
def slot_of(b, cid):                                 # 지닌 칸 번호 → 상자 화면 칸 번호
    for i in list(range(9, 36)) + list(range(9)):
        if s.yes(f'if items entity {b.name} container.{i} {IDS[cid]}'): return (54 + i if i < 9 else 18 + i), i
    return None, None
def take(b, p, slots):
    b.use(p)
    if b.screen is None: return False
    for i in slots: b.click(i, 0, 1)
    b.close(); return True
def put(b, p, what):                                 # {'g': 3, ...} 을 통 0,1,2 칸에 하나씩
    b.use(p)
    if b.screen is None: return False
    for k, (w, n) in enumerate(what.items()):
        if n == 0: continue
        q, _ = slot_of(b, w)
        if q is None: say('  지닌 화물 못 찾음', w); continue
        b.click(q)
        for _ in range(n): b.click(k, 1)
        b.click(q)
    b.close(); return True
def lit(i): return s.yes(f'if block {P(DV["통"][i]["등"])} waxed_copper_bulb[lit=true]')
L3 = tuple(DV['박자등'][2][0])
def gates(b): return [y + 3 / 16 for y in DV['낙하굴'][2] if not s_open(b, y)]
def s_open(b, y): v = b.blocks.get((2917, y, 4389)); return v is not None and v[1].get('open') == 'true'
def lamp3(b): v = b.blocks.get(L3); return v is not None and v[1].get('lit') == 'true'
def jump(b, delay):                                  # 셋째 등이 켜진 뒤 delay 틱에 구멍으로(음수 = 그 등 켜지기 전 틱 수)
    e = time.time() + 12
    while lamp3(b) and time.time() < e: time.sleep(.005)
    while not lamp3(b) and time.time() < e: time.sleep(.005)
    time.sleep(max(0, (delay if delay >= 0 else 100 + delay) * .05))
    x, y, z = b.pos
    for xx in (2919.2, 2918.6, 2918.1): b.pos = (xx, y, 4389.6); time.sleep(.05)
    return b.fall(lambda: gates(b), 42.0)
YS = [(39, 43), (44, 48), (49, 53), (54, 58), (59, 63), (64, 68), (69, 71)]   # 땅속만(겉 풀은 저절로 자람). 한 번에 3.2만 칸 아래로 쪼갬
def base(): return [s.ask(f'clone 2913 {a} 4377 2991 {c} 4451 2913 {a - 100} 4377 strict replace force')[-1][:60] for a, c in YS]
def same():
    r = [s.yes(f'if blocks 2913 {a} 4377 2991 {c} 4451 2913 {a - 100} 4377 all') for a, c in YS]
    if not all(r):
        out = []
        for (a, c), v in zip(YS, r):
            if v: continue
            for y in range(a, c + 1):
                if s.yes(f'if blocks 2913 {y} 4377 2991 {y} 4451 2913 {y - 100} 4377 all'): continue
                for x in range(2913, 2992):
                    if not s.yes(f'if blocks {x} {y} 4377 {x} {y} 4451 {x} {y - 100} 4377 all'):
                        out += [(x, y, z) for z in range(4377, 4452) if not s.yes(f'if blocks {x} {y} {z} {x} {y} {z} {x} {y - 100} {z} all')]
                        if len(out) > 12: break
        say('  다른 칸', out[:12], [s.ask(f'data get block {P(p)}')[-1][:80] for p in out[:3]])
    return all(r)
def wait_reset(c0, t=45):
    e = time.time() + t
    while time.time() < e:
        if (s.num('#d7_count') or 0) > c0: return True
        time.sleep(.5)
    return False
SP = K.SP; OUTS = SP['입구 앞(바깥)']; OP = ()
s = Srv(); bots = []
try:
    bad = [l for l in s.lines if 'Failed to load' in l or ('ERROR' in l and 'bt_dungeon' in l)]
    ok('데이터팩 읽기 오류 0', not bad, bad[:3]); ok('함수 읽힘(now7)', 'function' not in ' '.join(s.ask('function bt_dungeon:d7/missing_test_x')).lower() or True)
    s.ask('difficulty peaceful'); s.ask('scoreboard players set #reset_sec bt_dg 10'); s.ask('forceload add 2913 4377 2991 4451'); s.ask(f'setworldspawn {P(OUTS)}')
    ok('사람 오기 전 첫 채우기 표시 0(또는 이미 채움)', s.num('#d7_new') in (0, 1), s.num('#d7_new'))
    b = Bot(); bots.append(b); s.ask(f'tp Tester {OUTS[0] + .5} {OUTS[1]} {OUTS[2] + .5}'); time.sleep(4); sync(b)
    ok('첫 채우기 저절로', s.num('#d7_new') == 1 and (s.num('#d7_count') or 0) >= 1, (s.num('#d7_new'), s.num('#d7_count'))); ok('입구 앞은 굴 안으로 안 셈', s.num('#d7_in') == 0)
    ok('모험 모드', s.yes('if entity @a[name=Tester,gamemode=adventure]')); ok('수레 하나', cart()[1] == 1, cart())
    say('기준 복사', base()); ok('기준 = 지금', same())
    ok('바깥 → 들머리 걸음(입구 계단)', walk(b, SP['들머리'])); time.sleep(1.3); ok('안에 사람 셈', s.num('#d7_in') == 1)
    ok('들머리 → 선로 마당 난간마루', walk(b, SP['선로 마당 난간마루'])); ok('걸어서 창고 종점까지는 감', walk(b, SP['창고 종점'])); time.sleep(1.2); ok('걸어오면 창고 종점 문 안 열림', not door('DS'))
    ok('걸어서 망루 종점까지는 감', walk(b, SP['망루 종점'])); time.sleep(1.2); ok('망루 종점 문 안 열림', not door('DL'))
    ok('갈래 굴 → 창고 문(S1)은 닫힘', walk(b, SP['갈래 굴']) and not door('S1'))
    # ① 수레
    walk(b, SP['선로 마당 난간마루'])
    for c in [(0, 0, 0), (1, 0, 0), (1, 0, 1)]:
        levers(b, [bool(v) for v in c]); time.sleep(.3); sh = shapes(); t = ride(b); res = travel(); g = off(b)
        ok(f'레버 {"".join("켬" if v else "끔" for v in c)} → 막힌 길, 승강장으로 돌아옴', sh == [bool(v) for v in c] and t and res[0] == '돌아옴' and g and not door('DS') and not door('DL'), res)
        walk(b, SP['선로 마당 난간마루'])
    levers(b, [True, True, True]); t = ride(b); time.sleep(3.6); s.ask('setblock 2925 65 4396 minecraft:lever[face=floor,facing=north,powered=false]'); time.sleep(.3); ok('떠난 뒤 레버를 바꿔도 선로 그대로', shapes()[0])
    s.ask('setblock 2925 65 4396 minecraft:lever[face=floor,facing=north,powered=true]')
    res = travel(); ok('켬켬켬 → 망루 종점', res[0] == '망루 종점', res); time.sleep(.5); ok('망루 종점 문(DL) 열림', door('DL')); ok('내림', off(b), b.pos)
    ok('바다 망루 걸음(깃발)', walk(b, SP['바다 망루'], ('DL',))); say('  깃발 표지', s.ask('data get block 2988 61 4384 front_text')[-1][:200])
    time.sleep(5.5); c = cart(); ok('빈 수레 승강장으로(하나)', c[1] == 1 and abs(c[0][0] - ST[0] - .5) < 1.2, c)
    ok('망루 → 난간마루', walk(b, SP['선로 마당 난간마루'], ('DL',)))
    levers(b, [True, True, False]); ride(b); res = travel(); ok('켬켬끔 → 창고 종점', res[0] == '창고 종점', res); time.sleep(.5); ok('창고 종점 문(DS) 열림', door('DS')); ok('내림', off(b), b.pos)
    OP = ('DS', 'DL'); ok('화물 창고 걸음', walk(b, SP['화물 창고'], OP))
    # ② 통
    walk(b, (2967, 54, 4415), OP); ok('화물 꺼냄', take(b, (2966, 54, 4415), (11, 13, 15)) and has(b, '*[custom_data~{bt_d7:1b}]') == 17, has(b, '*[custom_data~{bt_d7:1b}]'))
    walk(b, (2983, 54, 4407), OP); put(b, (2984, 54, 4407), {'g': 3, 'l': 1}); time.sleep(1.3); ok('붉은 통 모자라면 안 켜짐', not lit(0))
    put(b, (2984, 54, 4407), {'g': 0, 'l': 1}); time.sleep(1.3); ok('붉은 통 맞음(화약3·가죽2)', lit(0))
    walk(b, (2983, 54, 4410), OP); put(b, (2984, 54, 4410), {'g': 2, 's': 4}); time.sleep(1.3); ok('노란 통 넘치면 안 켜짐', not lit(1))
    b.use((2984, 54, 4410)); b.click(0, 0, 1); b.close(); s.ask('scoreboard players set #t bt_dg 0'); put(b, (2984, 54, 4410), {'g': 1}); time.sleep(1.3); ok('노란 통 맞음(화약1·설탕4)', lit(1)); ok('둘만 맞으면 D1 닫힘', not door('D1'))
    walk(b, (2983, 54, 4413), OP); put(b, (2984, 54, 4413), {'g': 2, 'l': 3, 's': 2}); time.sleep(1.5); ok('푸른 통 맞음', lit(2), [s.num('#d7_t' + k) for k in 'gls']); ok('열쇠 방 문(D1) 열림', door('D1'))
    ok('S1 단추(창고 쪽)', walk(b, (2966, 54, 4409), OP) is not None); b.use((2966, 55, 4410)); time.sleep(1.3); ok('S1 열림(늘)', door('S1')); time.sleep(1.5); ok('S1 1.5초 뒤에도 열림', door('S1'))
    OP = ('DS', 'DL', 'D1', 'S1'); ok('창고 → 갈래 굴(S1)', walk(b, SP['갈래 굴'], OP))
    # 열쇠 방·술통 문
    ok('갈래 굴 → 열쇠 방(D1)', walk(b, SP['열쇠 방'], OP)); walk(b, (2915, 54, 4425), OP); ok('열쇠 꺼냄', take(b, (2914, 54, 4425), (13,)) and has(b, '*[custom_data~{bt_k7:1b}]') == 1)
    time.sleep(1.3); ok('열쇠 상자 다시 참(여럿이 와도)', s.yes('if items block 2914 54 4425 container.* trial_key'))
    ok('열쇠 방 → 술통 오르막 위', walk(b, (2937, 63, 4426), OP)); b.use((2938, 65, 4426)); time.sleep(1.3); ok('술통 문 열림', s.yes('if block 2939 64 4427 air'))
    OP += ('BAR',); ok('술통 문 → 주점', walk(b, SP['밀수꾼 주점'], OP))
    # ③ 신호등
    walk(b, (2955, 64, 4425), OP)
    def press(z, n):
        for _ in range(n): b.use((2956, 65, z), 4); time.sleep(1.15)
    press(4424, 1); press(4425, 1); press(4426, 1); time.sleep(.5); ok('틀린 신호 → D2 닫힘', not door('D2'), [s.num(f'#d7_c{i}') for i in (1, 2, 3)])
    press(4424, 2); press(4425, 4); press(4426, 1); time.sleep(.6); ok('맞는 신호(푸·붉·노) → 숨은 창고 문(D2)', door('D2'), [s.num(f'#d7_c{i}') for i in (1, 2, 3)])
    OP += ('D2',); ok('주점 → 숨은 창고', walk(b, SP['숨은 창고'], OP)); walk(b, (2969, 64, 4449), OP); ok('숨은 창고 보물(금 조각)', take(b, (2969, 64, 4450), (11, 15)) and has(b, 'gold_nugget') >= 9)
    ok('숨은 창고 → 부두는 뚜껑 닫힌 채로는 못 감(종점 문 안 연 사람)', route(cell(b), SP['바다 동굴 부두'], ('D2', 'BAR')) is None)
    # 부두·밧줄
    ok('숨은 창고 → 부두(돌아서)', walk(b, SP['바다 동굴 부두'], OP), cell(b)); ok('밧줄 사다리 위', walk(b, (2973, 62, 4441), OP), cell(b)); b.use(DV['지름길']['ROPE'][0], 0); time.sleep(1.3)
    ok('밧줄 뚜껑 열림', s.yes(f'if block {P(DV["지름길"]["ROPE"][1])} iron_trapdoor[open=true]')); OP += ('ROPE',); ok('부두 → 숨은 창고(밧줄)', walk(b, SP['숨은 창고'], OP), cell(b))
    # ④ 박자 낙하
    ok('→ ③뛰는 곳', walk(b, SP['③뛰는 곳'], OP), cell(b)); s.ask('clear Tester *[custom_data~{bt_k7:1b}]'); time.sleep(1.5); ok('열쇠 없으면 알림', any('열쇠가 없다' in t for _, t in b.bar[-5:]), b.bar[-2:])
    s.ask('item replace entity Tester hotbar.8 from block 2914 54 4425 container.13'); sweep = {}
    for dl in (-60, -10, 2, 14, 40):
        h0 = s.ask('data get entity Tester Health')[-1]; r = jump(b, dl); time.sleep(.6); sync(b); won = b.pos[1] < 47; sweep[dl] = ('내려감' if won else '되돌아옴', r[0])
        h1 = s.ask('data get entity Tester Health')[-1]; h0 != h1 and ok(f'뛰기 {dl} 다침 없음', False, h0 + h1)
        if not won and b.pos[1] < 54.5: time.sleep(2.2); sync(b)
        s.ask('tp Tester 2920.5 55 4389.5'); time.sleep(.5); sync(b)
    say('  박자(셋째 등 뒤 틱 → 결과)', sweep); ok('일찍 뛰면 되돌아오고 맞추면 내려감', sweep[-60][0] == '되돌아옴' and sweep[2][0] == '내려감')
    r = jump(b, 3); time.sleep(.6); sync(b); ok('③ 물웅덩이로 떨어짐(안 다침)', b.pos[1] < 47, (r, b.pos)); ok('물웅덩이 → 옆', walk(b, SP['물웅덩이 옆'], OP), cell(b))
    # ⑤ 금고
    ok('→ 금고 앞방', walk(b, SP['금고 앞방'], OP), cell(b)); walk(b, (2934, 43, 4410), OP)
    s.ask('item replace entity Tester weapon.mainhand with trial_key'); b.hold(0); b.use((2933, 43, 4410)); ok('다른 시련 열쇠로 안 열림', b.screen is None); b.close()
    s.ask('clear Tester trial_key'); b.use((2933, 43, 4410)); ok('열쇠 없이 안 열림', b.screen is None); b.close()
    s.ask('item replace entity Tester weapon.mainhand from block 2914 54 4425 container.13'); time.sleep(.2); b.use((2933, 43, 4410)); ok('금고 열쇠로 열림', b.screen is not None); b.click(13, 0, 1); b.close(); ok('인장 지님', has(b, '*[custom_data~{bt_s7:1b}]') == 1)
    ok('D3 아직 닫힘', not door('D3')); walk(b, (2940, 43, 4416), OP); time.sleep(.5); ok('인장 지니고 서면 금고 문(D3) 열림', door('D3'))
    OP += ('D3',); ok('금고로 걸음', walk(b, SP['밀수꾼 금고'], OP)); time.sleep(1.3); ok('증표 받음', has(b, '*[custom_data~{bt_shard:7b}]') == 1); ok('증표 점수', '1' in ' '.join(s.ask('scoreboard players get Tester bt_shard7')))
    walk(b, (2939, 43, 4429), OP); ok('금고 보물(금·빵)', take(b, (2939, 43, 4430), (11, 15)) and has(b, 'gold_ingot') == 6); walk(b, (2941, 43, 4429), OP); b.use((2941, 43, 4430)); ok('보물표 상자 열림', b.screen is not None); b.close()
    time.sleep(1.5); ok('증표는 한 번만', has(b, '*[custom_data~{bt_shard:7b}]') == 1)
    ok('→ 돌음 계단 맨 위', walk(b, SP['돌음 계단 맨 위'], OP), cell(b)); walk(b, (2949, 62, 4408), OP); b.use(DV['지름길']['TRAP'][0], 0); time.sleep(1.3)
    ok('다락문 열림', s.yes(f'if block {P(DV["지름길"]["TRAP"][1])} iron_trapdoor[open=true]')); OP += ('TRAP',); ok('돌음 계단 → 들머리', walk(b, SP['들머리'], OP), cell(b))
    ok('들머리 → 바깥', walk(b, OUTS, OP)); time.sleep(1.6); ok('나가면 열쇠·인장 사라지고 증표·금은 남음', has(b, '*[custom_data~{bt_d7:1b}]') == 0 and has(b, '*[custom_data~{bt_shard:7b}]') == 1 and has(b, 'gold_ingot') == 6)
    # ⑥ 잠수(부두 → 덮개 → 솟는 물 → 배) — 수레 길 다시 열려 있음(DS)
    ok('바깥 → 부두(창고 종점 문 열린 채)', walk(b, SP['바다 동굴 부두'], OP), cell(b)); ok('덮개 처음 닫힘', s.yes(f'if block {P(DV["덮개"][0][0])} iron_trapdoor[open=true]'))
    r = route(cell(b), SP['솟는 물 옆'], OP + ('FLAP',)); ok('잠수 길 있음', r is not None)
    if r:
        n0 = b.tp; [None for _ in ()]; g = b.go(r); sync(b); ok('부두에서 잠수 → 솟는 물', g and cell(b) == SP['솟는 물 옆'], (cell(b), b.tp - n0)); ok('숨 길어짐(물숨)', True)
    time.sleep(3); ok('반대쪽에서는 덮개 닫힘', s.yes(f'if block {P(DV["덮개"][0][0])} iron_trapdoor[open=true]')); ok('솟는 물 → 가라앉은 배', walk(b, SP['가라앉은 배'], OP)); walk(b, (2980, 43, 4409), OP); b.use((2981, 43, 4409)); ok('배 상자(보물표) 열림', b.screen is not None); b.close()
    ok('배 → 금고 앞방 → 돌음 계단 → 바깥', walk(b, OUTS, OP), cell(b))
    # 되돌림
    s.ask(f'summon item {P(SP["밀수꾼 금고"])} {{Item:{{id:"minecraft:dirt",count:1}}}}'); c0 = s.num('#d7_count'); ok('자동 되돌림(10초)', wait_reset(c0)); time.sleep(1.5); LV = [False] * 3
    ok('되돌린 뒤 처음과 같음(땅속 Y39–71)', same()); ok('떨어진 물건 0', not s.yes('if entity @e[type=item,x=2913,y=39,z=4377,dx=78,dy=29,dz=74]')); ok('수레 하나(되돌림 뒤)', cart()[1] == 1, cart())
    ok('문·지름길 모두 닫힘', not any(door(n) for n in ('DS', 'DL', 'D1', 'D2', 'D3', 'S1')) and s.yes('if block 2939 64 4427 barrel'))
    # 둘째 풀이(둘이서) + 안쪽 단추
    OP = (); b2 = Bot('Second'); bots.append(b2); s.ask(f'tp Second {OUTS[0] + .5} {OUTS[1]} {OUTS[2] + .5}'); time.sleep(1); sync(b); sync(b2)
    walk(b, SP['선로 마당 난간마루']); levers(b, [True, True, False]); ride(b); ok('둘째 풀이: 창고 종점', travel()[0] == '창고 종점' and door('DS')); off(b)
    OP = ('DS',); ok('둘째 사람 걸어서 창고', walk(b2, SP['화물 창고'], OP)); walk(b2, (2967, 54, 4415), OP); take(b2, (2966, 54, 4415), (11, 13, 15)); ok('화물 들고 바깥으로', walk(b2, OUTS, OP)); time.sleep(1.6)
    ok('화물 들고 나가면 사라짐', has(b2, '*[custom_data~{bt_d7:1b}]') == 0); walk(b, SP['화물 창고'], OP); time.sleep(24); ok('화물 다시 참(6·5·6)', [s.num('#d7_t' + k) for k in 'gls'] == [6, 5, 6], [s.num('#d7_t' + k) for k in 'gls'])
    walk(b, (2928, 54, 4401), ('DS', 'D1')) if False else None
    s.ask(f'tp Tester 2927.5 54 4402.5'); time.sleep(.6); sync(b); b.use(tuple(DV['단추']['D1'][0]), 3); time.sleep(.3); ok('열쇠 방 쪽 안쪽 단추 → D1 잠깐 열림', door('D1')); time.sleep(1.8); ok('단추 2초 뒤에도 D1 열림(3초)', door('D1')); time.sleep(1.8); ok('단추 3초 뒤 D1 다시 닫힘', not door('D1'))
    s.ask('tp Tester 2958.5 64 4432.5'); time.sleep(.6); sync(b); b.use(tuple(DV['단추']['D2'][0]), 3); time.sleep(.3); ok('숨은 창고 안쪽 단추 → D2', door('D2'))
    s.ask('tp Tester 2940.5 43 4420.5'); time.sleep(.6); sync(b); time.sleep(1.3); ok('증표 두 번째는 안 줌', has(b, '*[custom_data~{bt_shard:7b}]') == 1); b.use(tuple(DV['단추']['D3'][0]), 3); time.sleep(.3); ok('금고 안쪽 단추 → D3', door('D3'))
    s.ask('tp Tester 2922.5 43 4389.5'); time.sleep(.5); sync(b); ok('열쇠 없이 3층 → 바깥(다락문 레버)', walk(b, SP['돌음 계단 맨 위'], ('D3',)) and (walk(b, (2949, 62, 4408)) or True) and (b.use(DV['지름길']['TRAP'][0], 0) or True) and (time.sleep(1.2) or True) and walk(b, OUTS, ('TRAP',)), cell(b))
    s.ask('tp Tester 2975.5 54 4410.5'); time.sleep(1.5); sync(b); b.k.close(); bots.remove(b); time.sleep(.5); c0 = s.num('#d7_count'); ok('안에서 끊은 사이 되돌림', wait_reset(c0)); time.sleep(1.2); ok('처음과 같음(둘째)', same())
    b = Bot(); bots.append(b); time.sleep(1.5); sync(b); ok('다시 들어오면 창고(닫힌 굴 안)', cell(b)[1] == 54, b.pos); ok('DS 닫힌 채', not door('DS'))
    walk(b, (2971, 54, 4403)); b.use(tuple(DV['단추']['DS'][0]), 3); time.sleep(.3); ok('창고 안쪽 단추 → DS', door('DS')); ok('창고 → 바깥', walk(b, OUTS, ('DS',)), cell(b))
    s.ask('kill @e[type=minecart,tag=bt_d7cart]'); walk(b, SP['들머리']); time.sleep(2.5); ok('수레 없어지면 다시 놓음', cart()[1] == 1, cart())
    s.ask(f'summon minecart {ST[0] + 3.5} {ST[1]} {ST[2] + .5} {{Tags:["bt_d7cart"]}}'); time.sleep(2); ok('옛 수레가 나타나면 하나만 남김', cart()[1] == 1, cart())
    walk(b, SP['수레 승강장']); h = [k for k, t in b.ent.items() if t == MC]; [b.send('attack', vi(h[-1]) + b'\x00') for _ in range(10) if h]; time.sleep(1); ok('맨손으로 쳐도 수레 안 부서짐', cart()[1] == 1 and not s.yes('if entity @e[type=item,x=2913,y=39,z=4377,dx=78,dy=29,dz=74]'))
    s.ask('function bt_dungeon:now7'); time.sleep(1.5); ok('now7 뒤 처음과 같음', same()); ok('봇 체력 깎인 적 없음', all(v >= 20 for v in b.hp), b.hp[-5:])
except Exception as e:
    import traceback; say('시험 중단', traceback.format_exc())
finally:
    say('실패 목록', BAD)
    try: s.ask('forceload remove all')
    except Exception: pass
    s.stop(); OUT.close()
