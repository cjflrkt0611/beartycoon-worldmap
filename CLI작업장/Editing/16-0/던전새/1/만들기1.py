r"""16-0 던전새 1호 판정·되돌림 함수 만들기(바탕 팩은 고치지 않음).
python -I -X utf8 만들기1.py              → d1/function/{d1/*.mcfunction, now1.mcfunction}, d1/더할줄.json
python -I -X utf8 만들기1.py 합치기 <대상>  → 바탕 bt_dungeon 을 <대상>(이 폴더 안만)으로 복사하고 d1 을 더함(시험 서버용)
제단·마지막 보물방 함수(던전모음 d1/altar*·crown)를 옮겨 넣고 '조각'→'증표'. 칸이 아직 없으면(우물 바닥 표식 블록이 없으면) 아무것도 안 함."""
import json, sys, shutil, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parents[1]; F = HERE / 'd1/function'; (F / 'd1').mkdir(parents=True, exist_ok=True)
for f in (F / 'd1').glob('*.mcfunction'): f.unlink()                              # 다시 만들 때 옛 이름이 남지 않게(이 폴더 안 산출물만)
C = json.load(open(HERE / '던전새1_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전새1_장치.json', encoding='utf8'))
OLDF = E / '던전모음/bt_dungeon/data/bt_dungeon/function/d1'; ALTJ = json.load(open(E / '던전모음/제단_함수.json', encoding='utf8'))
N = {}
FS = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8'); N[n] = len(L)
def P(p): return ' '.join(map(str, p[:3]))
def sc(n, v): return f'scoreboard players set #d1_{n} bt_dg {v}'
def m(n, r): return f'score #d1_{n} bt_dg matches {r}'
NS = 'gamemode=!spectator'
V1 = 'x=3628,y=21,z=2434,dx=88,dy=39,dz=84'          # 굴 전체 Y21–60(위 땅은 Y64 이상)
V2 = 'x=3640,y=52,z=2519,dx=4,dy=11,dz=14'           # 입구 계단(문지방 바깥 Y65 는 뺌)
V3 = 'x=3680,y=23,z=2519,dx=20,dy=11,dz=37'          # 일곱 증표 제단·마지막 보물방
FIN = 'x=3661,y=24,z=2442,dx=23,dy=6,dz=16'
WELL = 'x=3677,y=24,z=2473,dx=10,dy=35,dz=10'        # 우물 기둥(떨어져도 안 다침)
SHAFT = 'x=3661,y=24,z=2455,dx=2,dy=28,dz=2'
PAD = 'x=3661,y=24,z=2455,dx=2,dy=0,dz=2'
CRK = 'x=3655,y=52,z=2497,dx=2,dy=0,dz=2'
BTB = 'x=3699,y=53,z=2493,dx=12,dy=5,dz=12'
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(3627 >> 4, (3722 >> 4) + 1) for cz in range(2433 >> 4, (2556 >> 4) + 1))
MK = DV['표식']; MKP = P(MK['p'])
def say(sel, txt, col='yellow'): return f'title {sel} actionbar {{"text":"{txt}","color":"{col}"}}'
def snd(s, p=1, at=None, vol=1): return f'playsound minecraft:{s} block @a[{V1}] {at or "~ ~ ~"} {vol} {p}'
def door(k, st):
    d = DV['문'][k]; x, y, z = d['p']; return [f'setblock {x} {y + i} {z} minecraft:{d[st][i]}' for i in (0, 1)]
def comp(s):
    out = []; dep = 0; q = False; cur = ''
    for ch in s:
        if ch == '"': q = not q
        if not q: dep += (ch in '[{') - (ch in ']}')
        if ch == ',' and dep == 0 and not q: out.append(cur); cur = ''
        else: cur += ch
    return ','.join(o.split('":', 1)[0].strip('"') + '=' + o.split('":', 1)[1] for o in out + [cur])
