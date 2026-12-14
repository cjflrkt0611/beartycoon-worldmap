r"""4호 서버 시험(26.2 바닐라 복사본, 127.0.0.1:25634, -Xmx1024M). 봇(봇.py, 진짜 플레이어 묶음)이 모험 모드로 단추·레버를 누르고, 물리는 주민으로 본다.
python -I -X utf8 시험4.py  → 결과 시험4_결과.json, 서버 기록 서버\out.log. 끝에 자기가 띄운 서버만 stop 으로 끈다."""
import subprocess, time, os, sys, json, re, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent; SRV = HERE / '서버'; sys.path.insert(0, str(HERE)); import 봇
DV = json.load(open(HERE / '장치4.json', encoding='utf8'))
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
LOG = SRV / 'out.log'; RES = []; NQ = [0]; PORT = 25634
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
def score(n, o='bt_dg'): v = val(f'scoreboard players get {n} {o}'); return int(v) if v is not None else None
def R(name, ok, **k): RES.append(dict(시험=name, 결과='통과' if ok else '실패', **k)); print(('✓ ' if ok else '✗ ') + name, k if k else '', flush=True)
def P(a): return ' '.join(map(str, a))
def blk(pos, b): return q(f'block {P(pos)} {b}')
def dopen(n, i=0):
    c = DV['문'][n][0]; c = c[i] if isinstance(c[0], list) else c; return blk(c, 'minecraft:iron_door[open=true]')
def place(x, y, z, yaw=0): cmd(f'tp Tester {x} {y} {z} {yaw} 0'); time.sleep(0.7)
def pos(tag):
    n = len(text()); cmd(f'data get entity @e[tag={tag},limit=1] Pos'); t0 = time.time()
    while time.time() - t0 < 2:
        m = re.search(r'entity data: \[([-\d.]+)d, ([-\d.]+)d, ([-\d.]+)d\]', text()[n:])
        if m: return tuple(round(float(a), 1) for a in m.groups())
        time.sleep(0.05)
