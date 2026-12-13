r"""16-0 던전4 데이터팩 함수 만들기. 공용 bt_dungeon·다른 던전 파일은 고치지 않는다.
python -I -X utf8 만들기4.py                 → d4/function/{d4/**, now4.mcfunction}, d4/더할줄.json(load·loop·off 에 더할 줄)
python -I -X utf8 만들기4.py 합치기 <대상> [모의]  → 공용 bt_dungeon(던전옮김 판) 을 <대상> 으로 복사하고 d4 를 더함(대상은 던전4 폴더 안만: 시험 서버용).
   '모의' = 사람 대신 tag=sim 갑옷 거치대를 '안에 있는 사람'으로 셈(사람 없는 시험 서버용). 정본에는 쓰지 않는다.
켬 표시 대신 '못 바닥 철문 칸이 있는가'로 칸을 쓴 세계인지 가린다(칸을 쓰기 전에는 아무것도 안 함)."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
SIM = len(sys.argv) > 3 and sys.argv[3] == '모의'
OUTF = HERE / ('d4_모의' if SIM else 'd4') / 'function'; (OUTF / 'd4/tile').mkdir(parents=True, exist_ok=True)
C = json.load(open(HERE / '던전4_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전4_장치.json', encoding='utf8'))
CELL = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
def W(n, L): (OUTF / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
def P(p): return ' '.join(map(str, p))
def up(p): return (p[0], p[1] + 1, p[2])
V1 = 'x=1812,y=53,z=4389,dx=46,dy=26,dz=35'      # Y53–79: 던전 전부(지면 Y81 위를 걷는 사람은 안 셈)
V2 = 'x=1837,y=74,z=4413,dx=2,dy=10,dz=10'       # 입구 계단 1·문집 안
LAST = 'x=1843,y=56,z=4390,dx=13,dy=5,dz=9'      # 가라앉은 저장고
B4 = 'x=1812,y=53,z=4389,dx=12,dy=18,dz=22'      # ④ 물기둥 굴(숨·불 견딤)
BF = 'x=1841,y=65,z=4389,dx=17,dy=8,dz=9'        # ③ 개구리불 방
BC = 'x=1841,y=60,z=4399,dx=17,dy=13,dz=12'      # ① 조종실·못
def PL(box): return f'@e[type=armor_stand,tag=sim,{box}]' if SIM else f'@a[{box},gamemode=!spectator]'
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(1812 >> 4, (1858 >> 4) + 1) for cz in range(4389 >> 4, (4426 >> 4) + 1))
DP = tuple(DV['문못']); DF = tuple(DV['문3']); BUILT = f'block {P(DP)} minecraft:iron_door'
LEV, TRAP = DV['지름레버'], DV['다락문']
POOL = DV['못']; PB = f'{POOL[0]} {{y}} {POOL[2]} {POOL[3]} {{y}} {POOL[5]}'
def say(box, t, c='aqua'): return f'title {PL(box) if not SIM else "@a[" + box + "]"} actionbar {{"text":"{t}","color":"{c}"}}'
# ---------------- 검사(20틱마다)
W('d4/check', [
    '# 4호: 청크가 처음 불러와지면 한 번 채움 / 안에 사람 → 손댄 표시·시간 0·빠른 고리 / 비면 시간 +1초 / 다 지나면 되돌림',
    f'execute if score #d4_new bt_dg matches 0 {CH} if {BUILT} run function bt_dungeon:d4/first',
    'scoreboard players set #d4_in bt_dg 0',
    f'execute if entity {PL(V1)} run scoreboard players set #d4_in bt_dg 1', f'execute if entity {PL(V2)} run scoreboard players set #d4_in bt_dg 1',
    'execute if score #d4_in bt_dg matches 1 run scoreboard players set #d4_dirty bt_dg 1',
    'execute if score #d4_in bt_dg matches 1 run scoreboard players set #d4_idle bt_dg 0',
    'execute if score #d4_in bt_dg matches 1 run scoreboard players set #d4_fresh bt_dg 0',
    'execute if score #d4_in bt_dg matches 1 run schedule function bt_dungeon:d4/fast 2t replace',
    f'execute if score #d4_in bt_dg matches 1 as {PL(LAST)} unless score @s bt_shard4 matches 1.. run function bt_dungeon:d4/shard',
    '# ④ 물기둥 굴: 숨 막힘·마그마 데임 없음(틀린 관을 골라도 다치지 않게)',
    f'effect give @a[{B4}] minecraft:water_breathing 6 0 true', f'effect give @a[{B4}] minecraft:fire_resistance 6 0 true',
    '# 지름길 다락문: 레버를 당긴 뒤 10초면 저절로 닫힘',
    f'execute if block {P(LEV)} minecraft:lever[powered=true] run scoreboard players add #d4_trap bt_dg 1',
    'execute if score #d4_trap bt_dg matches 10.. run function bt_dungeon:d4/trap_close',
    'execute if score #d4_in bt_dg matches 0 if score #d4_dirty bt_dg matches 1 run scoreboard players add #d4_idle bt_dg 1',
    f'execute if score #d4_dirty bt_dg matches 1 if score #d4_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d4/reset',
    '# 되돌린 뒤 늦게 불러와진 떨어진 물건을 사람이 들어올 때까지 치움',
    f'execute if score #d4_fresh bt_dg matches 1 if loaded 1838 60 4405 run kill @e[type=item,{V1}]'])
W('d4/first', ['# 4호 첫 채우기(칸을 쓴 뒤 청크가 처음 불러와질 때 한 번)', 'scoreboard players set #d4_new bt_dg 1', 'function bt_dungeon:d4/reset'])
# ---------------- 빠른 고리(2틱, 안에 사람이 있을 때만)
W('d4/fast', ['# 2틱마다(안에 사람이 있을 때만 이어짐): ③ 개구리불 보여 주기·레버 판정, ① 관 단추, 못 물 빼기',
              'execute if score #d4_in bt_dg matches 1 run schedule function bt_dungeon:d4/fast 2t replace',
              'execute if score #d4_frog bt_dg matches 0..2 run function bt_dungeon:d4/show',
              'execute if score #d4_frog bt_dg matches 0..2 run function bt_dungeon:d4/lever',
              'execute if score #d4_pipe bt_dg matches 0 run function bt_dungeon:d4/btn',
              'execute if score #d4_pipe bt_dg matches 1 run function bt_dungeon:d4/drain'])
FROG = DV['개구리불']; FBK = DV['개구리불블록']; OFF = DV['꺼짐']; ORDER = DV['차례']; LEVERS = {k: tuple(v) for k, v in DV['레버'].items()}; LEVST = DV['레버상태']
def frog_set(n, on): z0, z1 = FROG[n]; return f'fill 1858 69 {z0} 1858 70 {z1} minecraft:{FBK[n] if on else OFF}'
SH = []
for i, n in enumerate(ORDER):
    SH += [f'execute if score #d4_ph bt_dg matches {1 + 10 * i} run {frog_set(n, 1)}', f'execute if score #d4_ph bt_dg matches {1 + 10 * i} run playsound minecraft:block.note_block.chime block @a[{BF}] 1858 69 {FROG[n][0]} 0.6 {[0.8, 1.0, 1.2][i]}',
           f'execute if score #d4_ph bt_dg matches {9 + 10 * i} run {frog_set(n, 0)}']
W('d4/show', ['# ③ 동쪽 벽 개구리불이 초록 → 분홍 → 노랑 차례로 0.8초씩 켜짐, 쉬었다 되풀이(한 바퀴 4.5초)', 'scoreboard players add #d4_ph bt_dg 1',
              'execute if score #d4_ph bt_dg matches 45.. run scoreboard players set #d4_ph bt_dg 0'] + SH)
def lv(n, on): return f'block {P(LEVERS[n])} minecraft:lever[powered={"true" if on else "false"}]'
L = ['# ③ 레버 판정: 맞는 차례(초록 → 분홍 → 노랑)면 한 단계씩, 다른 레버·차례 틀림 → 모두 올림', 'scoreboard players set #d4_bad bt_dg 0',
     f'execute if score #d4_frog bt_dg matches 2 if {lv(ORDER[0], 1)} if {lv(ORDER[1], 1)} if {lv(ORDER[2], 1)} run function bt_dungeon:d4/frog_ok',
     f'execute if score #d4_frog bt_dg matches 1 if {lv(ORDER[0], 1)} if {lv(ORDER[1], 1)} run function bt_dungeon:d4/frog_step',
     f'execute if score #d4_frog bt_dg matches 0 if {lv(ORDER[0], 1)} run function bt_dungeon:d4/frog_step']
for s in (0, 1, 2):
    for n in LEVERS:
        on = n in ORDER[:s]; L.append(f'execute if score #d4_frog bt_dg matches {s} if {lv(n, not on)} run scoreboard players set #d4_bad bt_dg 1')
L.append('execute if score #d4_bad bt_dg matches 1 run function bt_dungeon:d4/frog_bad'); W('d4/lever', L)
W('d4/frog_step', ['scoreboard players add #d4_frog bt_dg 1', f'playsound minecraft:block.note_block.bell block @a[{BF}] 1849 68 4391 0.8 1.2',
                   f'title @a[{BF}] actionbar [{{"text":"맞았다 ","color":"green"}},{{"score":{{"name":"#d4_frog","objective":"bt_dg"}},"color":"green"}},{{"text":" / 3","color":"green"}}]'])
W('d4/frog_bad', ['# 틀림: 레버 다섯을 모두 올림', 'scoreboard players set #d4_frog bt_dg 0'] + [f'setblock {P(p)} minecraft:{LEVST}' for p in LEVERS.values()]
  + [f'playsound minecraft:block.note_block.bass block @a[{BF}] 1849 68 4391 1 0.6', f'title @a[{BF}] actionbar {{"text":"차례가 틀렸다 — 레버가 모두 올라갔다","color":"red"}}'])
W('d4/frog_ok', ['# ③ 풀림: 개구리불 셋 켜 둠, 철문 엶', 'scoreboard players set #d4_frog bt_dg 3'] + [frog_set(n, 1) for n in ORDER]
  + [f'setblock {P(up(DF))} minecraft:{DV["문3상태"][1].replace("open=false", "open=true")}', f'setblock {P(DF)} minecraft:{DV["문3상태"][0].replace("open=false", "open=true")}',
     f'playsound minecraft:block.iron_door.open block @a[{BF}] {P(DF)} 1 1', f'playsound minecraft:entity.player.levelup block @a[{BF}] {P(DF)} 0.6 1.4',
     f'title @a[{BF}] actionbar {{"text":"철문이 열렸다 → 수문 조종실","color":"gold"}}'])
# ① 관 판
TL = [tuple(t) for t in DV['관']]; SOL, START = DV['관정답'], DV['관처음']; BG, PIPE, WET = DV['관배경'], DV['관블록'], DV['젖음']
ARM = [(0, 1), (1, 0), (0, -1), (-1, 0)]; IN = [3, 0, 3, 2, 3, 0]; OUT = [2, 1, 0, 1, 2, 1]
def has(a): return sorted({a, (a - 1) % 4})            # 팔 a 를 가진 회전값
for i, (cx, cy) in enumerate(TL):
    for r in range(4):
        for w in (0, 1):
            m = WET if w else PIPE; arms = (r, (r + 1) % 4)
            W(f'd4/tile/{i}_{r}{w}', [f'setblock {cx} {cy} 4399 minecraft:{m}'] + [f'setblock {cx + ARM[a][0]} {cy + ARM[a][1]} 4399 minecraft:{m if a in arms else BG}' for a in range(4)])
BTN = DV['단추']
B = ['# ① 단추가 눌렸으면 그 관을 시계 방향으로 90도 돌림(단추는 바로 되돌림)']
for i, (cx, cy) in enumerate(TL): B.append(f'execute if block {cx} {cy} 4400 minecraft:stone_button[powered=true] run function bt_dungeon:d4/rot{i}')
W('d4/btn', B)
for i, (cx, cy) in enumerate(TL):
    W(f'd4/rot{i}', [f'setblock {cx} {cy} 4400 minecraft:{BTN}', f'scoreboard players add #d4_r{i} bt_dg 1', f'execute if score #d4_r{i} bt_dg matches 4.. run scoreboard players set #d4_r{i} bt_dg 0',
                     f'playsound minecraft:block.copper_trapdoor.close block @a[{BC}] {cx} {cy} 4400 1 0.8', 'function bt_dungeon:d4/pipe'])
PP = ['# ① 물통에서 물이 어디까지 닿는지 셈 → 관 칠하기 → 배수구까지 닿으면 풀림'] + [f'scoreboard players set #d4_w{i} bt_dg 0' for i in range(6)] + [f'scoreboard players set #d4_p{i} bt_dg 0' for i in range(6)]
for i in range(6):
    for v in has(IN[i]):
        PP.append(f'execute {"if score #d4_p" + str(i - 1) + " bt_dg matches 1 " if i else ""}if score #d4_r{i} bt_dg matches {v} run scoreboard players set #d4_w{i} bt_dg 1')
    for v in has(OUT[i]): PP.append(f'execute if score #d4_w{i} bt_dg matches 1 if score #d4_r{i} bt_dg matches {v} run scoreboard players set #d4_p{i} bt_dg 1')
for i in range(6):
    for r in range(4):
        for w in (0, 1): PP.append(f'execute if score #d4_r{i} bt_dg matches {r} if score #d4_w{i} bt_dg matches {w} run function bt_dungeon:d4/tile/{i}_{r}{w}')
PP += [f'execute if score #d4_p5 bt_dg matches 1 run setblock {P(DV["배수구"])} minecraft:{WET}', 'execute if score #d4_p5 bt_dg matches 1 run function bt_dungeon:d4/pipe_ok']
W('d4/pipe', PP)
W('d4/pipe_ok', ['scoreboard players set #d4_pipe bt_dg 1', 'scoreboard players set #d4_lv bt_dg 66', 'scoreboard players set #d4_dt bt_dg 0',
                 f'playsound minecraft:block.bubble_column.whirlpool_inside block @a[{BC}] 1850 66 4407 1 0.8', f'title @a[{BC}] actionbar {{"text":"물길이 이어졌다 — 못의 물이 빠진다","color":"aqua"}}'])
DR = ['# ① 못 물을 위층부터 한 층씩(0.6초 간격) 뺌. 사람이 다 나가면 멈췄다가 다시 오면 이어짐', 'scoreboard players add #d4_dt bt_dg 1', 'execute if score #d4_dt bt_dg matches 6.. run function bt_dungeon:d4/drain_step']
W('d4/drain', DR)
DS = ['scoreboard players set #d4_dt bt_dg 0'] + [f'execute if score #d4_lv bt_dg matches {y} run fill {PB.format(y=y)} minecraft:cave_air replace minecraft:water' for y in range(POOL[4], POOL[1] - 1, -1)]
DS += ['scoreboard players remove #d4_lv bt_dg 1', f'playsound minecraft:block.bubble_column.upwards_inside block @a[{BC}] 1850 64 4407 0.7 0.7', f'execute if score #d4_lv bt_dg matches ..{POOL[1] - 1} run function bt_dungeon:d4/drained']
W('d4/drain_step', DS)
W('d4/drained', ['# 물이 다 빠짐 → 못 바닥 철문 엶', 'scoreboard players set #d4_pipe bt_dg 2',
                 f'setblock {P(up(DP))} minecraft:{DV["문못상태"][1].replace("open=false", "open=true")}', f'setblock {P(DP)} minecraft:{DV["문못상태"][0].replace("open=false", "open=true")}',
                 f'playsound minecraft:block.iron_door.open block @a[{BC}] {P(DP)} 1 1', f'title @a[{BC}] actionbar {{"text":"물이 빠졌다 — 못 바닥 서쪽 철문이 열렸다","color":"gold"}}'])
trap = [f'setblock {P(LEV)} minecraft:air', f'setblock {P(LEV)} minecraft:{DV["지름레버상태"]}', f'setblock {P(TRAP)} minecraft:{DV["다락상태"]}', 'scoreboard players set #d4_trap bt_dg 0']
W('d4/trap_close', ['# 지름길 레버 끄고 다락문 닫음'] + trap)
W('d4/shard', [
    '# 4호 조각: 한 사람에 한 번(점수 bt_shard4 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="잠긴 저장고의 조각",minecraft:lore=["넷째 조각 · 늪","일곱 조각을 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:4b,bt_dungeon:"잠긴 저장고"}] 1',
    'scoreboard players set @s bt_shard4 1', 'title @s times 10 60 20',
    'title @s title {"text":"잠긴 저장고의 조각","color":"light_purple","bold":true}', 'title @s subtitle {"text":"넷째 조각을 얻었다","color":"gray"}',
    'tellraw @s [{"text":"늪 잠긴 기계 저장고의 조각을 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ---------------- 되돌림(= 첫 채우기)
R = ['# 4호 되돌림(= 칸을 쓴 뒤 첫 채우기). 칸을 쓰지 않은 세계면 아무것도 안 함',
     f'execute unless {BUILT} run return run tellraw @a[tag=bt_dg_log] {{"text":"[bt_dungeon] 4호 칸이 없음(못 바닥 철문)","color":"gray"}}',
     '# 빠른 고리를 멈춤(안에 사람이 있으면 다음 초에 다시 돎). 안 멈추면 되돌린 뒤 개구리불 하나가 켜져 남음(서버 시험)', 'schedule clear bt_dungeon:d4/fast', 'scoreboard players set #d4_in bt_dg 0',
     '# 문 둘 닫음(못을 채우기 전에)'] + [f'setblock {P(up(p))} minecraft:{s[1]}' for p, s in ((DF, DV['문3상태']), (DP, DV['문못상태']))] + [f'setblock {P(p)} minecraft:{s[0]}' for p, s in ((DF, DV['문3상태']), (DP, DV['문못상태']))]
R += ['# ① 못 다시 채움(근원 물)'] + [f'fill {PB.format(y=y)} minecraft:water replace minecraft:cave_air' for y in range(POOL[1], POOL[4] + 1)] + [f'fill {PB.format(y=y)} minecraft:water replace minecraft:air' for y in range(POOL[1], POOL[4] + 1)] + [f'fill {PB.format(y=y)} minecraft:water replace minecraft:water' for y in range(POOL[1], POOL[4] + 1)]
R += ['# ① 관 판 처음 방향, 단추·배수구'] + [f'scoreboard players set #d4_r{i} bt_dg {START[i]}' for i in range(6)] + [f'setblock {cx} {cy} 4400 minecraft:{BTN}' for (cx, cy) in TL] + [f'setblock {P(DV["배수구"])} minecraft:{PIPE}', 'function bt_dungeon:d4/pipe']
R += ['scoreboard players set #d4_pipe bt_dg 0', 'scoreboard players set #d4_lv bt_dg 66', 'scoreboard players set #d4_dt bt_dg 0']
R += ['# ③ 레버 올림, 개구리불 끔'] + [f'setblock {P(p)} minecraft:{LEVST}' for p in LEVERS.values()] + [frog_set(n, 0) for n in ORDER] + ['scoreboard players set #d4_frog bt_dg 0', 'scoreboard players set #d4_ph bt_dg 0']
R += ['# ② 흘림잎 바로 세움'] + [f'setblock {x} 66 {z} minecraft:big_dripleaf[facing=south,tilt=none,waterlogged=false]' for (x, z) in DV['흘림잎']]
R += ['# 지름길'] + trap
R.append('# 상자 다시 채움')
for c in C['상자']:
    if c.get('표'): R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{LootTable:\"{c['표']}\"}}"]; continue
    its = ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}' + (f',components:{{{cp}}}' if cp else '') + '}' for i, iid, n, cp in c['Items'])
    R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[{its}]}}"]
R.append('# 표지')
for s in C['표지']:
    R += [f"setblock {s['x']} {s['y']} {s['z']} minecraft:air", f"setblock {s['x']} {s['y']} {s['z']} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(f'"{t}"' for t in s['글']) + ']},is_waxed:1b}']
R += [f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V2}]', 'scoreboard players set #d4_dirty bt_dg 0', 'scoreboard players set #d4_idle bt_dg 0', 'scoreboard players set #d4_fresh bt_dg 1',
      'scoreboard players add #d4_count bt_dg 1', 'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 4호 잠긴 기계 저장고를 처음 상태로 되돌림","color":"gray"}']
W('d4/reset', R)
W('now4', ['# 관리자: 4호를 바로 되돌림(안에 사람이 있어도 함. 못에 사람이 있으면 물이 다시 참)', 'function bt_dungeon:d4/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard4 dummy'] + [f'scoreboard players add #d4_{k} bt_dg 0' for k in ('new', 'dirty', 'idle', 'count', 'trap', 'frog', 'pipe', 'ph', 'dt')] + ['execute unless score #d4_lv bt_dg matches -64.. run scoreboard players set #d4_lv bt_dg 66'],
           off=['schedule clear bt_dungeon:d4/fast'],
           loop=['# 4호: 칸을 쓴 뒤 청크가 불러와지면 저절로 첫 채우기(칸이 없으면 아무것도 안 함)', 'function bt_dungeon:d4/check'])
if not SIM: json.dump(ADD, open(HERE / 'd4/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('되돌림 줄', len(R), '함수', len(list(OUTF.rglob('*.mcfunction'))), '모의' if SIM else '')
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '던전4 폴더 안에만 합침'
    shutil.copytree(HERE.parent / '던전옮김/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'
    shutil.copytree(OUTF, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd4_' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