BOX = {c['키']: c for c in C['상자']}
KEYP = '*[minecraft:custom_data~{bt_k1:1b}]'
def slot(c): i, it, n, cp = c['Items'][0]; return f"item replace block {P((c['x'], c['y'], c['z']))} container.{i} with {it}[{comp(cp)}] {n}"
def JOS(s):  # '조각' → '증표'(조사 맞춤)
    for a, b in (('조각을', '증표를'), ('조각이', '증표가'), ('조각은', '증표는'), ('조각', '증표')): s = s.replace(a, b)
    return s
# ------------------------------------------------ 1초마다
L = ['# 1호 지하 왕묘: 20틱마다(공용 loop 가 부름). 칸이 아직 없으면(우물 바닥 표식 블록 없음) 아무것도 안 함',
     f'execute unless loaded {MKP} run {sc("here", 0)}',
     f'execute if loaded {MKP} store success score #d1_here bt_dg if block {MKP} minecraft:{MK["블록"]}',
     f'execute if {m("here", 1)} if {m("new", 0)} {CH} run function bt_dungeon:d1/first',
     sc('in', 0)] + [f'execute if entity @a[{v},{NS}] run {sc("in", 1)}' for v in (V1, V2, V3)] + [
     f'execute if {m("here", 0)} run {sc("in", 0)}'] + [f'execute if {m("here", 1)} run tag @a[{v},{NS}] add bt_d1_in' for v in (V1, V2, V3)] + [
     f'execute if {m("in", 1)} run function bt_dungeon:d1/inside',
     '# 왕묘를 나간 사람: 왕묘의 물건(열쇠)만 사라지고 낙하 보호·승강기 풂',
     f'execute as @a[tag=bt_d1_in] unless entity @s[{V1}] unless entity @s[{V2}] unless entity @s[{V3}] run function bt_dungeon:d1/leave',
     f'execute if {m("here", 1)} if {m("dr", "1..15")} run function bt_dungeon:d1/drain',
     f'execute if {m("in", 0)} if {m("dirty", 1)} run scoreboard players add #d1_idle bt_dg 1',
     f'execute if {m("dirty", 1)} if score #d1_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d1/reset',
     '# 되돌린 뒤 늦게 불러와진 떨어진 물건·옛 액자를 사람이 들어올 때까지 치움',
     f'execute if {m("fresh", 1)} if loaded 3705 55 2499 as @e[type=item_frame,{BTB}] unless score @s bt_dg = #d1_count bt_dg run function bt_dungeon:d1/frame_old',
     f'execute if {m("fresh", 1)} if loaded 3705 55 2499 run kill @e[type=item_frame,x=3707,y=24,z=2516,dx=14,dy=6,dz=3]',
     f'execute if {m("fresh", 1)} if {m("here", 1)} run kill @e[type=item,{V1}]',
     'function bt_dungeon:d1/altar']
W('d1/check', L)
SL = DV['문']['sl']['p']; ZSL = f'x={SL[0] - 3},y={SL[1]},z={SL[2] - 1},dx=3,dy=1,dz=2'
FRAMES = C['액자']
ins = ['# 안에 사람이 있을 때 1초마다', sc('dirty', 1), sc('idle', 0), sc('fresh', 0), 'schedule function bt_dungeon:d1/fast 1t replace',
       f'execute as @a[{FIN},{NS}] unless score @s bt_shard1 matches 1.. run function bt_dungeon:d1/shard',
       '# 푼 문·연 지름길은 되돌림까지 열린 채(누가 레버를 내려도 다시 엶)']
for k, s in (('gate', 'bell'), ('sl', 'sl'), ('fin', 'pfin')):
    ins.append(f'execute if {m(s, 1)} unless block {P(DV["문"][k]["p"])} minecraft:iron_door[open=true] run function bt_dungeon:d1/door_{k}')
    W(f'd1/door_{k}', [f'# 문 {k} 엶'] + door(k, '열림') + [f'execute positioned {P(DV["문"][k]["p"])} run ' + snd('block.iron_door.open')])
