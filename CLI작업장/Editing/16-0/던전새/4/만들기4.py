r"""16-0 던전새 4호 데이터팩 함수 만들기(바탕 팩·다른 호 파일은 고치지 않음).
python -I -X utf8 만들기4.py                → d4/function/{d4/**, now4.mcfunction}, d4/더할줄.json
python -I -X utf8 만들기4.py 합치기 <대상>   → 바탕 bt_dungeon 을 <대상>(이 폴더 안만) 으로 복사하고 d4 와 더할줄을 붙임(시험 서버용).
첫 채우기 표시: 정본에 옛 4호 #d4_new=1 이 남아 있어, 새 판은 #d4_new 2 = 채움. 칸이 없으면(우물 동벽 수문 철문 없음) 아무것도 안 함."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUTF = HERE / 'd4' / 'function'
if (OUTF / 'd4').exists(): shutil.rmtree(OUTF / 'd4')
for s in ('tile', 'wf', 'wd'): (OUTF / 'd4' / s).mkdir(parents=True, exist_ok=True)
C = json.load(open(HERE / '던전새4_칸.json', encoding='utf8')); DV = json.load(open(HERE / '장치4.json', encoding='utf8'))
def W(n, L): (OUTF / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
def P(p): return ' '.join(map(str, p))
def up(p): return (p[0], p[1] + 1, p[2])
def mc(s): return s if s.startswith('minecraft:') else 'minecraft:' + s
V1 = 'x=1782,y=44,z=4369,dx=77,dy=33,dz=45'            # 던전 땅 밑 남쪽(z4369–4414, Y44–77: 지면 Y81 위를 걷는 사람은 안 셈)
V1N = 'x=1782,y=44,z=4354,dx=77,dy=19,dz=14'           # 북쪽 띠(z4354–4368): 북동쪽 겉 땅이 Y64까지 낮아 Y44–63만
V2 = 'x=1836,y=73,z=4411,dx=4,dy=12,dz=13'             # 계단참·입구 계단 1·문집 안
LAST = 'x=1847,y=49,z=4384,dx=10,dy=6,dz=13'           # 기계 심장
BV = 'x=1844,y=44,z=4361,dx=13,dy=22,dz=25'            # 물기둥 방·앞방·물 밑 굴(불·숨)
BS = 'x=1826,y=49,z=4382,dx=15,dy=25,dz=15'            # 우물(숨)
BW = 'x=1784,y=49,z=4409,dx=11,dy=13,dz=2'             # 잠긴 계단(숨)
BCOL = 'x=1845,y=49,z=4384,dx=0,dy=22,dz=0'            # 나가는 물기둥(숨)
F3Z = 'x=1782,y=47,z=4354,dx=42,dy=6,dz=53'            # 3층 서쪽(진흙 굴·수문지기 방·통로): 사람이 있으면 물을 다시 채우지 않음
BF = 'x=1800,y=61,z=4378,dx=18,dy=4,dz=14'
BC = 'x=1847,y=61,z=4400,dx=10,dy=5,dz=12'
GATEB = 'x=1852,y=49,z=4369,dx=2,dy=2,dz=2'            # 열쇠 철문 앞
def PL(box): return f'@a[{box},gamemode=!spectator]'
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(1782 >> 4, (1859 >> 4) + 1) for cz in range(4354 >> 4, (4426 >> 4) + 1))
DOOR = {k: (v[0], v[1]) for k, v in DV['문'].items()}; DST = DV['문상태']
def dcells(k):
    p = DOOR[k][0]; ps = p if isinstance(p[0], list) else [p]; return [tuple(c) for a in ps for c in (a, up(a))]
def door_set(k, op):
    return [f'setblock {P(c)} {mc(s.replace("open=false", "open=true") if op else s.replace("open=true", "open=false"))}' for c, s in zip(dcells(k), DST[k])]
G4 = tuple(DOOR['배수'][0]); BUILT = f'block {P(G4)} minecraft:iron_door'
FD = [tuple(p) for p in DV['개구리문']]; FDS_ = DV['개구리문상태']
def frogdoor(op): return [f'setblock {P(c)} {mc(s.replace("open=false", "open=true") if op else s)}' for p, ss in zip(FD, FDS_) for c, s in zip((p, up(p)), ss)]
SH = DV['우물']; WL = DV['물높이']; LADX = DV['우물사다리x']; LVP = {int(k): tuple(v) for k, v in DV['높이등'].items()}
TOP = {2: WL['높음'], 1: WL['보통'], 0: WL['빠짐']}
def say(t, c='aqua', box=None): return f'title {PL(box) if box else "@a[tag=bt_d4in]"} actionbar {{"text":"{t}","color":"{c}"}}'
def lamps(k): return [f'setblock {P(p)} minecraft:{DV["등켬"] if i == k else DV["등끔"]}' for i, p in LVP.items()]
def gates_for(level):                                   # 그 물 높이에서 열려 있는 문
    return dict(다락=level == 2, 홀=level != 2, 배수=level == 0, 계단밑=level == 0, 수문지기=level == 0)
# ---------------- 검사(20틱마다)
W('d4/check', [
    '# 4호: 청크가 처음 불러와지면 한 번 채움 / 안에 사람 → 손댄 표시·시간 0·빠른 고리 / 비면 시간 +1초 / 다 지나면 되돌림',
    f'execute unless score #d4_new bt_dg matches 2 {CH} if {BUILT} run function bt_dungeon:d4/first',
    'scoreboard players set #d4_in bt_dg 0', 'tag @a remove bt_d4in', f'tag {PL(V1)} add bt_d4in', f'tag {PL(V1N)} add bt_d4in', f'tag {PL(V2)} add bt_d4in',
    'execute if entity @a[tag=bt_d4in] run scoreboard players set #d4_in bt_dg 1',
    'execute if score #d4_in bt_dg matches 1 run scoreboard players set #d4_dirty bt_dg 1',
    'execute if score #d4_in bt_dg matches 1 run scoreboard players set #d4_idle bt_dg 0',
    'execute if score #d4_in bt_dg matches 1 run scoreboard players set #d4_fresh bt_dg 0',
    'execute if score #d4_in bt_dg matches 1 run schedule function bt_dungeon:d4/fast 2t replace',
    f'execute if score #d4_in bt_dg matches 1 as {PL(LAST)} unless score @s bt_shard4 matches 1.. run function bt_dungeon:d4/shard',
    '# 우물·잠긴 계단·나가는 물기둥: 숨 / 물기둥 방·앞방: 숨·불 견딤(틀린 관을 골라도 다치지 않게)',
    f'effect give {PL(BS)} minecraft:water_breathing 6 0 true', f'effect give {PL(BW)} minecraft:water_breathing 6 0 true', f'effect give {PL(BCOL)} minecraft:water_breathing 6 0 true',
    f'effect give {PL(BV)} minecraft:water_breathing 6 0 true', f'effect give {PL(BV)} minecraft:fire_resistance 6 0 true',
    '# 수문지기 열쇠는 던전 밖으로 못 가져감',
    'clear @a[tag=!bt_d4in] *[minecraft:custom_data~{bt_d4key:1b}]',
    '# 홀 → 부두 다락문: 레버를 당긴 뒤 10초면 저절로 닫힘',
    f'execute if block {P(DV["홀레버"])} minecraft:lever[powered=true] run scoreboard players add #d4_trap bt_dg 1',
    'execute if score #d4_trap bt_dg matches 10.. run function bt_dungeon:d4/trap_close',
    'execute if score #d4_in bt_dg matches 0 if score #d4_dirty bt_dg matches 1 run scoreboard players add #d4_idle bt_dg 1',
    f'execute if score #d4_dirty bt_dg matches 1 if score #d4_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d4/reset',
    f'execute if score #d4_fresh bt_dg matches 1 if loaded 1833 60 4390 run kill @e[type=item,{V1}]', f'execute if score #d4_fresh bt_dg matches 1 if loaded 1833 60 4390 run kill @e[type=item,{V1N}]'])
W('d4/first', ['# 4호 첫 채우기(칸을 쓴 뒤 청크가 처음 불러와질 때 한 번)', 'scoreboard players set #d4_new bt_dg 2', 'function bt_dungeon:d4/reset'])
# ---------------- 빠른 고리(2틱, 안에 사람이 있을 때만)
W('d4/fast', ['# 2틱마다(안에 사람이 있을 때만 이어짐): ③ 개구리불, ① 관 단추, 물 높이 단추·물 움직임, 열쇠 철문, 심장 레버',
              'execute if score #d4_in bt_dg matches 1 run schedule function bt_dungeon:d4/fast 2t replace',
              'execute if score #d4_frog bt_dg matches 0..2 run function bt_dungeon:d4/show',
              'execute if score #d4_frog bt_dg matches 0..2 run function bt_dungeon:d4/lever',
              'execute if score #d4_pipe bt_dg matches 0 run function bt_dungeon:d4/btn',
              f'execute if block {P(DV["올림"])} minecraft:stone_button[powered=true] run function bt_dungeon:d4/w_up',
              f'execute if block {P(DV["내림"])} minecraft:stone_button[powered=true] run function bt_dungeon:d4/w_dn',
              'execute unless score #d4_y bt_dg = #d4_t bt_dg run function bt_dungeon:d4/w_tick',
              f'execute if score #d4_key bt_dg matches 0 as {PL(GATEB)} if items entity @s container.* *[minecraft:custom_data~{{bt_d4key:1b}}] run function bt_dungeon:d4/key_open',
              f'execute if score #d4_key bt_dg matches 0 as {PL(GATEB)} if items entity @s weapon.offhand *[minecraft:custom_data~{{bt_d4key:1b}}] run function bt_dungeon:d4/key_open',
              f'execute if score #d4_vh bt_dg matches 0 if block {P(DV["심장레버"])} minecraft:lever[powered=true] run function bt_dungeon:d4/vault_open'])
# ③ 개구리불
FROG = DV['개구리불']; FBK = DV['개구리불블록']; OFF = DV['꺼짐']; ORDER = DV['차례']; LEVERS = {k: tuple(v) for k, v in DV['레버'].items()}; LEVST = DV['레버상태']; FX = DV['개구리불x']; FY = DV['개구리불y']
def frog_set(n, on): z0, z1 = FROG[n]; return f'fill {FX} {FY[0]} {z0} {FX} {FY[1]} {z1} minecraft:{FBK[n] if on else OFF}'
SHW_ = []
for i, n in enumerate(ORDER):
    SHW_ += [f'execute if score #d4_ph bt_dg matches {1 + 10 * i} run {frog_set(n, 1)}', f'execute if score #d4_ph bt_dg matches {1 + 10 * i} run playsound minecraft:block.note_block.chime block @a[{BF}] {FX} {FY[0]} {FROG[n][0]} 0.6 {[0.8, 1.0, 1.2][i]}',
             f'execute if score #d4_ph bt_dg matches {9 + 10 * i} run {frog_set(n, 0)}']
W('d4/show', ['# ③ 동쪽 벽 개구리불이 초록 → 분홍 → 노랑 차례로 0.8초씩 켜짐, 쉬었다 되풀이(한 바퀴 4.5초)', 'scoreboard players add #d4_ph bt_dg 1',
              'execute if score #d4_ph bt_dg matches 45.. run scoreboard players set #d4_ph bt_dg 0'] + SHW_)
def lv(n, on): return f'block {P(LEVERS[n])} minecraft:lever[powered={"true" if on else "false"}]'
L = ['# ③ 레버 판정: 맞는 차례(초록 → 분홍 → 노랑)면 한 단계씩, 다른 레버·차례 틀림 → 모두 올림', 'scoreboard players set #d4_bad bt_dg 0',
     f'execute if score #d4_frog bt_dg matches 2 if {lv(ORDER[0], 1)} if {lv(ORDER[1], 1)} if {lv(ORDER[2], 1)} run function bt_dungeon:d4/frog_ok',
     f'execute if score #d4_frog bt_dg matches 1 if {lv(ORDER[0], 1)} if {lv(ORDER[1], 1)} run function bt_dungeon:d4/frog_step',
     f'execute if score #d4_frog bt_dg matches 0 if {lv(ORDER[0], 1)} run function bt_dungeon:d4/frog_step']
for s in (0, 1, 2):
    for n in LEVERS:
        on = n in ORDER[:s]; L.append(f'execute if score #d4_frog bt_dg matches {s} if {lv(n, not on)} run scoreboard players set #d4_bad bt_dg 1')
L.append('execute if score #d4_bad bt_dg matches 1 run function bt_dungeon:d4/frog_bad'); W('d4/lever', L)
LC = LEVERS[ORDER[0]]
W('d4/frog_step', ['scoreboard players add #d4_frog bt_dg 1', f'playsound minecraft:block.note_block.bell block @a[{BF}] {P(LC)} 0.8 1.2',
                   f'title @a[{BF}] actionbar [{{"text":"맞았다 ","color":"green"}},{{"score":{{"name":"#d4_frog","objective":"bt_dg"}},"color":"green"}},{{"text":" / 3","color":"green"}}]'])
W('d4/frog_bad', ['# 틀림: 레버 다섯을 모두 올림', 'scoreboard players set #d4_frog bt_dg 0'] + [f'setblock {P(p)} minecraft:{LEVST}' for p in LEVERS.values()]
  + [f'playsound minecraft:block.note_block.bass block @a[{BF}] {P(LC)} 1 0.6', f'title @a[{BF}] actionbar {{"text":"차례가 틀렸다 — 레버가 모두 올라갔다","color":"red"}}'])
W('d4/frog_ok', ['# ③ 풀림: 개구리불 셋 켜 둠(펌프 켜짐), 남쪽 철문·조종실 뒷문 엶', 'scoreboard players set #d4_frog bt_dg 3'] + [frog_set(n, 1) for n in ORDER] + frogdoor(1)
  + [f'playsound minecraft:block.iron_door.open block @a[{BF}] {P(FD[0])} 1 1', f'playsound minecraft:entity.player.levelup block @a[{BF}] {P(FD[0])} 0.6 1.4',
     f'title @a[{BF}] actionbar {{"text":"펌프가 켜졌다 — 철문 둘이 열렸다, 이제 물을 올릴 수 있다","color":"gold"}}'])
# ① 관 판
TL = [tuple(t) for t in DV['관']]; PZ = DV['관z']; SOL, START = DV['관정답'], DV['관처음']; BG, PIPE, WET = DV['관배경'], DV['관블록'], DV['젖음']
ARM = [(0, 1), (1, 0), (0, -1), (-1, 0)]; IN = [3, 0, 3, 2, 3, 0]; OUT = [2, 1, 0, 1, 2, 1]
def has(a): return sorted({a, (a - 1) % 4})
for i, (cx, cy) in enumerate(TL):
    for r in range(4):
        for w in (0, 1):
            m = WET if w else PIPE; arms = (r, (r + 1) % 4)
            W(f'd4/tile/{i}_{r}{w}', [f'setblock {cx} {cy} {PZ} minecraft:{m}'] + [f'setblock {cx + ARM[a][0]} {cy + ARM[a][1]} {PZ} minecraft:{m if a in arms else BG}' for a in range(4)])
BTN = DV['단추']
W('d4/btn', ['# ① 단추가 눌렸으면 그 관을 시계 방향으로 90도 돌림(단추는 바로 되돌림)'] + [f'execute if block {cx} {cy} {PZ + 1} minecraft:stone_button[powered=true] run function bt_dungeon:d4/rot{i}' for i, (cx, cy) in enumerate(TL)])
for i, (cx, cy) in enumerate(TL):
    W(f'd4/rot{i}', [f'setblock {cx} {cy} {PZ + 1} minecraft:{BTN}', f'scoreboard players add #d4_r{i} bt_dg 1', f'execute if score #d4_r{i} bt_dg matches 4.. run scoreboard players set #d4_r{i} bt_dg 0',
                     f'playsound minecraft:block.copper_trapdoor.close block @a[{BC}] {cx} {cy} {PZ + 1} 1 0.8', 'function bt_dungeon:d4/pipe'])
PP = ['# ① 물통에서 물이 어디까지 닿는지 셈 → 관 칠하기 → 배수구까지 닿으면 풀림'] + [f'scoreboard players set #d4_w{i} bt_dg 0' for i in range(6)] + [f'scoreboard players set #d4_p{i} bt_dg 0' for i in range(6)]
for i in range(6):
    for v in has(IN[i]): PP.append(f'execute {"if score #d4_p" + str(i - 1) + " bt_dg matches 1 " if i else ""}if score #d4_r{i} bt_dg matches {v} run scoreboard players set #d4_w{i} bt_dg 1')
    for v in has(OUT[i]): PP.append(f'execute if score #d4_w{i} bt_dg matches 1 if score #d4_r{i} bt_dg matches {v} run scoreboard players set #d4_p{i} bt_dg 1')
for i in range(6):
    for r in range(4):
        for w in (0, 1): PP.append(f'execute if score #d4_r{i} bt_dg matches {r} if score #d4_w{i} bt_dg matches {w} run function bt_dungeon:d4/tile/{i}_{r}{w}')
PP += [f'execute if score #d4_p5 bt_dg matches 1 run setblock {P(DV["배수구"])} minecraft:{WET}', 'execute if score #d4_p5 bt_dg matches 1 if score #d4_pipe bt_dg matches 0 run function bt_dungeon:d4/pipe_ok']
W('d4/pipe', PP)
W('d4/pipe_ok', ['scoreboard players set #d4_pipe bt_dg 1', f'playsound minecraft:block.bubble_column.whirlpool_inside block @a[{BC}] 1852 62 4405 1 0.8',
                 f'title @a[{BC}] actionbar {{"text":"배수관이 이어졌다 — 조종실에서 물을 다 뺄 수 있다(펌프도 켜져야)","color":"aqua"}}'])
# ---------------- 물 높이
CLOSEALL = [c for k in ('다락', '홀', '배수', '계단밑', '수문지기') for c in door_set(k, 0)]
def target(k): return [f'scoreboard players set #d4_t bt_dg {TOP[k]}', f'scoreboard players set #d4_lvl bt_dg {k}'] + CLOSEALL + [f'setblock {P(p)} minecraft:{DV["등끔"]}' for p in LVP.values()] + [f'playsound minecraft:block.bubble_column.whirlpool_inside block @a[tag=bt_d4in] {SH[0] + 8} 60 {SH[2] + 8} 1 0.7']
W('d4/w_set2', target(2) + [say('물이 차오른다 — 높음', 'aqua')])
W('d4/w_set1', target(1) + [say('물이 움직인다 — 보통', 'aqua')])
W('d4/w_set0', target(0) + [say('물이 빠진다 — 빠짐', 'aqua')])
BU = DV['올림']; BD = DV['내림']; BUST = f'minecraft:stone_button[face=wall,facing=east,powered=false]'
W('d4/w_up', [f'setblock {P(BU)} {BUST}', 'playsound minecraft:block.stone_button.click_on block @a[x=1809,y=71,z=4383,dx=12,dy=4,dz=13] 1809 72 4388 1 1',
              'execute unless score #d4_y bt_dg = #d4_t bt_dg run return run ' + say('물이 아직 움직이는 중이다', 'gray'),
              'execute if score #d4_lvl bt_dg matches 2 run return run ' + say('물이 이미 가장 높다', 'gray'),
              'execute if score #d4_lvl bt_dg matches 1 if score #d4_frog bt_dg matches ..2 run return run ' + say('펌프가 꺼져 있다 — 개구리불 셋을 켜야 물을 올린다', 'red'),
              'execute if score #d4_lvl bt_dg matches 1 run return run function bt_dungeon:d4/w_set2',
              f'execute if score #d4_lvl bt_dg matches 0 if entity {PL(F3Z)} run return run ' + say('3층 서쪽 굴에 사람이 있어 물을 채우지 않는다', 'red'),
              'execute if score #d4_lvl bt_dg matches 0 run function bt_dungeon:d4/w_set1'])
W('d4/w_dn', [f'setblock {P(BD)} {BUST}', 'playsound minecraft:block.stone_button.click_on block @a[x=1809,y=71,z=4383,dx=12,dy=4,dz=13] 1809 72 4392 1 1',
              'execute unless score #d4_y bt_dg = #d4_t bt_dg run return run ' + say('물이 아직 움직이는 중이다', 'gray'),
              'execute if score #d4_lvl bt_dg matches 0 run return run ' + say('물이 이미 다 빠졌다', 'gray'),
              'execute if score #d4_lvl bt_dg matches 2 run return run function bt_dungeon:d4/w_set1',
              'execute if score #d4_lvl bt_dg matches 1 if score #d4_frog bt_dg matches ..2 run return run ' + say('펌프가 꺼져 있다 — 개구리불 셋을 켜야 물을 뺀다', 'red'),
              'execute if score #d4_lvl bt_dg matches 1 if score #d4_pipe bt_dg matches 0 run return run ' + say('배수관이 끊겨 있다 — 관 판을 이어야 물을 다 뺀다', 'red'),
              'execute if score #d4_lvl bt_dg matches 1 run function bt_dungeon:d4/w_set0'])
WELL_Y = (49, 60); WB = (1784, 4409, 1795, 4411)
def layer_fill(y):
    L = [f'fill {SH[0]} {y} {SH[2]} {SH[1]} {y} {SH[3]} minecraft:water replace minecraft:cave_air', f'fill {SH[0]} {y} {SH[2]} {SH[1]} {y} {SH[3]} minecraft:water replace minecraft:air',
         f'setblock {LADX} {y} {SH[3]} minecraft:ladder[facing=north,waterlogged=true]']
    if WELL_Y[0] <= y <= WELL_Y[1]: L += [f'fill {WB[0]} {y} {WB[1]} {WB[2]} {y} {WB[3]} minecraft:water replace minecraft:cave_air', f'fill {WB[0]} {y} {WB[1]} {WB[2]} {y} {WB[3]} minecraft:water replace minecraft:air']
    return L
def layer_drain(y):
    L = [f'fill {SH[0]} {y} {SH[2]} {SH[1]} {y} {SH[3]} minecraft:cave_air replace minecraft:water', f'setblock {LADX} {y} {SH[3]} minecraft:ladder[facing=north,waterlogged=false]']
    if WELL_Y[0] <= y <= WELL_Y[1]: L += [f'fill {WB[0]} {y} {WB[1]} {WB[2]} {y} {WB[3]} minecraft:cave_air replace minecraft:water']
    return L
YS = range(49, WL['높음'] + 1)
for y in YS: W(f'd4/wf/{y}', layer_fill(y)); W(f'd4/wd/{y}', layer_drain(y))
W('d4/w_upstep', ['scoreboard players add #d4_y bt_dg 1'] + [f'execute if score #d4_y bt_dg matches {y} run function bt_dungeon:d4/wf/{y}' for y in YS])
W('d4/w_dnstep', [f'execute if score #d4_y bt_dg matches {y} run function bt_dungeon:d4/wd/{y}' for y in YS] + ['scoreboard players remove #d4_y bt_dg 1'])
W('d4/w_tick', ['# 물 높이를 0.3초에 한 층씩 목표로(사람이 다 나가면 멈췄다가 다시 오면 이어짐)', 'scoreboard players add #d4_wt bt_dg 1', 'execute if score #d4_wt bt_dg matches ..2 run return 0', 'scoreboard players set #d4_wt bt_dg 0',
                'execute if score #d4_y bt_dg < #d4_t bt_dg run function bt_dungeon:d4/w_upstep', 'execute if score #d4_y bt_dg > #d4_t bt_dg run function bt_dungeon:d4/w_dnstep',
                'playsound minecraft:block.bubble_column.upwards_inside block ' + '@a[tag=bt_d4in]' + f' {SH[0] + 8} 60 {SH[2] + 8} 0.5 0.8',
                'execute if score #d4_y bt_dg = #d4_t bt_dg run function bt_dungeon:d4/w_done'])
WD_ = ['# 목표 높이에 닿음: 그 높이의 문을 열고 등을 켬']
for k in (2, 1, 0):
    for n, op in gates_for(k).items():
        if op: WD_ += [f'execute if score #d4_lvl bt_dg matches {k} run {c}' for c in door_set(n, 1)]
    WD_ += [f'execute if score #d4_lvl bt_dg matches {k} run {c}' for c in lamps(k)]
WD_ += ['execute if score #d4_lvl bt_dg matches 2 run ' + say('물 높음 — 헤엄쳐 북쪽 다락 수문으로 갈 수 있다(2층 홀 수문은 닫힘)', 'gold'),
        'execute if score #d4_lvl bt_dg matches 1 run ' + say('물 보통 — 2층 홀 수문이 열렸다', 'gold'),
        'execute if score #d4_lvl bt_dg matches 0 run ' + say('물이 다 빠졌다 — 바닥 수문 셋이 열렸다', 'gold'),
        f'playsound minecraft:block.iron_door.open block @a[tag=bt_d4in] {SH[0] + 8} 60 {SH[2] + 8} 1 0.8']
W('d4/w_done', WD_)
# ---------------- 열쇠·심장·다락문·증표
W('d4/key_open', ['# 수문지기 열쇠를 가진 사람이 철문 앞에 섬 → 열쇠를 쓰고 문을 엶(되돌릴 때까지 열림)', 'clear @s *[minecraft:custom_data~{bt_d4key:1b}] 1', 'scoreboard players set #d4_key bt_dg 1']
  + door_set('열쇠', 1) + [f'playsound minecraft:block.iron_door.open block @a[{GATEB}] {P(DOOR["열쇠"][0])} 1 0.9', 'title @s actionbar {"text":"수문지기 열쇠로 기계 심장 철문을 열었다","color":"gold"}'])
W('d4/vault_open', ['# 심장 레버 → 부두 동쪽 턱의 물기둥 다락문 엶(되돌릴 때까지)', 'scoreboard players set #d4_vh bt_dg 1', f'setblock {P(DV["물기둥다락"])} minecraft:{DV["물기둥다락상태"].replace("open=false", "open=true")}',
                    f'playsound minecraft:block.iron_trapdoor.open block @a[{LAST}] {P(DV["심장레버"])} 1 1', f'title @a[{LAST}] actionbar {{"text":"부두 쪽 물기둥 다락문이 열렸다 — 서쪽 문의 물기둥을 타라","color":"gold"}}'])
trap = [f'setblock {P(DV["홀레버"])} minecraft:air', f'setblock {P(DV["홀레버"])} minecraft:{DV["홀레버상태"]}', f'setblock {P(DV["홀다락문"])} minecraft:{DV["홀다락상태"]}', 'scoreboard players set #d4_trap bt_dg 0']
W('d4/trap_close', ['# 홀 → 부두 레버 끄고 다락문 닫음'] + trap)
W('d4/shard', [
    '# 4호 증표: 한 사람에 한 번(점수 bt_shard4 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="잠긴 기계 저장고의 증표",minecraft:lore=["넷째 증표 · 늪","일곱 증표를 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:4b,bt_dungeon:"잠긴 기계 저장고"}] 1',
    'scoreboard players set @s bt_shard4 1', 'title @s times 10 60 20',
    'title @s title {"text":"잠긴 기계 저장고의 증표","color":"light_purple","bold":true}', 'title @s subtitle {"text":"넷째 증표를 얻었다","color":"gray"}',
    'tellraw @s [{"text":"늪 잠긴 기계 저장고의 증표를 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ---------------- 되돌림(= 첫 채우기)
KEYCP = '"minecraft:item_name":"수문지기 열쇠","minecraft:lore":["기계 심장 철문을 연다","이 저장고 안에서만 쓴다"],"minecraft:rarity":"rare","minecraft:custom_data":{bt_d4key:1b}'
R = ['# 4호 되돌림(= 칸을 쓴 뒤 첫 채우기). 처음 = 물 보통, 퍼즐·문·지름길 모두 처음', f'execute unless {BUILT} run return run tellraw @a[tag=bt_dg_log] {{"text":"[bt_dungeon] 4호 칸이 없음(우물 동벽 수문)","color":"gray"}}',
     '# 빠른 고리를 멈춤(안에 사람이 있으면 다음 초에 다시 돎)', 'schedule clear bt_dungeon:d4/fast', 'scoreboard players set #d4_in bt_dg 0',
     '# 문 모두 닫음(물을 맞추기 전에)'] + CLOSEALL + door_set('열쇠', 0) + frogdoor(0)
R += ['# 물 = 보통: 우물 Y49–60 물, Y61–70 빈칸, 사다리 물 맞춤, 잠긴 계단 물']
for y in YS:
    if y <= WL['보통']: R += [c for c in layer_fill(y) if 'ladder' not in c] + [f'setblock {LADX} {y} {SH[3]} minecraft:ladder[facing=north,waterlogged=true]']
    else: R += [f'fill {SH[0]} {y} {SH[2]} {SH[1]} {y} {SH[3]} minecraft:cave_air replace minecraft:water', f'setblock {LADX} {y} {SH[3]} minecraft:ladder[facing=north,waterlogged=false]']
R += [f'fill {WB[0]} {y} {WB[1]} {WB[2]} {y} {WB[3]} minecraft:water replace minecraft:water' for y in range(WELL_Y[0], WELL_Y[1] + 1)]
R += ['scoreboard players set #d4_y bt_dg 60', 'scoreboard players set #d4_t bt_dg 60', 'scoreboard players set #d4_lvl bt_dg 1', 'scoreboard players set #d4_wt bt_dg 0']
R += door_set('홀', 1) + lamps(1)
R += ['# ① 관 판 처음 방향, 단추·배수구'] + [f'scoreboard players set #d4_r{i} bt_dg {START[i]}' for i in range(6)] + [f'setblock {cx} {cy} {PZ + 1} minecraft:{BTN}' for (cx, cy) in TL] + [f'setblock {P(DV["배수구"])} minecraft:{PIPE}', 'scoreboard players set #d4_pipe bt_dg 0', 'function bt_dungeon:d4/pipe', 'scoreboard players set #d4_pipe bt_dg 0']
R += ['# ③ 레버 올림, 개구리불 끔'] + [f'setblock {P(p)} minecraft:{LEVST}' for p in LEVERS.values()] + [frog_set(n, 0) for n in ORDER] + ['scoreboard players set #d4_frog bt_dg 0', 'scoreboard players set #d4_ph bt_dg 0']
F1 = DV['층'][0]
R += ['# ② 흘림잎 바로 세움'] + [f'setblock {x} {F1} {z} minecraft:{DV["흘림잎상태"]}' for (x, z) in DV['흘림잎']]
R += ['# 지름길: 홀 다락문·심장 물기둥 다락문·레버, 열쇠'] + trap + [f'setblock {P(DV["심장레버"])} minecraft:{DV["심장레버상태"]}', f'setblock {P(DV["물기둥다락"])} minecraft:{DV["물기둥다락상태"]}', 'scoreboard players set #d4_vh bt_dg 0', 'scoreboard players set #d4_key bt_dg 0']
R.append('# 상자 다시 채움')
for c in C['상자']:
    if c.get('표'): R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{LootTable:\"{c['표']}\"}}"]; continue
    its = ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}' + (f',components:{{{KEYCP if cp == "KEY" else cp}}}' if cp else '') + '}' for i, iid, n, cp in c['Items'])
    R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[{its}]}}"]
R.append('# 표지')
for s in C['표지']:
    R += [f"setblock {s['x']} {s['y']} {s['z']} minecraft:air", f"setblock {s['x']} {s['y']} {s['z']} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(f'"{t}"' for t in s['글']) + ']},is_waxed:1b}']
R += [f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V1N}]', f'kill @e[type=item,{V2}]', 'scoreboard players set #d4_dirty bt_dg 0', 'scoreboard players set #d4_idle bt_dg 0', 'scoreboard players set #d4_fresh bt_dg 1',
      'scoreboard players add #d4_count bt_dg 1', 'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 4호 잠긴 기계 저장고를 처음 상태로 되돌림","color":"gray"}']
W('d4/reset', R)
W('now4', ['# 관리자: 4호를 바로 되돌림(안에 사람이 있어도 함. 우물에 사람이 있으면 물이 다시 참)', 'function bt_dungeon:d4/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard4 dummy'] + [f'scoreboard players add #d4_{k} bt_dg 0' for k in ('new', 'dirty', 'idle', 'count', 'trap', 'frog', 'pipe', 'ph', 'wt', 'key', 'vh', 'lvl')]
           + ['execute unless score #d4_y bt_dg matches -64.. run scoreboard players set #d4_y bt_dg 60', 'execute unless score #d4_t bt_dg matches -64.. run scoreboard players set #d4_t bt_dg 60'],
           off=['schedule clear bt_dungeon:d4/fast'],
           loop=['# 4호: 칸을 쓴 뒤 청크가 불러와지면 저절로 첫 채우기(칸이 없으면 아무것도 안 함)', 'function bt_dungeon:d4/check'])
json.dump(ADD, open(HERE / 'd4/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('되돌림 줄', len(R), '함수', len(list(OUTF.rglob('*.mcfunction'))))
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '4 폴더 안에만 합침'
    if T.exists(): shutil.rmtree(T)
    shutil.copytree(HERE.parent / '바탕/bt_dungeon', T); TF = T / 'data/bt_dungeon/function'
    shutil.copytree(OUTF, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd4_' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
