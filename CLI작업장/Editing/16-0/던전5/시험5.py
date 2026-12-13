r"""던전5 서버 시험(26.2 바닐라 복사본, 127.0.0.1:25622, -Xmx1536M). 봇(봇.py)이 모험 모드로 걷고 웅크리고 뛰고 단추·독서대를 누른다.
python -I -X utf8 시험5.py  → 결과 시험5_결과.json, 서버 기록 서버\out.log. 끝에 자기가 띄운 서버를 stop 으로 끈다."""
import subprocess, time, os, sys, json, re, math, io, contextlib, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent; SRV = HERE / '서버'; sys.path.insert(0, str(HERE)); import 봇
with contextlib.redirect_stdout(io.StringIO()): import importlib; DZ = importlib.import_module('던전5_설계')     # 걷기 모델·좌표
DV = json.load(open(HERE / '던전5_장치.json', encoding='utf8'))
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
LOG = SRV / 'out.log'; RES = []; NQ = [0]
p = subprocess.Popen([J, '-Xmx1536M', '-Dfile.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-cp', (SRV / 'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'], cwd=SRV, stdin=subprocess.PIPE, stdout=open(LOG, 'w', encoding='utf8'), stderr=subprocess.STDOUT)
(SRV / 'pid.txt').write_text(str(p.pid))
def text(): return LOG.read_text(encoding='utf8', errors='replace')
def cmd(c): p.stdin.write((c + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.03)
def q(c, wait=1.5):                                     # 조건 참/거짓
    NQ[0] += 1; t = f'Q{NQ[0]}'; cmd(f'execute if {c} run say {t}=1'); cmd(f'execute unless {c} run say {t}=0'); t0 = time.time()
    while time.time() - t0 < wait:
        m = re.search(rf'\b{t}=(\d)', text())
        if m: return m.group(1) == '1'
        time.sleep(0.05)
    return None
def val(c, pat=r'has (-?\d+) \[', wait=1.5):
    n = len(text()); cmd(c); t0 = time.time()
    while time.time() - t0 < wait:
        m = re.search(pat, text()[n:])
        if m: return m.group(1)
        time.sleep(0.05)
def score(n): v = val(f'scoreboard players get {n} bt_dg'); return int(v) if v is not None else None
def R(name, ok, **k): RES.append(dict(시험=name, 결과='✓' if ok else '✗', **k)); print(('✓ ' if ok else '✗ ') + name, k if k else '', flush=True)
def door(n): dd = [d for d in DV['문'] if d['번호'] == n][0]; return q(f"block {dd['x']} {dd['y']} {dd['z']} minecraft:iron_door[open=true]")
def bulb(k): return q(f'block {" ".join(map(str, DV["등"][k]))} minecraft:waxed_copper_bulb[lit=true]')
while 'Done (' not in text():
    if p.poll() is not None: sys.exit('서버 시작 실패')
    time.sleep(1)
E0 = [l for l in text().splitlines() if re.search(r'ERROR|Failed to load|Unknown|Incorrect|Expected', l)]
R('시작 로그 오류 0', not E0, 오류=E0[:6])
SP = DZ.SP; Wm = DZ.W
def route(a, b, doors=(1, 2, 3, 4), trap=0):           # 걷기 모델(문 상태)로 칸 길 찾기 → 지나는 칸 목록
    w = Wm(doors, trap); import collections
    prev = {a: None}; dq = collections.deque([a])
    while dq:
        c = dq.popleft()
        if c == b: break
        x, y, z = c
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                n = (x + dx, y + dy, z + dz)
                if dy == 1 and not w.free((x, y + 2, z)): continue
                if w.stand(n) and all(w.free((n[0], yy, n[2])) for yy in range(n[1], y + 2)):
                    if n not in prev and (n[1] != 65 or DZ.fl(n[0], n[2]) in (None, 'A')): prev[n] = c; dq.append(n)     # 홀 격자 칸은 길 찾기에서 뺌(따로 걸음)
                    break
        for dy in (1, -1):
            n = (x, y + dy, z)
            if (w.lad((x, y, z)) or w.lad((x, y - 1, z))) and w.free(n) and w.free((x, y + dy + 1, z)) and n not in prev: prev[n] = c; dq.append(n)
    assert b in prev, ('길 없음', a, b); out = []; c = b
    while c: out.append(c); c = prev[c]
    return out[::-1]
def walk(bot, a, b, **k):
    for (x, y, z) in route(a, b, **k)[1:]:
        if not bot.go(x + 0.5, z + 0.5, y=y): print('   걷다 멈춤', (x, y, z), bot.pos, bot.bar[-1:], flush=True); return False
    return True
def place(bot, x, y, z, yaw=0): cmd(f'tp {bot.name} {x} {y} {z} {yaw} 0'); time.sleep(0.6)
try:
    cmd('scoreboard players set #reset_sec bt_dg 10'); cmd('gamerule send_command_feedback true')
    R('#d5_built·#d5_new 시작값', score('#d5_built') == 1 and score('#d5_new') == 0)
    bot = 봇.Bot('Tester', 776); time.sleep(1); cmd('gamemode adventure Tester'); cmd('tag Tester add bt_dg_log')
    # ---------------- 들어가기: 입구 앞에서 걸어 들머리까지(첫 채우기는 청크가 불러와지면 저절로)
    place(bot, 2911.5, 86, 1297.5, 180); time.sleep(3)
    R('첫 채우기 저절로(#d5_new 1, 책·상자 있음)', score('#d5_new') == 1 and q('block 2904 55 1334 minecraft:lectern[has_book=true]') and q('items block 2916 46 1314 container.* minecraft:gold_ingot') and q('data block 2916 46 1316 LootTable'))
    cmd('clone 2885 45 1295 2929 59 1341 2885 -60 1295 strict'); cmd('clone 2885 60 1295 2929 74 1341 2885 -45 1295 strict'); cmd('clone 2885 75 1295 2929 89 1341 2885 -30 1295 strict'); time.sleep(1)
    def same(tag):
        r = {f'Y{a}-{a + 14}': q(f'blocks 2885 {a} 1295 2929 {a + 14} 1341 2885 {a - 105} 1295 all') for a in (45, 60)}; R(f'{tag}: 처음과 같음(블록·블록 엔티티)', all(r.values()), 층=r); return r
    bot.pos = [2911.5, 86, 1298.5]
    R('입구 → 들머리 걸어감(문 모두 닫힘)', walk(bot, (2911, 86, 1298), SP['들머리'], doors=()))
    R('들머리 → 홀 들머리 걸어감', walk(bot, SP['들머리'], SP['①홀 들머리'], doors=()))
    R('문1 닫힘', door(1) is False)
    # ---------------- ① 메아리 홀
    def cell(c, r): return (2890 + c + 0.5, 1319 + r + 0.5)
    ST = (2888.5, 1325.5)
    def back(): return math.hypot(bot.pos[0] - ST[0], bot.pos[2] - ST[1]) < 0.6
    bot.go(2889.5, 1324.5); ok = bot.go(*cell(0, 5)); R('양털에 걸음(웅크리지 않음) → 조용', ok and not back())
    ok = bot.go(*cell(1, 6)) and bot.go(*cell(1, 7)); time.sleep(0.3); R('양털 위를 걸어 다님 → 조용', ok)
    ok = bot.go(*cell(2, 7)); time.sleep(0.3); R('스컬크로 걸어 나감 → 들킴, 홀 들머리로', (not ok) and back(), 막대=bot.bar[-1:] )
    bot.go(2889.5, 1324.5); bot.go(*cell(0, 5)); ok = bot.jump(*cell(4, 5)); R('스컬크 두 칸을 뛰어넘어 양털에 내림 → 조용', ok and not back())
    ok = bot.go(*cell(6, 5)); time.sleep(0.3); R('웅크리지 않고 돌을 밟음 → 들킴', (not ok) and back())
    bot.go(2889.5, 1324.5); bot.go(*cell(0, 5)); bot.jump(*cell(4, 5)); bot.crouch(True); bot.go(*cell(5, 5))
    ok = bot.go(*cell(6, 5)) and bot.go(*cell(7, 5)) and bot.go(*cell(7, 2)) and bot.go(*cell(8, 2)) and bot.go(*cell(8, 1)) and bot.go(*cell(9, 1)) and bot.go(*cell(9, 0)); R('웅크려 돌길 → 조용, 북쪽 단추 앞', ok and not back())
    bot.use(tuple(DV['단추']['e1']), 'south'); time.sleep(0.4); R('북쪽 단추 → 등1 켜짐', bulb('e1') and not bulb('e2'))
    ok = bot.go(*cell(9, 1)) and bot.go(*cell(8, 1)); bot.crouch(False); ok2 = bot.go(*cell(8, 2)); time.sleep(0.3); R('돌에서 웅크림을 풂 → 들킴, 켠 등1 꺼짐', ok and (not ok2) and back() and bulb('e1') is False)
    def to_north(bot):
        bot.crouch(False); bot.go(2889.5, 1324.5); bot.go(*cell(0, 5)); bot.jump(*cell(4, 5)); bot.crouch(True); bot.go(*cell(5, 5))
        return all(bot.go(*cell(c, r)) for c, r in ((6, 5), (7, 5), (7, 2), (8, 2), (8, 1), (9, 1), (9, 0)))
    ok = to_north(bot); bot.give = 1; bot.crouch(False); bot.use(tuple(DV['단추']['e1']), 'south'); bot.crouch(True)
    for c, r in ((10, 0), (10, 1), (11, 1), (11, 2), (12, 2), (12, 3), (13, 3), (13, 5), (14, 5), (14, 6), (13, 7), (13, 9), (12, 9), (12, 10), (11, 10), (11, 11), (10, 11), (10, 12)):
        if not bot.go(*cell(c, r)): ok = False; print('   들킨 곳', (c, r), bot.pos, bot.bar[-1:], flush=True); break
    bot.use(tuple(DV['단추']['e2']), 'north'); time.sleep(0.4); R('돌길로 남쪽 단추까지 웅크려 감, 등 둘 → 문1 열림', ok and bulb('e1') and bulb('e2') and door(1))
    ok = all(bot.go(*cell(c, r)) for c, r in ((10, 11), (11, 11), (11, 10), (12, 10), (12, 9), (13, 9), (13, 7), (14, 6))); ok = ok and bot.go(*cell(15, 6)); bot.crouch(False); ok = ok and bot.jump(*cell(16, 4))
    bot.go(*cell(17, 4)); ok = ok and bot.jump(2910.5, 1324.5); ok = ok and bot.go(2911.5, 1325.5); R('양털로 건너 문 앞까지 조용히', ok and not back(), 들킴=score('#d5_heard'))
    h0 = score('#d5_heard'); bot.go(2910.5, 1325.5); bot.go(2909.5, 1325.5); time.sleep(0.5); R('풀린 뒤에 들켜도(돌아감) 문1은 열린 채', door(1) and score('#d5_heard') == h0 + 1, 위치=bot.pos)
    # ---------------- ② 전구
    bot.pos = [2911.5, 65, 1325.5]; place(bot, 2911.5, 65, 1325.5, -90)
    R('문1 지나 단추판 앞까지 걸어감', walk(bot, SP['①홀 문 앞'], SP['②단추판 앞'], doors=(1,)))
    B = DV['단추']
    def press(k): bot.use(tuple(B[k]), 'south' if k != 'br' else 'west'); time.sleep(1.15)
    st0 = [bulb(f'b{i}') for i in range(9)]; R('처음 켜진 전구 = 설계', st0 == [bool(v) for v in DV['전구처음']], 지금=st0)
    press('b4'); s1 = [bulb(f'b{i}') for i in range(9)]; R('가운데 단추 → 가운데와 위아래양옆 다섯 뒤집힘', [a != b for a, b in zip(st0, s1)] == [i in (1, 3, 4, 5, 7) for i in range(9)])
    bot.go(2928.0, 1320.5); press('br'); R('처음 모양으로 단추 → 처음 모양', [bulb(f'b{i}') for i in range(9)] == st0)
    bot.go(2926.5, 1319.5)
    for i in (0, 2, 4, 5): press(f'b{i}')
    R('다섯 가운데 넷만 → 문2 닫힘', door(2) is False); press('b7'); R('풀이 1·3·5·6·8 → 전구 아홉 다 켜짐, 문2 열림', all(bulb(f'b{i}') for i in range(9)) and door(2))
    press('b0'); R('풀린 뒤 단추를 눌러도 그대로', all(bulb(f'b{i}') for i in range(9)) and door(2))
    # ---------------- ③ 책
    R('문2 → 서고 걸어감', walk(bot, SP['②단추판 앞'], SP['③주황 책 앞'], doors=(1, 2)))
    def openbook(k):
        x, y, z = DV['독서대'][k]; bot.go(x + 0.5, z - 0.5); bot.menu = None; bot.use((x, y, z), 'up'); t0 = time.time()
        while bot.menu is None and time.time() - t0 < 2: time.sleep(0.05)
        return bot.menu is not None
    def page(k): return int(val(f'data get block {" ".join(map(str, DV["독서대"][k]))} Page', r'has the following block data: (\d+)') or -1)
    R('독서대 오른쪽 클릭 → 책 화면 열림(모험)', openbook('orange'))
    bot.click(3); time.sleep(0.4); R('모험 모드에서 책 꺼내기(버튼 3) 막힘', q('block 2910 55 1334 minecraft:lectern[has_book=true]'))
    for _ in range(3): bot.click(2)
    time.sleep(0.3); R('다음 쪽 셋 → Page 3', page('orange') == 3); bot.click(1); time.sleep(0.2); R('앞 쪽 → Page 2', page('orange') == 2)
    for _ in range(3): bot.click(2)
    bot.close(); time.sleep(1.3); A = DV['쪽답']; R('주황만 맞음 → 문3 닫힘', page('orange') == A['orange'] and door(3) is False)
    def setp(k):
        openbook(k)
        for _ in range(A[k]): bot.click(2)
        bot.close()
    setp('cyan'); openbook('purple')
    for _ in range(A['purple'] + 1): bot.click(2)
    bot.close(); time.sleep(1.4); R('보라만 한 쪽 틀림 → 문3 닫힘', door(3) is False)
    openbook('purple'); bot.click(1); bot.close(); time.sleep(1.5); R('세 권 모두 맞는 쪽 → 문3 열림', door(3), 쪽=[page(k) for k in A])
    # ---------------- ④ 가락
    bot.pos = [bot.pos[0], 55, bot.pos[2]]; R('문3 → 가락 방 걸어감', walk(bot, (int(bot.pos[0]), 55, int(bot.pos[2])), SP['④가락 방 들머리'], doors=(1, 2, 3)))
    STN, BN = DV['소리블록'], DV['단추']
    def hit(lv):
        x, y, z = BN[f'n{lv}']; f = {(0, 1): 'north', (0, -1): 'south', (-1, 0): 'west', (1, 0): 'east'}
        sx, _, sz = STN[str(lv)]; face = f[(x - sx, z - sz)] if (x - sx, z - sz) in f else 'north'
        bot.go(x + 0.5 + (x - sx) * 1.0, z + 0.5 + (z - sz) * 1.0); bot.use((x, y, z), face); time.sleep(1.1)
    sx, sy, sz = STN['3']; bot.go(sx + 0.5, sz + 1.5); bot.use((sx, sy, sz), 'south'); time.sleep(0.2); ch = q(f'block {sx} {sy} {sz} minecraft:note_block[note={DV["음"]["3"]}]')
    R('소리 블록을 오른쪽 클릭(음 바뀜) → 1틱 안에 제 음으로', ch)
    sc = DV['가락']; hit(sc[0]); hit(sc[1]); R('첫 두 소리 맞음 → 등 둘', bulb('m0') and bulb('m1') and not bulb('m2'))
    hit(sc[3]); R('셋째를 틀림 → 등 모두 꺼짐', not any(bulb(f'm{i}') for i in range(3)))
    for lv in sc[:6]: hit(lv)
    R('여섯까지 → 문4 닫힘', door(4) is False and bulb('m5'))
    n0 = text().count('note_block'); hit(sc[6]); R('일곱 소리 → 문4 열림', door(4) and all(bulb(f'm{i}') for i in range(7)))
    # ---------------- 묘실·조각·지름길
    bot.pos = [bot.pos[0], 55, bot.pos[2]]; R('문4 → 별똥 묘실 걸어감', walk(bot, (int(bot.pos[0]), 55, int(bot.pos[2])), SP['별똥 묘실'], doors=(1, 2, 3, 4))); time.sleep(1.5)
    R('묘실에 들어서면 조각 하나(점수 bt_shard5=1, 손에 echo_shard)', val('scoreboard players get Tester bt_shard5') == '1' and q('items entity Tester container.* minecraft:echo_shard[minecraft:custom_data~{bt_shard:5b}]'))
    walk(bot, SP['별똥 묘실'], SP['보물 상자 앞'], doors=(1, 2, 3, 4)); walk(bot, SP['보물 상자 앞'], SP['별똥 묘실'], doors=(1, 2, 3, 4)); time.sleep(1.5)
    R('묘실을 다시 지나도 조각은 하나', val('clear Tester minecraft:echo_shard 0', r'Found (\d+) matching') == '1')
    R('묘실 → 사다리 밑', walk(bot, SP['별똥 묘실'], SP['지름길 사다리 밑'], doors=(1, 2, 3, 4)))
    ok = bot.go(2896.5, 1309.5)
    for y in range(47, 64): bot.pos[1] = y; bot.move(); bot.tick(); bot.tick()
    bot.use(tuple(DV['레버']), 'down'); time.sleep(0.5); R('사다리 꼭대기에서 천장 레버 → 다락문 열림', q('block 2896 64 1309 minecraft:iron_trapdoor[open=true]'))
    bot.pos[1] = 64; bot.move(); bot.tick(); bot.pos[1] = 65; bot.move(); bot.tick(); ok = bot.go(2894.5, 1310.5); R('다락문으로 들머리에 올라옴', ok and abs(bot.pos[1] - 65) < 0.01)
    time.sleep(11); R('레버 10초 뒤 다락문 저절로 닫힘', q('block 2896 64 1309 minecraft:iron_trapdoor[open=false]') and q('block 2897 63 1309 minecraft:lever[powered=false]'))
    cmd('scoreboard players set #reset_sec bt_dg 20'); R('들머리 → 바깥 걸어 나감', walk(bot, SP['들머리'], SP['입구 앞(바깥)'], doors=()))
    # ---------------- 자동 되돌림(10초)
    cmd('summon minecraft:item 2907.5 56 1334.5 {Item:{id:"minecraft:dirt",count:1}}'); cmd('setblock 2915 46 1312 minecraft:candle[candles=4,lit=false]')
    bot.go(2911.5, 1290.5); C0 = score('#d5_count'); time.sleep(4); R('비고 4초: 아직 안 되돌림', door(1) and score('#d5_count') == C0, 횟수=C0)
    time.sleep(14); R('비고 18초: 저절로 되돌림 1번', score('#d5_count') == C0 + 1 and door(1) is False and door(4) is False)
    R('되돌림 뒤 상자·책·촛불·떨어진 물건', q('items block 2916 46 1314 container.* minecraft:gold_ingot') and q('data block 2916 46 1316 LootTable') and q('block 2915 46 1312 minecraft:candle[lit=true]') and not q('entity @e[type=item,x=2884,y=44,z=1302,dx=46,dy=29,dz=40]') and page('orange') == 0)
    same('자동 되돌림 뒤')
    # ---------------- 두 번째(점수만 바꿔 빠르게, 다른 차례) + 안쪽 단추
    cmd('scoreboard players set #reset_sec bt_dg 10'); bot.crouch(False); place(bot, 2888.5, 65, 1325.5, -90); bot.pos = [2888.5, 65, 1325.5]; ok = to_north(bot); bot.give = 1; bot.crouch(False); bot.use(tuple(DV['단추']['e1']), 'south'); bot.crouch(True)
    ok = ok and all(bot.go(*cell(c, r)) for c, r in ((10, 0), (10, 1), (11, 1), (11, 2), (12, 2), (12, 3), (13, 3), (13, 5), (14, 5), (14, 6), (13, 7), (13, 9), (12, 9), (12, 10), (11, 10), (11, 11), (10, 11), (10, 12))); bot.crouch(False); bot.use(tuple(DV['단추']['e2']), 'north'); time.sleep(0.4)
    R('두 번째(조각을 든 채): 단추 앞 양털에서 일어서서 눌러 → 문1', ok and door(1), 걸음=ok, 문=door(1), 등=(bulb('e1'), bulb('e2')), 점수=[score(k) for k in ('#d5_e1', '#d5_e2', '#d5_s1', '#d5_heard', '#d5_k_e1', '#d5_k_e2')], 위치=bot.pos, 막대=bot.bar[-2:]); place(bot, 2926.5, 65, 1319.5); bot.crouch(False)
    for i in (7, 5, 0, 4, 2): bot.use(tuple(B[f'b{i}']), 'south'); time.sleep(1.15)
    R('두 번째: 다른 차례 8·6·1·5·3 → 문2', door(2))
    place(bot, 2907.5, 55, 1336.5, 180); bot.pos = [2907.5, 55, 1336.5]; w2 = 봇.Bot('Watcher', 776); time.sleep(1); cmd('tp Watcher 2911.5 86 1290.5'); time.sleep(1); C1 = score('#d5_count'); bot.quit(); cmd('setblock 2899 55 1330 minecraft:iron_door[facing=west,half=lower,hinge=left,open=false,powered=false]'); time.sleep(16)
    R('서고에서 나간 사이 되돌림(사람 없음)', score('#d5_count') == C1 + 1 and door(1) is False and door(2) is False)
    bot = 봇.Bot('Tester', 776); time.sleep(1.5); R('다시 들어오면 서고 안, 문 닫힘', abs(bot.pos[2] - 1336.5) < 1 and door(2) is False, 위치=bot.pos, 문2=door(2), s2=score('#d5_s2'))
    ok = walk(bot, (2907, 55, 1336), (2915, 56, 1334), doors=())
    ok = ok and walk(bot, (2915, 56, 1334), (2925, 65, 1333), doors=()); dd2 = [d for d in DV['문'] if d['번호'] == 2][0]; bot.use(tuple(dd2['안단추']), 'south'); time.sleep(0.15)
    ok2 = bot.go(2926.5, 1332.5, speed=0.28) and bot.go(2926.5, 1330.5, speed=0.28); R('안쪽 단추 → 문2 잠깐 열림', door(2) is not None); R('안쪽 단추로 전구 방에 나옴', ok and ok2)
    time.sleep(1.5); R('단추가 떨어지면 문2 다시 닫힘(안 풀린 퍼즐)', door(2) is False)
    walk(bot, (2926, 65, 1330), (2913, 65, 1325), doors=()); dd1 = [d for d in DV['문'] if d['번호'] == 1][0]; bot.use(tuple(dd1['안단추']), 'east'); time.sleep(0.15); ok = bot.go(2912.5, 1325.5) and bot.go(2911.5, 1325.5)
    R('안쪽 단추로 메아리 홀 끝에 나옴', ok); bot.go(2909.5, 1325.5); time.sleep(0.3); R('홀을 거꾸로 걷다 들켜 들머리로 → 나갈 수 있음', back())
    cmd('scoreboard players set #d5_s4 bt_dg 0'); cmd('function bt_dungeon:now5'); time.sleep(1); same('now5 뒤')
    cmd('scoreboard players get #d5_heard bt_dg')
except Exception:
    R('시험 도중 예외', False, 예외=traceback.format_exc()[-1500:])
finally:
    try: cmd('stop'); p.wait(60)
    except Exception: p.kill()
    E1 = [l for l in text().splitlines() if re.search(r'ERROR|WARN.*bt_dungeon|Unknown|Incorrect', l)]
    json.dump(dict(결과=RES, 로그_오류줄=E1[:30], 서버종료=p.returncode), open(HERE / '시험5_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('통과', sum(r['결과'] == '✓' for r in RES), '/', len(RES), '서버 종료 코드', p.returncode)