LT = DV['승강기']; LIFTC = LT['덮개'][4]
ins += [f'execute if {m("lift", 1)} unless block {P(LIFTC)} minecraft:iron_trapdoor[open=true] run function bt_dungeon:d1/lift_open',
        '# 레버: 수문(물 빠짐 시작), 사슬 승강기',
        f'execute if {m("dr", 0)} if block {P(DV["수문레버"])} minecraft:lever[powered=true] run function bt_dungeon:d1/drain_start',
        f'execute if {m("lift", 0)} if block {P(LT["레버"])} minecraft:lever[powered=true] run function bt_dungeon:d1/lift_on',
        '# 묘지기 열쇠: 상자에 없으면 다시 채움(여럿이 와도 안 막힘. 나가면 사라짐)',
        f"execute unless items block {P((BOX['key']['x'], BOX['key']['y'], BOX['key']['z']))} container.* {KEYP} run {slot(BOX['key'])}",
        f'execute if {m("sl", 0)} as @a[{ZSL},{NS}] if items entity @s container.* {KEYP} run function bt_dungeon:d1/open_sl',
        f'execute if {m("sl", 0)} as @a[{ZSL},{NS}] if items entity @s weapon.offhand {KEYP} run function bt_dungeon:d1/open_sl',
        f'execute if {m("sl", 0)} as @a[{ZSL},{NS}] unless items entity @s container.* {KEYP} unless items entity @s weapon.offhand {KEYP} run ' + say('@s', '잠긴 문. 묘지기 열쇠가 있어야 한다(2층 사제 숙소)', 'red'),
        '# ① 종지기 탑 액자 넷: 화살이 모두 위(회전 7)면 종이 울리고 우물 덧문이 열림',
        f'execute if {m("bell", 0)} store result score #d1_fr bt_dg if entity @e[type=item_frame,tag=bt_d1f,{BTB},nbt={{ItemRotation:7b}}]',
        f'execute if {m("bell", 0)} if {m("fr", 4)} run function bt_dungeon:d1/bell',
        f'execute if {m("bell", 0)} if {m("fr", "1..3")} as @a[x=3700,y=52,z=2494,dx=10,dy=7,dz=10,{NS}] run title @s actionbar [{{"text":"종을 보는 화살 ","color":"gold"}},{{"score":{{"name":"#d1_fr","objective":"bt_dg"}},"color":"yellow"}},{{"text":" / 4","color":"gray"}}]']
W('d1/inside', ins)
W('d1/open_sl', ['# 묘지기 열쇠로 봉인된 보물방 엶', sc('sl', 1), say(f'@a[{V1}]', '묘지기 열쇠가 맞았다. 봉인된 보물방이 열렸다', 'green'), f'execute positioned {P(SL)} run ' + snd('block.note_block.chime', 1.2), 'function bt_dungeon:d1/door_sl'])
W('d1/bell', ['# 종이 울림 → 우물 덧문 열림', sc('bell', 1), f'execute positioned {P(DV["종"])} run playsound minecraft:block.bell.use block @a[{V1}] ~ ~ ~ 3 0.8',
              f'schedule function bt_dungeon:d1/bell2 20t replace', f'title @a[{V1}] times 10 50 15', f'title @a[{V1}] subtitle {{"text":"우물 다리의 덧문이 열렸다","color":"gray"}}', f'title @a[{V1}] title {{"text":"종이 울린다","color":"gold"}}', 'function bt_dungeon:d1/door_gate'])
W('d1/bell2', [f'execute positioned {P(DV["종"])} run playsound minecraft:block.bell.use block @a[{V1}] ~ ~ ~ 3 0.7', f'execute positioned {P(DV["종"])} run playsound minecraft:block.bell.resonate block @a[{V1}] ~ ~ ~ 2 0.8'])
LIFT9 = LT['덮개']
W('d1/lift_open', ['# 사슬 승강기 덮개 아홉 엶'] + [f'setblock {P(p)} minecraft:{LT["열림"]}' for p in LIFT9])
W('d1/lift_on', ['# 묘실 레버 → 사슬 승강기 켬(되돌림까지)', sc('lift', 1), 'function bt_dungeon:d1/lift_open', f'execute positioned 3662 25 2456 run ' + snd('block.chain.place', .6), f'execute positioned 3662 25 2456 run ' + snd('block.iron_trapdoor.open', .7),
    say(f'@a[{FIN}]', '사슬이 풀렸다. 발판 위에 서면 1층 대회랑 곁방으로 올라간다', 'green')])