import numpy as np
GG = np.load(HERE / 'G4.npy'); GX0, GZ0 = 1744, 4304
CY = {}
for c in json.load(open(HERE / '던전새4_칸.json', encoding='utf8'))['칸']:
    k = ((c['x'] - 1782) // 8, (c['z'] - 4354) // 8); CY[k] = max(CY.get(k, 0), c['y'])
BOXES = []                                              # 8×8 기둥 묶음마다 Y44 ~ (던전 칸 최고, 그 묶음 겉 땅 최저 - 1) 중 낮은 쪽: 겉 풀이 저절로 바뀌는 것은 안 셈
for (i, j), ym in sorted(CY.items()):
    x0, z0 = 1782 + i * 8, 4354 + j * 8; x1, z1 = min(x0 + 7, 1859), min(z0 + 7, 4427)
    g = int(GG[z0 - GZ0:z1 - GZ0 + 1, x0 - GX0:x1 - GX0 + 1].min())
    BOXES.append((x0, 44, z0, x1, min(ym, g - 1), z1))
BOXES.append((1833, 81, 4411, 1843, 88, 4427))         # 입구 문집
def base():
    for b in BOXES: cmd(f'clone {b[0]} {b[1]} {b[2]} {b[3]} {b[4]} {b[5]} {b[0]} {b[1] - 108} {b[2]} strict replace force')
def same(tag):
    bad = [b for b in BOXES if not q(f'blocks {b[0]} {b[1]} {b[2]} {b[3]} {b[4]} {b[5]} {b[0]} {b[1] - 108} {b[2]} all')]
    R(f'{tag}: 처음과 같음(블록·블록 엔티티, 던전 칸 상자 {len(BOXES)}개)', not bad, 다름=bad); return not bad
SH = DV['우물']; BUP, BDN = tuple(DV['올림']), tuple(DV['내림'])
def press(b): bot.use(b, 'east'); time.sleep(0.3)
def level(): return score('#d4_y'), score('#d4_t'), score('#d4_lvl')
def wait_level(t, maxs=12):
    t0 = time.time()
    while time.time() - t0 < maxs:
        if score('#d4_y') == t: return True
        time.sleep(0.5)
    return False
LEV = {k: tuple(v) for k, v in DV['레버'].items()}
def lever(n): place(LEV[n][0] + 0.5, 61, 4380.5, 180); bot.use(LEV[n], 'south'); time.sleep(0.5)
TL = DV['관']; PZ = DV['관z']
def click(i, k):
    cx, cy = TL[i]; place(cx + 0.5, 61, PZ + 2.5, 180)
    for _ in range(k): bot.use((cx, cy, PZ + 1), 'south'); time.sleep(0.7)
def vill(tag, x, y, z, extra=''): cmd(f'summon minecraft:villager {x} {y} {z} {{Tags:["{tag}"],Silent:1b,PersistenceRequired:1b{extra}}}')
while 'Done (' not in text():
    if p.poll() is not None: sys.exit('서버 시작 실패')
    time.sleep(1)
E0 = [l for l in text().splitlines() if re.search(r'ERROR|Failed to load|Unknown|Incorrect|Expected|Couldn.t', l)]
R('시작 로그 오류 0', not E0, 오류=E0[:6])
bot = None
try:
    cmd('gamerule send_command_feedback true'); cmd('forceload add 1776 4352 1871 4431')
    R('#d4_new 시작값(정본 점수판에 옛 1이 남음)', score('#d4_new') in (1, 0), 값=score('#d4_new'))
    cmd('scoreboard players set #reset_sec bt_dg 10')
    bot = 봇.Bot('Tester', 776, PORT); time.sleep(1); cmd('gamemode adventure Tester'); cmd('tag Tester add bt_dg_log'); cmd('effect give Tester minecraft:resistance 99999 4 true')
    place(1838.5, 82, 4428.5, 0); time.sleep(3)
    R('0 첫 채우기 저절로(#d4_new 2)', score('#d4_new') == 2, count=score('#d4_count'))
    R('0 상자: 금 주괴·대구, 보물표 둘, 열쇠', bool(q('items block 1857 49 4390 container.* minecraft:gold_ingot') and q('data block 1857 49 4393 LootTable') and q('data block 1838 71 4376 LootTable') and q('items block 1805 49 4356 container.* minecraft:tripwire_hook[minecraft:custom_data~{bt_d4key:1b}]')))
    R('0 표지 글(입구 좌우)', bool(q('data block 1836 83 4425 front_text.messages[0]') and q('data block 1840 83 4425 front_text.messages[0]')))
    R('0 처음 물 = 보통(Y60 물, Y61 빈칸), 홀 수문 열림·다락·바닥 수문 닫힘', bool(level() == (60, 60, 1) and blk((1830, 60, 4390), 'minecraft:water') and blk((1830, 61, 4390), 'minecraft:cave_air') and dopen('홀') and not dopen('다락') and not dopen('배수') and not dopen('계단밑') and not dopen('수문지기')))
    cmd('tp Tester 1838.5 100 4440.5'); time.sleep(1); base(); time.sleep(1.5); R('기준 복사', same('기준 복사 직후'))
    # ---------------- 물 높이: 처음엔 올림·내림 다 막힘
    place(1810.5, 71, 4390.5, 90); press(BUP); time.sleep(1); R('올림: 개구리불 전 → 안 됨', level() == (60, 60, 1))
    press(BDN); time.sleep(1); R('내림: 개구리불·관 전 → 안 됨', level() == (60, 60, 1))
    # ---------------- ② 흘림잎(주민)
    vill('leaf', 1810.5, 71.2, 4405.5, ',attributes:[{id:"minecraft:movement_speed",base:0.0}]'); time.sleep(3)
    pl = pos('leaf'); R('② 흘림잎에 선 주민 → 잎 기울어 저장칸 못(Y59–61)으로', bool(pl and pl[1] < 62), 위치=pl, 체력=val('data get entity @e[tag=leaf,limit=1] Health', pat=r'entity data: ([\d.]+)f'))
    time.sleep(6); R('② 잎 다시 바로 섬', blk((1810, 70, 4405), 'minecraft:big_dripleaf[tilt=none]')); cmd('kill @e[tag=leaf]')
    # ---------------- ③ 개구리불
    place(1809.5, 61, 4386.5, 180); time.sleep(0.5)
    lever('노랑'); R('③ 노랑부터(틀림) → 레버 모두 올라감', score('#d4_frog') == 0 and blk(LEV['노랑'], 'minecraft:lever[powered=false]'))
    lever('초록'); f1 = score('#d4_frog'); lever('노랑'); R('③ 초록 → 노랑(둘째 틀림)', f1 == 1 and score('#d4_frog') == 0)
    R('③ 풀기 전 남쪽 철문·뒷문 닫힘', not blk(tuple(DV['개구리문'][0]), 'minecraft:iron_door[open=true]') and not blk(tuple(DV['개구리문'][1]), 'minecraft:iron_door[open=true]'))
    for n in ('초록', '분홍', '노랑'): lever(n)
    R('③ 초록 → 분홍 → 노랑 → 풀림, 철문 둘 열림, 개구리불 셋 켜짐', score('#d4_frog') == 3 and blk(tuple(DV['개구리문'][0]), 'minecraft:iron_door[open=true]') and blk(tuple(DV['개구리문'][1]), 'minecraft:iron_door[open=true]') and blk((1819, 62, 4379), 'minecraft:ochre_froglight'))
    # ---------------- 물 높음 → 다락
    place(1810.5, 71, 4390.5, 90); press(BUP); time.sleep(0.5); R('올림 누름 → 문 모두 닫힘(움직이는 동안)', not dopen('홀') and level()[1] == 70)
    ok = wait_level(70); time.sleep(0.5); R('높음 닿음(약 3초): Y70 물, 다락 수문 열림, 홀 수문 닫힘, 높음 등', ok and blk((1830, 70, 4390), 'minecraft:water') and dopen('다락') and dopen('다락', 1) and not dopen('홀') and blk(tuple(DV['높이등']['2']), 'minecraft:ochre_froglight'))
    time.sleep(8); R('높음 8초 뒤 물 샘 없음(다락·부두·홀 마름, 사다리 물)', bool(blk((1833, 71, 4380), 'minecraft:cave_air') and blk((1834, 71, 4398), 'minecraft:cave_air') and blk((1833, 61, 4399), 'minecraft:cave_air') and blk((1830, 71, 4390), 'minecraft:cave_air') and blk((1834, 65, 4397), 'minecraft:ladder[waterlogged=true]')))
    vill('sw', 1833.5, 70.5, 4383.5); time.sleep(2); R('높음: 우물 물 위 주민 → 떠 있음(다락 문턱 높이)', bool((pos('sw') or (0, 0))[1] > 69.5), 위치=pos('sw')); cmd('kill @e[tag=sw]')
    place(1833.5, 71, 4377.5, 0); time.sleep(0.5); place(1829.5, 71, 4373.6, 90); bot.use((1829, 72, 4373), 'east'); time.sleep(0.3)
    R('다락 뒷문: 안쪽 단추 → 열림', blk((1828, 71, 4374), 'minecraft:iron_door[open=true]')); time.sleep(1.8); R('다락 뒷문 저절로 닫힘', blk((1828, 71, 4374), 'minecraft:iron_door[open=false]'))
    place(1810.5, 71, 4390.5, 90); press(BUP); time.sleep(0.5); R('높음에서 올림 → 그대로', level() == (70, 70, 2))
    press(BDN); ok = wait_level(60); time.sleep(0.5); R('내림 → 보통: 다락 수문 닫힘, 홀 수문 열림, 사다리 Y61 마름', ok and not dopen('다락') and dopen('홀') and blk((1834, 61, 4397), 'minecraft:ladder[waterlogged=false]') and blk((1830, 61, 4390), 'minecraft:cave_air'))
    press(BDN); time.sleep(1); R('내림: 관 전 → 안 됨', level() == (60, 60, 1))
    # ---------------- ① 관 판
    click(0, 2); R('① 윗줄 첫 관만 맞춤 → 그 관만 젖음, 안 풀림', score('#d4_pipe') == 0 and score('#d4_w0') == 1 and score('#d4_w1') == 0)
    for i, k in ((1, 3), (2, 1), (3, 2), (4, 1)): click(i, k)
    R('① 다섯째까지 → 아직 안 풀림', score('#d4_pipe') == 0)
    click(5, 2); R('① 여섯째 → 풀림, 배수구 하늘색', score('#d4_pipe') == 1 and blk(tuple(DV['배수구']), 'minecraft:light_blue_concrete'))
    click(0, 1); R('① 풀린 뒤 단추 → 안 돌아감', score('#d4_r0') == DV['관정답'][0] and score('#d4_pipe') == 1)
    # ---------------- 물 빠짐 → 3층
    place(1810.5, 71, 4390.5, 90); press(BDN); ok = wait_level(48, 15); time.sleep(0.6)
    R('빠짐 닿음: 우물 바닥·잠긴 계단 마름, 바닥 수문 셋 열림, 홀 수문 열림', ok and blk((1830, 49, 4390), 'minecraft:cave_air') and blk((1790, 55, 4410), 'minecraft:cave_air') and dopen('배수') and dopen('계단밑') and dopen('수문지기') and dopen('홀') and not dopen('다락'))
    time.sleep(8); R('빠짐 8초 뒤 물 샘 없음(우물 바닥·계단·진흙 굴 마름)', bool(blk((1833, 49, 4396), 'minecraft:cave_air') and blk((1784, 49, 4409), 'minecraft:cave_air') and blk((1785, 49, 4405), 'minecraft:cave_air') and blk((1826, 49, 4382), 'minecraft:cave_air')))
    # 3층 서쪽에 사람이 있으면 물을 다시 채우지 않음
    place(1805.5, 49, 4362.5); cmd(f'setblock {P(BUP)} minecraft:stone_button[face=wall,facing=east,powered=true]'); time.sleep(1); R('3층 서쪽 굴에 사람 → 올림 거절', level() == (48, 48, 0)); cmd(f'setblock {P(BUP)} minecraft:stone_button[face=wall,facing=east,powered=false]'); time.sleep(0.5)
    # 열쇠
    cmd('item replace entity Tester hotbar.0 from block 1805 49 4356 container.13'); time.sleep(0.3)
    place(1838.5, 82, 4440.5); time.sleep(1.5); R('열쇠를 들고 밖으로 → 열쇠 사라짐', not q('items entity Tester container.* *[minecraft:custom_data~{bt_d4key:1b}]'))
    cmd('item replace entity Tester hotbar.0 from block 1805 49 4356 container.13'); place(1805.5, 49, 4362.5); time.sleep(1.2)
    R('열쇠 들고 3층 안 → 그대로', bool(q('items entity Tester container.* *[minecraft:custom_data~{bt_d4key:1b}]')))
    place(1855.5, 49, 4366.5); time.sleep(1); R('열쇠 문 앞 아님 → 닫힘', not dopen('열쇠'))
    place(1853.5, 49, 4370.5); time.sleep(1); R('열쇠 들고 철문 앞 → 열림, 열쇠 씀', bool(dopen('열쇠') and not q('items entity Tester container.* *[minecraft:custom_data~{bt_d4key:1b}]')))
    # 증표
    place(1849.5, 49, 4390.5); time.sleep(1.8)
    R('증표: 심장에 들어서면 한 번', score('Tester', 'bt_shard4') == 1 and bool(q('items entity Tester container.* minecraft:echo_shard[minecraft:custom_data~{bt_shard:4b}]')))
    cmd('clear Tester minecraft:echo_shard'); place(1853.5, 49, 4380.5); time.sleep(1.2); place(1849.5, 49, 4390.5); time.sleep(1.8)
    R('증표: 다시 들어와도 또 안 줌', not q('items entity Tester container.* minecraft:echo_shard'))
    vill('c0', 1845.5, 49.2, 4384.5, ',active_effects:[{id:"minecraft:water_breathing",duration:600}]'); time.sleep(4); R('나가는 물기둥: 다락문 닫힘 → 위에서 막힘(Y70 아래)', bool((pos('c0') or (0, 99))[1] < 71), 위치=pos('c0'))
    place(1848.5, 49, 4386.5, 90); bot.use(tuple(DV['심장레버']), 'east'); time.sleep(0.6); R('심장 레버 → 물기둥 다락문 열림', score('#d4_vh') == 1 and blk(tuple(DV['물기둥다락']), 'minecraft:iron_trapdoor[open=true]'))
    time.sleep(3); R('나가는 물기둥: 다락문 열림 → 부두 동쪽 턱으로 나옴(Y71 위)', bool((pos('c0') or (0, 0))[1] >= 70.9), 위치=pos('c0')); cmd('kill @e[tag=c0]')
    # ④ 물기둥 방(주민)
    T = {'g': (1852.5, 60.3, 4368.5), 'o': (1849.5, 60.3, 4376.5), 'b': (1849.5, 60.3, 4380.5), 'ob': (1847.5, 47.2, 4376.5), 'au': (1850.5, 47.2, 4370.5)}
    for t, (x, y, z) in T.items(): vill(t, x, y, z, ',attributes:[{id:"minecraft:movement_speed",base:0.0}],active_effects:[{id:"minecraft:water_breathing",duration:900},{id:"minecraft:fire_resistance",duration:900}]')
    time.sleep(5); PS = {t: pos(t) for t in T}
    R('④ 초록 관 → 앞방 못(Y47–49)', bool(PS['g'] and PS['g'][1] < 50 and 4365 <= PS['g'][2] <= 4371), 위치=PS['g'])
    R('④ 주황·하늘 관 → 물 밑 굴(앞방 아님, 서쪽 두 칸 옆이 오름 기둥)', bool(PS['o'] and PS['o'][1] < 50 and abs(PS['o'][2] - 4376.5) < 1 and PS['b'] and PS['b'][1] < 50 and abs(PS['b'][2] - 4380.5) < 1), 주황=PS['o'], 하늘=PS['b'])
    R('④ 굴 옆 오름 기둥 → 물기둥 방 못으로', bool(PS['ob'] and PS['ob'][1] > 58), 위치=PS['ob'])
    R('④ 앞방 오름 관 → 물기둥 방 못으로', bool(PS['au'] and PS['au'][1] > 58), 위치=PS['au'])
    R('④ 주민 체력(불 견딤)', all(float(val(f'data get entity @e[tag={t},limit=1] Health', pat=r'entity data: ([\d.]+)f') or 0) >= 19 for t in T)); cmd('kill @e[type=villager]')
    place(1845.5, 61, 4375.5); time.sleep(1.5); ef = val('data get entity Tester active_effects', pat=r'(fire_resistance)'); R('물기둥 방의 사람에게 불 견딤·숨', ef == 'fire_resistance')
    # 홀 → 부두 다락문
    place(1845.5, 66, 4406.5); bot.use(tuple(DV['홀레버']), 'down'); time.sleep(0.6); R('홀 사다리 레버 → 부두 다락문 열림', blk(tuple(DV['홀다락문']), 'minecraft:iron_trapdoor[open=true]'))
    c1 = score('#d4_count'); place(1838.5, 71, 4403.5); time.sleep(11); R('다락문 10초 뒤 저절로 닫힘(사람은 부두에 있음)', score('#d4_count') == c1 and blk(tuple(DV['홀다락문']), 'minecraft:iron_trapdoor[open=false]'))
    # 다시 보통으로(3층 서쪽 비움) → 나갔다 들어와도 이어짐
    place(1810.5, 71, 4390.5, 90); l0 = level(); press(BUP); time.sleep(1.2); y1 = score('#d4_y'); bot.quit(); bot = None; time.sleep(3); y2 = score('#d4_y'); time.sleep(3); y3 = score('#d4_y')
    bot = 봇.Bot('Tester', 776, PORT); time.sleep(1); cmd('gamemode adventure Tester'); place(1810.5, 71, 4390.5, 90); ok = wait_level(60, 12)
    R('물 차는 중 나갔다 오면(약 1초 뒤) 멈췄다가 돌아오면 이어짐', 48 < (y1 or 0) < 60 and y2 == y3 < 60 and ok, 누르기전=l0, 나가기전=y1, 나간뒤3초=y2, 나간뒤6초=y3, 돌아와60=ok)
    # ---------------- 자동 되돌림(10초)
    cmd('item replace block 1857 49 4390 container.11 with minecraft:air'); cmd('summon minecraft:item 1835.5 61.5 4405.5 {Item:{id:"minecraft:dirt",count:1}}')
    place(1838.5, 100, 4440.5); c0 = score('#d4_count'); time.sleep(14)
    R('비고 10초 → 저절로 되돌림', score('#d4_count') == c0 + 1, count=score('#d4_count'))
    R('되돌린 뒤: 물 보통·문 처음·지름길 닫힘·상자 다시 참·떨어진 물건 없음', bool(level() == (60, 60, 1) and dopen('홀') and not dopen('열쇠') and not blk(tuple(DV['개구리문'][1]), 'minecraft:iron_door[open=true]') and blk(tuple(DV['물기둥다락']), 'minecraft:iron_trapdoor[open=false]') and q('items block 1857 49 4390 container.* minecraft:gold_ingot') and not q('entity @e[type=item,x=1782,y=44,z=4354,dx=77,dy=33,dz=60]')))
    time.sleep(2); same('자동 되돌림 뒤')
    # ---------------- 두 번째 풀이 → now4
    place(1809.5, 61, 4386.5, 180)
    for n in ('초록', '분홍', '노랑'): lever(n)
    for i, k in enumerate((2, 3, 1, 2, 1, 2)): click(i, k)
    place(1810.5, 71, 4390.5, 90); press(BDN); ok = wait_level(48, 15); R('두 번째 풀이: 개구리불·관·빠짐', ok and score('#d4_frog') == 3 and score('#d4_pipe') == 1)
    place(1838.5, 100, 4440.5); time.sleep(0.5); cmd('function bt_dungeon:now4'); time.sleep(3); same('두 번째 풀이 → now4 뒤')
    E1 = [l for l in text().splitlines() if re.search(r'ERROR|Exception', l)]; R('시험 중 서버 오류 0', not E1, 오류=E1[:5])
except Exception:
    traceback.print_exc(); R('시험 스크립트 예외', False, 예외=traceback.format_exc()[-600:])
finally:
    json.dump(RES, open(HERE / '시험4_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    try:
        if bot: bot.quit()
    except Exception: pass
    try: cmd('stop'); p.wait(60)
    except Exception: p.kill()
    print('통과', sum(r['결과'] == '통과' for r in RES), '/', len(RES))
