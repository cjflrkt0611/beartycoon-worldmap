r"""던전새 5호 서버 시험(26.2 바닐라 복사본, 127.0.0.1:25635, -Xmx1024M). 봇(봇.py)이 모험 모드로 걷고 웅크리고 뛰고 단추·독서대·레버를 쓴다.
python -I -X utf8 시험새5.py → 결과 시험새5_결과.json, 서버 기록 서버\out.log. 끝에 자기가 띄운 서버를 stop 으로 끈다."""
import subprocess, time, os, sys, json, re, math, io, contextlib, traceback, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; SRV = HERE / '서버'; sys.path.insert(0, str(HERE)); import 봇
with contextlib.redirect_stdout(io.StringIO()): import importlib; DZ = importlib.import_module('설계5')
DV = json.load(open(HERE / '던전새5_장치.json', encoding='utf8'))
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
LOG = SRV / 'out.log'; RES = []; NQ = [0]
p = subprocess.Popen([J, '-Xmx1024M', '-Dfile.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-cp', (SRV / 'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'], cwd=SRV, stdin=subprocess.PIPE, stdout=open(LOG, 'w', encoding='utf8'), stderr=subprocess.STDOUT)
(SRV / 'pid.txt').write_text(str(p.pid))
def text(): return LOG.read_text(encoding='utf8', errors='replace')
def cmd(c): p.stdin.write((c + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.03)
def q(c, wait=2.0):
    NQ[0] += 1; t = f'Q{NQ[0]}'; cmd(f'execute if {c} run say {t}=1'); cmd(f'execute unless {c} run say {t}=0'); t0 = time.time()
    while time.time() - t0 < wait:
        m = re.search(rf'\b{t}=(\d)', text())
        if m: return m.group(1) == '1'
        time.sleep(0.05)
    return None
def val(c, pat=r'has (-?\d+) \[', wait=2.0):
    n = len(text()); cmd(c); t0 = time.time()
    while time.time() - t0 < wait:
        m = re.search(pat, text()[n:])
        if m: return m.group(1)
        time.sleep(0.05)
def score(n): v = val(f'scoreboard players get {n} bt_dg'); return int(v) if v is not None else None
def R(name, ok, **k): RES.append(dict(시험=name, 결과='✓' if ok else '✗', **k)); print(('✓ ' if ok else '✗ ') + name, k if k else '', flush=True)
DOOR = {d['번호']: d for d in DV['문']}
def door(n): dd = DOOR[n]; return q(f"block {dd['x']} {dd['y']} {dd['z']} minecraft:iron_door[open=true]")
def bulb(k): return q(f'block {" ".join(map(str, DV["등"][k]))} minecraft:waxed_copper_bulb[lit=true]')
def trap(k): return q(f'block {" ".join(map(str, DV["다락문"][k]["다락문"]))} minecraft:iron_trapdoor[open=true]')
while 'Done (' not in text():
    if p.poll() is not None: sys.exit('서버 시작 실패')
    time.sleep(1)
E0 = [l for l in text().splitlines() if re.search(r'ERROR|Failed to load|Unknown function|Incorrect|Expected', l) and 'beartycoon:' not in l]
R('시작 로그 오류 0(베어타이쿤 바이옴 없음 줄 빼고)', not E0, 오류=E0[:6])
SP = DZ.SP
HALLG = lambda c: c[1] == 63 and DZ.flc(c[0], c[2]) not in (None, 'A')
CANDLE = {p for p, v in DZ.D.items() if 'candle' in v or 'amethyst_cluster' in v}   # 봇은 촛불 위로 0.375 올라서는 걸 못 함(사람은 됨) → 봇 길에서만 뺌
def route(a, b, doors=(), traps=()):
    w = DZ.W(doors, traps); prev = {a: None}; dq = collections.deque([a])
    while dq:
        c = dq.popleft()
        if c == b: break
        for n, f in w.nbrs(c):
            if n not in prev and not HALLG(n) and n[1] < 92 and n not in CANDLE and (c[1] - n[1] <= 1 or 'water' in DZ.D.get(n, '') or 'water' in DZ.D.get((n[0], n[1] - 1, n[2]), '')): prev[n] = c; dq.append(n)   # 봇 길: 물 아닌 곳으로 2칸 넘게 떨어지지 않음
    assert b in prev, ('길 없음', a, b); out = []; c = b
    while c: out.append(c); c = prev[c]
    return out[::-1]
def walk(bot, a, b, **k):
    for (x, y, z) in route(a, b, **k)[1:]:
        if not bot.go(x + 0.5, z + 0.5, y=y): print('   걷다 멈춤', (x, y, z), bot.pos, bot.bar[-1:], flush=True); return False
    return True
def here(bot): return (math.floor(bot.pos[0]), round(bot.pos[1]), math.floor(bot.pos[2]))
def place(bot, x, y, z, yaw=0): cmd(f'tp {bot.name} {x} {y} {z} {yaw} 0'); time.sleep(0.6); bot.pos = [x, y, z]
BX = DV['상자']
SL = [(a, min(a + 5, BX['y1'])) for a in range(BX['y0'], BX['y1'] + 1, 6)]
def snap():
    for a, b in SL: cmd(f"clone {BX['x0']} {a} {BX['z0']} {BX['x1']} {b} {BX['z1']} {BX['x0']} {a - 100} {BX['z0']} strict")
    time.sleep(1.5)
def same(tag):
    r = {f'Y{a}-{b}': q(f"blocks {BX['x0']} {a} {BX['z0']} {BX['x1']} {b} {BX['z1']} {BX['x0']} {a - 100} {BX['z0']} all") for a, b in SL}
    R(f'{tag}: 처음과 같음(블록·블록 엔티티, 굴 상자 전체)', all(r.values()), 층=r); return r
try:
    cmd('scoreboard players set #reset_sec bt_dg 10'); cmd('gamerule send_command_feedback true')
    R('#d5_built 1·#d5_new 0·#d5_ver 2 시작값', score('#d5_built') == 1 and score('#d5_new') == 0 and score('#d5_ver') == 2)
    bot = 봇.Bot('Tester', 776); time.sleep(1); cmd('gamemode adventure Tester'); cmd('tag Tester add bt_dg_log'); cmd('effect give Tester minecraft:resistance infinite 4 true')
    place(bot, 2911.5, 86, 1297.5, 180); time.sleep(3)
    FC = [c for c in json.load(open(HERE / '던전새5_칸.json', encoding='utf8'))['상자']]
    R('첫 채우기 저절로(#d5_new 1, 책 셋·상자 셋)', score('#d5_new') == 1 and all(q(f'block {" ".join(map(str, p_))} minecraft:lectern[has_book=true]') for p_ in DV['독서대'].values())
      and all(q(f"items block {c['x']} {c['y']} {c['z']} container.* {c['Items'][0][1]}") if 'Items' in c else q(f"data block {c['x']} {c['y']} {c['z']} LootTable") for c in FC))
    snap()
    bot.pos = [2911.5, 86, 1298.5]
    R('입구 → 들머리 걸어감(문 모두 닫힘)', walk(bot, (2911, 86, 1298), SP['들머리']))
    R('들머리 → 수정 틈(서쪽, 홀 안 지남)', walk(bot, SP['들머리'], SP['수정 틈']))
    R('수정 틈: 숨은 길 다락문 닫힘(위에서 못 내려감)', trap('숨은길') is False)
    R('수정 틈 → 홀 들머리', walk(bot, SP['수정 틈'], SP['①홀 들머리']))
    R('문1·문2·문3·문4 닫힘', not any(door(n) for n in (1, 2, 3, 4)))
    # ---------------- ① 메아리 홀(옛 판과 같은 격자, Y63)
    def cell(c, r): return (2890 + c + 0.5, 1319 + r + 0.5)
    ST_ = (2888.5, 1325.5)
    def back(): return math.hypot(bot.pos[0] - ST_[0], bot.pos[2] - ST_[1]) < 0.6
    bot.go(2889.5, 1324.5); ok = bot.go(*cell(0, 5)); R('양털에 걸음 → 조용', ok and not back())
    ok = bot.go(*cell(2, 7)) if bot.go(*cell(1, 6)) and bot.go(*cell(1, 7)) else True; time.sleep(0.3); R('스컬크로 걸어 나감 → 들킴, 홀 들머리로', (not ok) and back())
    bot.go(2889.5, 1324.5); bot.go(*cell(0, 5)); ok = bot.jump(*cell(4, 5)); R('스컬크 두 칸을 뛰어넘어 양털 → 조용', ok and not back())
    ok = bot.go(*cell(6, 5)); time.sleep(0.3); R('웅크리지 않고 돌 → 들킴', (not ok) and back())
    def to_north(bot):
        bot.crouch(False); bot.go(2889.5, 1324.5); bot.go(*cell(0, 5)); bot.jump(*cell(4, 5)); bot.crouch(True); bot.go(*cell(5, 5))
        return all(bot.go(*cell(c, r)) for c, r in ((6, 5), (7, 5), (7, 2), (8, 2), (8, 1), (9, 1), (9, 0)))
    SOUTH = ((10, 0), (10, 1), (11, 1), (11, 2), (12, 2), (12, 3), (13, 3), (13, 5), (14, 5), (14, 6), (13, 7), (13, 9), (12, 9), (12, 10), (11, 10), (11, 11), (10, 11), (10, 12))
    ok = to_north(bot); bot.crouch(False); bot.use(tuple(DV['단추']['e1']), 'south'); time.sleep(0.3); R('웅크려 돌길 → 북쪽 단추 → 등1', ok and bulb('e1') and not bulb('e2'))
    bot.crouch(True)
    for c, r in SOUTH:
        if not bot.go(*cell(c, r)): ok = False; break
    bot.crouch(False); bot.use(tuple(DV['단추']['e2']), 'north'); time.sleep(0.4)
    R('남쪽 단추 → 등 둘 → 문1(윗테)·문2(가락 방) 열림, 문2 위 표시 등', ok and bulb('e1') and bulb('e2') and door(1) and door(2) and bulb('d2'))
    bot.crouch(True); ok = all(bot.go(*cell(c, r)) for c, r in ((10, 11), (11, 11), (11, 10), (12, 10), (12, 9), (13, 9), (13, 7), (14, 6))); ok = ok and bot.go(*cell(15, 6)); bot.crouch(False); ok = ok and bot.jump(*cell(16, 4))
    bot.go(*cell(17, 4)); ok = ok and bot.jump(2910.5, 1324.5); ok = ok and bot.go(2911.5, 1325.5); R('양털로 건너 홀 동쪽 끝까지 조용히', ok and not back())
    # ---------------- ② 전구
    bot.pos = [2911.5, 63, 1325.5]; place(bot, 2911.5, 63, 1325.5, -90)
    R('홀 동쪽 끝 → 전구 방 단추판 앞', walk(bot, SP['①홀 동쪽 끝'], SP['②단추판 앞'], doors=(1, 2)))
    R('전구 방: 굴뚝 다락문 닫힘', trap('굴뚝') is False)
    B = DV['단추']
    def press(k): bot.use(tuple(B[k]), 'south' if k != 'br' else 'west'); time.sleep(1.15)
    st0 = [bulb(f'b{i}') for i in range(9)]; R('처음 켜진 전구 = 설계', st0 == [bool(v) for v in DV['전구처음']])
    press('b4'); s1 = [bulb(f'b{i}') for i in range(9)]; R('가운데 단추 → 다섯 뒤집힘', [a != b for a, b in zip(st0, s1)] == [i in (1, 3, 4, 5, 7) for i in range(9)])
    bot.go(2928.0, 1320.5); press('br'); R('처음 모양으로 단추', [bulb(f'b{i}') for i in range(9)] == st0)
    bot.go(2926.5, 1319.5)
    for i in (0, 2, 4, 5): press(f'b{i}')
    R('넷만 → 문3 닫힘', door(3) is False); press('b7'); R('풀이 1·3·5·6·8 → 아홉 다 켜짐, 문3(별 서고) 열림·표시 등', all(bulb(f'b{i}') for i in range(9)) and door(3) and bulb('d3'))
    # ---------------- 2층으로: 사다리 → 동쪽 선반 방 → 서고
    bot.pos = [2926.5, 63, 1319.5]
    R('전구 방 → 사다리 → 동쪽 선반 방(2층)', walk(bot, (2926, 63, 1319), SP['동쪽 선반 방'], doors=(1, 2, 3)))
    R('동쪽 선반 방 → 서고 문 → 서고', walk(bot, SP['동쪽 선반 방'], SP['③주황 책 앞'], doors=(1, 2, 3)))
    def openbook(k):
        x, y, z = DV['독서대'][k]; bot.go(x + 0.5, z - 0.5); bot.menu = None; bot.use((x, y, z), 'up'); t0 = time.time()
        while bot.menu is None and time.time() - t0 < 2: time.sleep(0.05)
        return bot.menu is not None
    def page(k): return int(val(f'data get block {" ".join(map(str, DV["독서대"][k]))} Page', r'has the following block data: (\d+)') or -1)
    A = DV['쪽답']
    R('독서대 → 책 화면(모험)', openbook('orange')); bot.click(3); time.sleep(0.4); R('모험 모드 책 꺼내기 막힘', q(f'block {" ".join(map(str, DV["독서대"]["orange"]))} minecraft:lectern[has_book=true]'))
    for _ in range(A['orange']): bot.click(2)
    bot.close(); time.sleep(1.3); R('주황만 맞음 → 별자리 봉인 아직', page('orange') == A['orange'] and bulb('seal3') is False)
    def setp(k, extra=0):
        openbook(k)
        for _ in range(A[k] + extra): bot.click(2)
        bot.close()
    setp('cyan'); setp('purple', 1); time.sleep(1.4); R('보라 한 쪽 틀림 → 봉인 아직', bulb('seal3') is False)
    openbook('purple'); bot.click(1); bot.close(); time.sleep(1.5); R('세 권 모두 맞음 → 별자리 봉인 등, 문4는 아직 닫힘', bulb('seal3') and door(4) is False, 쪽=[page(k) for k in A])
    # ---------------- 다리 건너 가락 방
    bot.pos = [bot.pos[0], 51, bot.pos[2]]
    R('서고 → 동쪽 선반 → 자수정 다리 → 서쪽 선반 → 가락 방(문2)', walk(bot, here(bot), SP['④가락 방 들머리'], doors=(1, 2, 3)))
    STN, BN = DV['소리블록'], DV['단추']
    def hit(lv):
        x, y, z = BN[f'n{lv}']; f = {(0, 1): 'north', (0, -1): 'south', (-1, 0): 'west', (1, 0): 'east'}
        sx, _, sz = STN[str(lv)]; face = f.get((x - sx, z - sz), 'north')
        bot.go(x + 0.5 + (x - sx) * 1.0, z + 0.5 + (z - sz) * 1.0); bot.use((x, y, z), face); time.sleep(1.1)
    sc = DV['가락']; hit(sc[0]); hit(sc[1]); R('첫 두 소리 → 등 둘', bulb('m0') and bulb('m1') and not bulb('m2'))
    hit(sc[3]); R('셋째 틀림 → 다 꺼짐', not any(bulb(f'm{i}') for i in range(3)))
    for lv in sc: hit(lv)
    R('일곱 소리 → 가락 봉인 등, 두 봉인 → 문4 열림', bulb('seal4') and door(4))
    # ---------------- 다리 구멍으로 떨어짐 → 심장 → 묘실
    bot.pos = [bot.pos[0], 51, bot.pos[2]]
    R('가락 방 → 다리 가운데', walk(bot, here(bot), SP['자수정 다리 가운데'], doors=(1, 2, 3, 4)))
    bot.go(2907.5, 1347.5); t0 = bot.tele; y = 51.0; eff = False
    while y > 38.05:
        y = max(38.0, y - 0.4); bot.pos[1] = y; bot.move(False); bot.tick()
        if 44 < y < 46 and not eff: eff = bool(q('entity Tester[nbt={active_effects:[{id:"minecraft:slow_falling"}]}]'))
    bot.move(True); time.sleep(0.5)
    R('다리 구멍 → 떨어지는 동안 천천히 떨어짐 받음, 샘(물)에 내려앉음', eff and q('block 2907 38 1347 minecraft:water'), 위치=bot.pos)
    R('심장 → 묘실 문 → 별똥 묘실', walk(bot, (2907, 38, 1347), SP['별똥 묘실'], doors=(1, 2, 3, 4))); time.sleep(1.6)
    R('묘실에 들어서면 증표 하나(bt_shard5=1, custom_data bt_shard:5b, 이름 증표)', val('scoreboard players get Tester bt_shard5') == '1' and q('items entity Tester container.* minecraft:echo_shard[minecraft:custom_data~{bt_shard:5b},minecraft:item_name="별똥 샘 밑 굴의 증표"]'))
    walk(bot, SP['별똥 묘실'], SP['보물 상자 앞'], doors=(1, 2, 3, 4)); walk(bot, SP['보물 상자 앞'], SP['별똥 묘실'], doors=(1, 2, 3, 4)); time.sleep(1.6)
    R('묘실을 다시 지나도 증표는 하나', val('clear Tester minecraft:echo_shard 0', r'Found (\d+) matching') == '1')
    # ---------------- 지름길 셋: 밑에서 레버 → 다락문
    def climb(k, top_exit):
        t = DV['다락문'][k]; lx, ly, lz = t['다락문']; ok = walk(bot, here(bot), tuple(t['사다리밑']), doors=(1, 2, 3, 4), traps=())
        for yy in range(40, ly): bot.pos[1] = yy; bot.move(); bot.tick(); bot.tick()
        bot.use(tuple(t['레버']), 'down'); time.sleep(0.5); o = trap(k)
        bot.pos[1] = ly; bot.move(); bot.tick(); bot.pos[1] = ly + 1; bot.move(); bot.tick(); ok2 = bot.go(top_exit[0] + 0.5, top_exit[2] + 0.5)
        return ok, o, ok2 and abs(bot.pos[1] - (ly + 1)) < 0.01
    r = climb('별빛', (2911, 63, 1359)); R('묘실 → 별빛 사다리 꼭대기 레버 → 다락문 열림 → 구덩이 윗테로', all(r), 단계=r)
    R('다락문은 열린 채(레버 켜짐)', trap('별빛'))
    R('윗테 → 밧줄 사다리 → 다리 → 구멍 → 심장(다시)', walk(bot, here(bot), SP['별똥 심장'], doors=(1, 2, 3, 4), traps=('별빛',)))
    r = climb('굴뚝', (2917, 63, 1327)); R('심장 → 메아리 밑굴 → 굴뚝 레버 → 전구 방으로', all(r), 단계=r)
    R('전구 방 → 사다리 → 다리 → 구멍 → 심장 → 수정 정원', walk(bot, here(bot), SP['수정 정원'], doors=(1, 2, 3, 4), traps=('별빛', '굴뚝')))
    R('수정 정원 상자', q(f"items block 2883 39 1331 container.* minecraft:amethyst_shard"))
    r = climb('숨은길', (2874, 63, 1326)); R('수정 정원 → 숨은 길 레버 → 수정 틈으로', all(r), 단계=r)
    # ---------------- 밖으로: 수정 틈 → 들머리 → 입구
    cmd('scoreboard players set #reset_sec bt_dg 20')
    R('수정 틈 → 바깥 걸어 나감', walk(bot, here(bot), SP['입구 앞(바깥)'], doors=(1, 2, 3, 4), traps=('별빛', '굴뚝', '숨은길')))
    # ---------------- 자동 되돌림
    cmd('summon minecraft:item 2906.5 52 1347.5 {Item:{id:"minecraft:dirt",count:1}}'); cmd('setblock 2911 39 1367 minecraft:candle[candles=4,lit=false]')
    place(bot, 2906.5, 90, 1347.5); C0 = score('#d5_count')   # 굴 바로 위 땅 위(Y90, 되돌림 상자 Y≤71 밖) — 청크 25개가 불러와진 채 비어 있음; time.sleep(4); R('비고 4초: 아직 안 되돌림', door(1) and score('#d5_count') == C0)
    time.sleep(18); R('비고 22초: 저절로 되돌림 1번(문 넷·다락문 셋 닫힘)', score('#d5_count') == C0 + 1 and not any(door(n) for n in (1, 2, 3, 4)) and not any(trap(k) for k in ('별빛', '굴뚝', '숨은길')))
    R('되돌림 뒤 상자·책·촛불·떨어진 물건·봉인 등', all(q(f"items block {c['x']} {c['y']} {c['z']} container.* {c['Items'][0][1]}") if 'Items' in c else q(f"data block {c['x']} {c['y']} {c['z']} LootTable") for c in FC)
      and page('orange') == 0 and q('block 2911 39 1367 minecraft:candle[lit=true]') and not q(f"entity @e[type=item,x={BX['x0']},y={BX['y0']},z={BX['z0']},dx=80,dy=40,dz=70]") and not bulb('seal3') and not bulb('seal4'))
    same('자동 되돌림 뒤')
    # ---------------- 두 번째 풀이(②를 다른 차례로) + 안쪽 단추
    cmd('scoreboard players set #reset_sec bt_dg 10'); place(bot, 2926.5, 63, 1319.5)
    for i in (7, 5, 0, 4, 2): bot.use(tuple(B[f'b{i}']), 'south'); time.sleep(1.15)
    R('두 번째: 다른 차례 8·6·1·5·3 → 문3', door(3))
    place(bot, 2926.5, 51, 1362.5, 90); time.sleep(0.5); cmd('function bt_dungeon:now5'); time.sleep(1)
    R('now5: 서고 안에 있는데 문3 닫힘', door(3) is False)
    dd = DOOR[3]; bot.pos = [2926.5, 51, 1362.5]; walk(bot, (2926, 51, 1362), (2933, 51, 1362)); bot.use(tuple(dd['안단추']), 'west'); time.sleep(0.15); ok = bot.go(2934.5, 1362.5, speed=0.28) and bot.go(2935.5, 1362.5, speed=0.28)
    R('서고 안쪽 단추 → 문3 잠깐 열림 → 서고 길로 나옴', ok and abs(bot.pos[0] - 2935.5) < 0.1); time.sleep(1.6); R('단추가 떨어지면 문3 다시 닫힘', door(3) is False)
    place(bot, 2902.5, 39, 1369.5); time.sleep(0.5); dd = DOOR[4]; walk(bot, (2902, 39, 1369), (2903, 39, 1361)); bot.use(tuple(dd['안단추']), 'south'); time.sleep(0.15)
    ok = bot.go(2903.5, 1361.5, speed=0.28) and bot.go(2903.5, 1359.5, speed=0.28); R('묘실 안쪽 단추 → 문4 열려 심장으로 나옴(봉인 없이)', ok)
    walk(bot, here(bot), SP['구덩이 윗테 북'], doors=(), traps=('별빛', '굴뚝', '숨은길')) if False else None
    place(bot, 2911.5, 63, 1334.5); dd = DOOR[1]; bot.use(tuple(dd['안단추']), 'south'); time.sleep(0.15); ok = bot.go(2911.5, 1332.5, speed=0.28) and bot.go(2911.5, 1331.5, speed=0.28)
    R('윗테 쪽 안쪽 단추 → 문1 열려 메아리 홀 동쪽 끝으로', ok)
    ok = bot.go(2909.5, 1325.5); time.sleep(0.4); R('홀을 거꾸로 걷다 들키면 홀 들머리(나가는 쪽)로', back())
    cmd('scoreboard players set #d5_s4 bt_dg 0'); cmd('function bt_dungeon:now5'); time.sleep(1.5); same('now5 뒤')
except Exception:
    R('시험 도중 예외', False, 예외=traceback.format_exc()[-1500:])
finally:
    try: cmd('stop'); p.wait(60)
    except Exception: p.kill()
    E1 = [l for l in text().splitlines() if re.search(r'ERROR|WARN.*bt_dungeon|Unknown function|Incorrect', l) and 'beartycoon:' not in l]
    json.dump(dict(결과=RES, 로그_오류줄=E1[:30], 서버종료=p.returncode), open(HERE / '시험새5_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('통과', sum(r['결과'] == '✓' for r in RES), '/', len(RES), '서버 종료 코드', p.returncode)