WL = DV['우물']; WC3 = lambda y: f'{WL["가운데"][0]} {y} {WL["가운데"][1]}'; WX = [p[0] for p in WL['물']]; WZ = [p[2] for p in WL['물']]; BXW = (min(WX), max(WX), min(WZ), max(WZ))
W('d1/drain_start', ['# 수문 레버 → 우물 바닥 물 빼기 시작(1초에 한 층, 15초)', sc('dr', 1), say(f'@a[{V1}]', '수문이 열렸다. 우물 바닥의 물이 빠진다', 'aqua'), f'execute positioned {P(DV["수문레버"])} run ' + snd('block.iron_door.open', .6),
    f'execute positioned {WC3(32)} run playsound minecraft:block.water.ambient block @a[{V1}] ~ ~ ~ 2 0.6'])
dr = ['# 우물 물 한 층씩 빼기(위에서부터)']
for k in range(1, 16):
    y = 39 - k; lad = [p for p in WL['사다리'] if p[1] == y]
    dr += [f'execute if {m("dr", k)} run fill {BXW[0]} {y} {BXW[2]} {BXW[1]} {y} {BXW[3]} minecraft:air replace minecraft:water'] + [f'execute if {m("dr", k)} run setblock {P(p)} minecraft:ladder[facing=west,waterlogged=false]' for p in lad]
dr += [f'execute positioned {WC3(30)} run playsound minecraft:item.bucket.empty block @a[{V1}] ~ ~ ~ 1.5 0.6', 'scoreboard players add #d1_dr bt_dg 1', f'execute if {m("dr", 16)} run function bt_dungeon:d1/gates_open']
W('d1/drain', dr)
GA = WL['수문']
W('d1/gates_open', ['# 물이 다 빠짐 → 우물 바닥 수문 둘이 열림'] + [f'fill {min(p[0] for p in g)} {min(p[1] for p in g)} {min(p[2] for p in g)} {max(p[0] for p in g)} {max(p[1] for p in g)} {max(p[2] for p in g)} minecraft:air' for g in GA.values()]
   + [f'execute positioned {WC3(25)} run ' + snd('block.piston.contract', .5, None, 2), f'title @a[{V1}] actionbar {{"text":"우물 바닥의 수문 둘이 열렸다. 사다리로 내려가라","color":"green"}}'])
# ------------------------------------------------ 틱마다(안에 사람이 있을 때만)
BT = DV['단추']
fast = ['# 안에 사람이 있는 동안 틱마다', f'execute if {m("in", 1)} run schedule function bt_dungeon:d1/fast 1t replace',
        '# 무너진 예배실: 금 간 바닥에 서면 꺼짐(밑은 사제 숙소 물웅덩이)', f'execute if {m("crk", 0)} if entity @a[{CRK},{NS}] run function bt_dungeon:d1/collapse',
        '# 떨어져도 안 다침: 우물 기둥·승강기 굴', f'execute as @a[{WELL},tag=!bt_d1_fall] run function bt_dungeon:d1/fall_on', f'execute as @a[{SHAFT},tag=!bt_d1_fall] run function bt_dungeon:d1/fall_on',
        f'execute as @a[tag=bt_d1_fall] unless entity @s[{WELL}] unless entity @s[{SHAFT}] run function bt_dungeon:d1/fall_off',
        '# 사슬 승강기: 켜진 뒤 발판에 서면 위로', f'execute if {m("lift", 1)} as @a[{PAD},{NS},tag=!bt_d1_up] run function bt_dungeon:d1/lift_go',
        'effect give @a[tag=bt_d1_up] minecraft:levitation 1 5 true', f'execute as @a[tag=bt_d1_up,x=3661,y=50.5,z=2455,dx=2,dy=4,dz=2] run function bt_dungeon:d1/lift_top',
        f'execute as @a[tag=bt_d1_up] unless entity @s[x=3660,y=23,z=2454,dx=4,dy=33,dz=4] run function bt_dungeon:d1/lift_off',
        f'effect give @a[{SHAFT},tag=!bt_d1_up,{NS}] minecraft:slow_falling 2 0 true',
        f'execute if {m("pfin", 0)} run function bt_dungeon:d1/procession']
W('d1/fast', fast)
W('d1/collapse', ['# 바닥이 꺼짐', sc('crk', 1), 'fill 3655 51 2497 3657 51 2499 minecraft:air destroy', f'execute positioned 3656 51 2498 run ' + snd('block.deepslate_tiles.break', .6, None, 2),
                  f'execute positioned 3656 51 2498 run ' + snd('entity.generic.explode', 1.6, None, .4), 'kill @e[type=item,x=3654,y=38,z=2496,dx=4,dy=15,dz=4]', say('@a[x=3649,y=40,z=2491,dx=14,dy=18,dz=14]', '바닥이 꺼졌다! 밑은 사제 숙소', 'red')])
MOD = 'bt_dungeon:d1_fall'
W('d1/fall_on', ['tag @s add bt_d1_fall', f'attribute @s minecraft:fall_damage_multiplier modifier remove {MOD}', f'attribute @s minecraft:fall_damage_multiplier modifier add {MOD} -1 add_multiplied_total'])
W('d1/fall_off', ['tag @s remove bt_d1_fall', f'attribute @s minecraft:fall_damage_multiplier modifier remove {MOD}'])
W('d1/lift_go', ['tag @s add bt_d1_up', 'playsound minecraft:block.chain.step block @s ~ ~ ~ 1 0.6', say('@s', '사슬이 감긴다…', 'gray')])
LD = LT['내림']
W('d1/lift_top', ['# 꼭대기: 곁방 바닥으로 내려놓음', 'tag @s remove bt_d1_up', 'effect clear @s minecraft:levitation', f'tp @s {LD[0] + .5} {LD[1]} {LD[2] + .5}', 'effect give @s minecraft:slow_falling 2 0 true',
                  'playsound minecraft:block.chain.break block @s ~ ~ ~ 1 0.8', say('@s', '1층 대회랑 곁방. 승강기는 이제 오르내릴 수 있다', 'green')])
W('d1/lift_off', ['tag @s remove bt_d1_up', 'effect clear @s minecraft:levitation'])
pro = ['# ③ 순장 회랑 석상 단추: 누른 순간만 셈. 행렬 차례(벽화)대로 넷이면 묘실 문']
for i, b in enumerate(BT):
    pro += [f'execute store success score #d1_bn{i} bt_dg if block {P(b["p"])} minecraft:polished_blackstone_button[powered=true]', f'execute if {m(f"bn{i}", 1)} unless {m(f"bo{i}", 1)} run function bt_dungeon:d1/press{i}', f'scoreboard players operation #d1_bo{i} bt_dg = #d1_bn{i} bt_dg']
    k = b['차례']; SPV = 'x=3642,y=24,z=2442,dx=15,dy=5,dz=28'
    W(f'd1/press{i}', [f'# {b["n"]} 석상(행렬 {k}째)', sc('ok', 0), f'execute if {m("seq", k - 1)} run {sc("ok", 1)}', f'execute if {m("ok", 1)} run scoreboard players add #d1_seq bt_dg 1',
        f'execute if {m("ok", 1)} positioned {P(b["p"])} run ' + snd('block.note_block.chime', [.7, .85, 1.0, 1.2][k - 1]), f'execute if {m("ok", 1)} run ' + say(f'@a[{SPV}]', f'{k}째 {b["n"]} — 맞다', 'green'),
        f'execute if {m("ok", 0)} run {sc("seq", 0)}', f'execute if {m("ok", 0)} positioned {P(b["p"])} run ' + snd('block.note_block.bass', .5), f'execute if {m("ok", 0)} run ' + say(f'@a[{SPV}]', '행렬 차례가 틀렸다. 처음부터(벽화: 2층 순장 행렬 방)', 'red'),
        f'execute if {m("seq", 4)} run function bt_dungeon:d1/open_fin'])
W('d1/procession', pro)
W('d1/open_fin', ['# 순장 행렬이 맞음 → 왕의 묘실 문', sc('pfin', 1), sc('seq', 0), f'title @a[{V1}] actionbar {{"text":"행렬이 맞았다. 왕의 묘실 문이 열렸다","color":"green"}}', 'function bt_dungeon:d1/door_fin'])
W('d1/leave', ['# 왕묘를 나감', 'tag @s remove bt_d1_in', 'function bt_dungeon:d1/fall_off', 'function bt_dungeon:d1/lift_off', 'execute store result score #d1_c bt_dg run clear @s *[minecraft:custom_data~{bt_d1:1b}]',
               f'execute if {m("c", "1..")} run tellraw @s {{"text":"왕묘에서 가져온 묘지기 열쇠가 사라졌다","color":"aqua"}}'])
W('d1/frame_old', ['# 옛 액자 하나 지움(점수 기록도 지움)', 'scoreboard players reset @s bt_dg', 'kill @s'])
W('d1/frame_tag', ['# 새 액자에 이번 되돌림 번호', 'scoreboard players operation @s bt_dg = #d1_count bt_dg'])
# ------------------------------------------------ 증표
W('d1/shard', ['# 1호 증표: 한 사람에 한 번(점수 bt_shard1 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="지하 왕묘의 증표",minecraft:lore=["첫째 증표 · 가운데 들","일곱 증표를 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:1b,bt_dungeon:"지하 왕묘"}] 1',
    'scoreboard players set @s bt_shard1 1', 'title @s times 10 60 20', 'title @s title {"text":"지하 왕묘의 증표","color":"light_purple","bold":true}', 'title @s subtitle {"text":"첫째 증표를 얻었다","color":"gray"}',
    'tellraw @s [{"text":"지하 왕묘의 증표를 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다. 증표는 남쪽 왕의 길 끝 제단에)","color":"gray"}]', 'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ------------------------------------------------ 제단(던전모음 d1 에서 옮김, '조각' → '증표')
for n in ('altar', 'altar_dark', 'altar_open', 'crown'):
    W(f'd1/{n}', [JOS(l) for l in (OLDF / f'{n}.mcfunction').read_text(encoding='utf8').splitlines() if l.strip()])
# ------------------------------------------------ 되돌림
R = ['# 1호 되돌림(첫 채우기도 이것): 문·레버·다락문·승강기·바닥·우물 물·수문·액자·상자·표지·제단·떨어진 물건']
for k in DV['문']: R += door(k, '닫힘')
R += [sc(n, 0) for n in ('bell', 'sl', 'pfin', 'lift', 'dr', 'crk', 'seq', 'fr')] + [sc(f'bo{i}', 0) for i in range(4)]
for nme, (p, st) in DV['레버'].items(): R += [f'setblock {P(p)} minecraft:air', f'setblock {P(p)} minecraft:{st}']
R += [f'setblock {P(DV["다락문"]["p"])} minecraft:{DV["다락문"]["닫힘"]}'] + [f'setblock {P(p)} minecraft:{LT["닫힘"]}' for p in LIFT9]
for k in DV['문']: R += door(k, '닫힘')
R += [f'setblock {P(p)} minecraft:{FS[tuple(p)]}' for p in DV['예배실']['바닥']]
for b in BT: R += [f'setblock {P(b["p"])} minecraft:air', f'setblock {P(b["p"])} minecraft:{FS[tuple(b["p"])]}']
R += ['# 우물: 수문 닫고 물 채움(사다리도 물에 잠김)'] + [f'fill {min(p[0] for p in g)} {min(p[1] for p in g)} {min(p[2] for p in g)} {max(p[0] for p in g)} {max(p[1] for p in g)} {max(p[2] for p in g)} minecraft:{WL["수문블록"]}' for g in GA.values()]
COLS = {}
for x_, y_, z_ in WL['물']: COLS.setdefault((x_, z_), []).append(y_)
R += [f'fill {x_} {min(v)} {z_} {x_} {max(v)} {z_} minecraft:water' for (x_, z_), v in sorted(COLS.items())] + [f'setblock {P(p)} minecraft:ladder[facing=west,waterlogged=true]' for p in WL['사다리'] if p[1] < 39]
R += ['# ① 액자 넷: 있던 것 지우고 처음 방향으로', 'scoreboard players add #d1_count bt_dg 1', f'execute as @e[type=item_frame,{BTB}] run function bt_dungeon:d1/frame_old']
for fr in FRAMES:
    x, y, z = fr['p']; R.append(f'summon minecraft:item_frame {x + .5} {y + .5} {z + .5} {{Tags:["bt_d1f"],Facing:{fr["Facing"]}b,Item:{{id:"minecraft:arrow",count:1}},ItemRotation:{fr["처음"]}b,Invulnerable:1b}}')
R += [f'execute as @e[type=item_frame,tag=bt_d1f,{BTB}] unless score @s bt_dg matches 1.. run function bt_dungeon:d1/frame_tag']
for c in C['상자']:
    its = ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}' + (f',components:{{{cp}}}' if cp else '') + '}' for i, iid, n, cp in c['Items'])
    nb = f'LootTable:"{c["보물표"]}"' if c.get('보물표') else f'Items:[{its}]'
    R += [f"setblock {P((c['x'], c['y'], c['z']))} minecraft:air", f"setblock {P((c['x'], c['y'], c['z']))} minecraft:{c['상태']}{{{nb}}}"]
for s in C['표지']:
    gl = ',color:"yellow",has_glowing_text:1b' if s.get('색') == 'yellow' else ''
    R += [f"setblock {P((s['x'], s['y'], s['z']))} minecraft:air", f"setblock {P((s['x'], s['y'], s['z']))} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(json.dumps(t, ensure_ascii=False) for t in s['글']) + f']{gl}}},is_waxed:1b}}']
R += [JOS(l) for l in ALTJ['reset']]
R += [f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V2}]', f'kill @e[type=item,{V3}]'] + [sc(n, v) for n, v in (('dirty', 0), ('idle', 0), ('fresh', 1))] + ['tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 1호 지하 왕묘를 처음 상태로 되돌림","color":"gray"}']
W('d1/reset', R)
W('d1/first', ['# 1호 첫 채우기(새 칸에서 한 번만): 옛 액자 넷 치우고 처음 상태', sc('new', 1), 'kill @e[type=item_frame,x=3707,y=24,z=2516,dx=14,dy=6,dz=3]', 'function bt_dungeon:d1/reset'])
W('now1', ['# 관리자: 1호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함)', 'function bt_dungeon:d1/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard1 dummy', 'scoreboard objectives add bt_final dummy', '# 1호 새 칸(던전새): 옛 #d1_new 가 1 이어도 한 번 다시 첫 채우기',
                 'execute unless score #d1_ver bt_dg matches 2 run scoreboard players set #d1_new bt_dg 0', 'scoreboard players set #d1_ver bt_dg 2']
           + [f'scoreboard players add #d1_{n} bt_dg 0' for n in ('new', 'here', 'in', 'dirty', 'idle', 'fresh', 'count', 'gate', 'bell', 'sl', 'pfin', 'lift', 'dr', 'crk', 'seq')],
           off=['schedule clear bt_dungeon:d1/fast', 'schedule clear bt_dungeon:d1/bell2'], loop=['function bt_dungeon:d1/check'])
json.dump(ADD, open(HERE / 'd1/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
calls = {c for f in F.rglob('*.mcfunction') for c in re.findall(r'function bt_dungeon:([\w/]+)', f.read_text(encoding='utf8'))}
have = {str(f.relative_to(F)).replace('\\', '/')[:-11] for f in F.rglob('*.mcfunction')}
print('함수', len(N), '되돌림 줄', len(R), '없는 함수 부름', sorted(calls - have - {'loop'}), '조각 남음', [n for n in have if '조각' in (F / (n + '.mcfunction')).read_text(encoding='utf8')])
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '이 폴더 안에만 합침'
    shutil.copytree(E / '던전새/바탕/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'; shutil.copytree(F, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd1_' not in t and 'd1/' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
