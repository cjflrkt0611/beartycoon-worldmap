r"""16-0 던전7호 판정·되돌림 함수 만들기. 공용 던전옮김/bt_dungeon 은 고치지 않는다.
python -I -X utf8 만들기7.py            → d7/function/{d7/*.mcfunction, now7.mcfunction}, d7/더할줄.json(load·loop·off 에 더할 줄)
python -I -X utf8 만들기7.py 합치기 <대상>  → 공용 bt_dungeon 을 <대상>(던전7호 폴더 안만)으로 복사하고 d7 을 더함(시험 서버용)
칸이 정본에 없으면(종점 선로가 없으면) 아무것도 안 함. 칸이 있고 청크가 처음 불러와지면 저절로 한 번 채움(#d7_new)."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; F = HERE / 'd7/function'; (F / 'd7').mkdir(parents=True, exist_ok=True)
C = json.load(open(HERE / '던전7호_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전7호_장치.json', encoding='utf8'))
N = {}
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8'); N[n] = len(L)
def P(p): return ' '.join(map(str, p[:3]))
def sc(n, v): return f'scoreboard players set #d7_{n} bt_dg {v}'
def m(n, r): return f'score #d7_{n} bt_dg matches {r}'
NS = 'gamemode=!spectator'
V1 = 'x=2936,y=40,z=4393,dx=40,dy=30,dz=36'         # 굴 전체 Y40–70(위 땅은 Y76 이상)
V2 = 'x=2962,y=71,z=4411,dx=6,dy=6,dz=6'            # 계단참과 계단 1 아래쪽 Y71–77
LAST = 'x=2946,y=43,z=4395,dx=12,dy=3,dz=10'        # 금고
YARD = 'x=2936,y=61,z=4393,dx=40,dy=7,dz=20'        # 선로 마당·굴·종점(들머리 일부 포함)
DROP = 'x=2936,y=41,z=4417,dx=7,dy=20,dz=11'        # 낙하 방·굴·물웅덩이(떨어져도 안 다침)
HOLE = 'x=2939,y=48,z=4420,dx=1,dy=8,dz=1'          # 낙하 굴 안 Y48–57
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(2935 >> 4, (2977 >> 4) + 1) for cz in range(4392 >> 4, (4430 >> 4) + 1))
ST, END = DV['승강장'], DV['종점']; CART = 'type=minecart,tag=bt_d7cart'
AT = f'x={ST[0] + .5},y={ST[1]},z={ST[2] + .5},distance=..1.1'; TERM = f'x={END[0]},y=61,z={END[2] - 3},dx=0,dy=2,dz=3'
BASE = (ST[0], ST[1] - 1, ST[2])
def say(sel, txt, col='yellow'): return f'title {sel} actionbar {{"text":"{txt}","color":"{col}"}}'
def snd(s, p=1, at=None, vol=1): return f'playsound minecraft:{s} block @a[{V1}] {at or "~ ~ ~"} {vol} {p}'
def door(n, k):
    d = DV['문'][str(n)]; x, y, z = d['p']; return [f'setblock {x} {y + i} {z} minecraft:{d[k][i]}' for i in (0, 1)]
def comp(s):                                         # "minecraft:a":v → minecraft:a=v (맨 위 단계만)
    out = []; dep = 0; q = False; cur = ''
    for ch in s:
        if ch == '"': q = not q
        if not q: dep += (ch in '[{') - (ch in ']}')
        if ch == ',' and dep == 0 and not q: out.append(cur); cur = ''
        else: cur += ch
    return ','.join(o.split('":', 1)[0].strip('"') + '=' + o.split('":', 1)[1] for o in out + [cur])
BOX = {c['키']: c for c in C['상자']}
def slot(c): i, it, n, cp = c['Items'][0]; return f"item replace block {P((c['x'], c['y'], c['z']))} container.{i} with {it}[{comp(cp)}] {n}"
def refill(c, pred): return f"execute unless items block {P((c['x'], c['y'], c['z']))} container.* {pred} run {slot(c)}"
KEYP = '*[minecraft:custom_data~{bt_k7:1b}]'; SEALP = '*[minecraft:custom_data~{bt_s7:1b}]'
def CP(k): return f'*[minecraft:custom_data~{{bt_c7:"{k}"}}]'
# ------------------------------------------------ 1초마다
L = ['# 7호: 20틱마다(공용 loop 가 부름). 칸이 아직 없으면 아무것도 안 함',
     f'execute unless loaded {P(END)} run scoreboard players set #d7_here bt_dg 0',
     f'execute if loaded {P(END)} store success score #d7_here bt_dg if block {P(END)} minecraft:powered_rail',
     f'execute if {m("here", 1)} if {m("new", 0)} {CH} run function bt_dungeon:d7/first',
     sc('in', 0), f'execute if entity @a[{V1},{NS}] run {sc("in", 1)}', f'execute if entity @a[{V2},{NS}] run {sc("in", 1)}',
     f'execute if {m("here", 0)} run {sc("in", 0)}',
     f'tag @a[{V1},{NS}] add bt_d7_in', f'tag @a[{V2},{NS}] add bt_d7_in',
     f'execute if {m("in", 1)} run function bt_dungeon:d7/inside',
     '# 굴을 나간 사람: 굴의 물건(화물·열쇠·인장)만 사라짐. 낙하 보호도 풂',
     f'execute as @a[tag=bt_d7_in] unless entity @s[{V1}] unless entity @s[{V2}] run function bt_dungeon:d7/leave',
     f'execute if {m("in", 0)} if {m("dirty", 1)} run scoreboard players add #d7_idle bt_dg 1',
     f'execute if {m("dirty", 1)} if score #d7_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d7/reset',
     '# 되돌린 뒤 늦게 불러와진 떨어진 물건·옛 수레를 사람이 들어올 때까지 치움',
     f'execute if {m("fresh", 1)} if loaded 2952 43 4401 run kill @e[type=item,{V1}]',
     f'execute if {m("fresh", 1)} run function bt_dungeon:d7/cart_check']
W('d7/check', L)
W('d7/inside', ['# 안에 사람이 있을 때 1초마다', sc('dirty', 1), sc('idle', 0), sc('fresh', 0), 'schedule function bt_dungeon:d7/fast 1t replace',
    f'execute as @a[{LAST},{NS}] unless score @s bt_shard7 matches 1.. run function bt_dungeon:d7/shard',
    'function bt_dungeon:d7/cart_check', 'function bt_dungeon:d7/cart_lost', f'execute if {m("p2", 0)} run function bt_dungeon:d7/cargo',
    '# 푼 문은 열린 채로(안쪽 단추가 떼어지며 닫혀도 다시 엶)']
  + [f'execute if {m(f"p{n}", 1)} unless block {P(DV["문"][str(n)]["p"])} minecraft:iron_door[open=true] run function bt_dungeon:d7/open{n}' for n in (1, 2, 3)]
  + ['# 열쇠·인장은 상자에서 떨어지면 다시 채움(여러 사람이 와도 안 막힘. 나가면 사라짐)', refill(BOX['key'], KEYP), refill(BOX['locked'], SEALP),
     '# 열쇠 없이 뛰려는 사람에게 알림',
     f'execute as @a[x=2936,y=58,z=4420,dx=7,dy=2,dz=8,{NS}] unless items entity @s container.* {KEYP} unless items entity @s weapon.* {KEYP} run ' + say('@s', '금고 열쇠가 없다. 동쪽 방 상자에서 열쇠부터 챙겨라', 'red'),
     '# 지름길 다락문: 레버를 당긴 뒤 10초면 저절로 닫힘',
     f'execute if block {P(DV["지름길"][0])} minecraft:lever[powered=true] run scoreboard players add #d7_trap bt_dg 1', f'execute if {m("trap", "10..")} run function bt_dungeon:d7/trap_close'])
for n, t in ((1, '덜컹, 창고 철문이 열렸다'), (2, '화물이 다 맞았다. 서쪽 철문이 열렸다'), (3, '인장이 맞았다. 금고 문이 열렸다')):
    W(f'd7/open{n}', [f'# 문 {n} 엶', f'execute unless {m(f"p{n}", 1)} run ' + say(f'@a[{V1}]', t, 'green'), f'execute unless {m(f"p{n}", 1)} positioned {P(DV["문"][str(n)]["p"])} run ' + snd('block.note_block.chime', 1.2), sc(f'p{n}', 1)] + door(n, '열림')
      + [f'execute positioned {P(DV["문"][str(n)]["p"])} run ' + snd('block.iron_door.open')])
W('d7/leave', ['# 굴을 나감', 'tag @s remove bt_d7_in', 'function bt_dungeon:d7/fall_off', 'execute store result score #d7_c bt_dg run clear @s *[minecraft:custom_data~{bt_d7:1b}]',
               f'execute if {m("c", "1..")} run tellraw @s {{"text":"굴에서 가져온 화물·열쇠·인장이 사라졌다","color":"aqua"}}'])
MOD = 'bt_dungeon:d7_fall'
W('d7/fall_on', ['# 낙하 방·굴·웅덩이 안에서는 떨어져도 안 다침', 'tag @s add bt_d7_fall', f'attribute @s minecraft:fall_damage_multiplier modifier remove {MOD}', f'attribute @s minecraft:fall_damage_multiplier modifier add {MOD} -1 add_multiplied_total'])
W('d7/fall_off', ['tag @s remove bt_d7_fall', f'attribute @s minecraft:fall_damage_multiplier modifier remove {MOD}'])
# ------------------------------------------------ 틱마다(안에 사람이 있을 때만)
zone3 = 'x=2951,y=43,z=4407,dx=2,dy=1,dz=1'
W('d7/fast', ['# 안에 사람이 있는 동안 틱마다', f'execute if {m("in", 1)} run schedule function bt_dungeon:d7/fast 1t replace', 'function bt_dungeon:d7/yard',
    f'execute as @a[{DROP},tag=!bt_d7_fall] run function bt_dungeon:d7/fall_on', f'execute as @a[tag=bt_d7_fall] unless entity @s[{DROP}] run function bt_dungeon:d7/fall_off',
    sc('b', 0), f'execute if entity @a[x=2936,y=43,z=4417,dx=9,dy=18,dz=11,{NS}] run {sc("b", 1)}', f'execute if {m("b", 1)} run function bt_dungeon:d7/beat', f'execute if {m("b", 0)} if {m("bt", "1..")} run function bt_dungeon:d7/gates_shut',
    f'execute if {m("p3", 0)} as @a[{zone3},{NS}] if items entity @s container.* {SEALP} run function bt_dungeon:d7/open3', f'execute if {m("p3", 0)} as @a[{zone3},{NS}] if items entity @s weapon.offhand {SEALP} run function bt_dungeon:d7/open3'])
# ① 수레
yard = ['# ① 승강장: 탄 지 3초면 밑에 힘이 들어와 떠남. 수레가 승강장에 있을 때만 레버가 선로를 바꿈',
    f'execute store success score #d7_cs bt_dg if entity @e[{CART},{AT}]', sc('rd', 0), f'execute as @e[{CART}] on passengers if entity @s[type=player] run {sc("rd", 1)}',
    f'execute if {m("cs", 1)} if {m("rd", 1)} run scoreboard players add #d7_go bt_dg 1', f'execute unless {m("cs", 1)} run {sc("go", 0)}', f'execute unless {m("rd", 1)} run {sc("go", 0)}',
    f'execute if {m("go", 1)} run ' + say(f'@a[{YARD}]', '3초 뒤 출발 — 내리려면 웅크리기')]
for t, p in ((1, .8), (20, .9), (40, 1)): yard.append(f'execute if {m("go", t)} positioned {P(ST)} run ' + snd('block.note_block.bell', p))
yard += [f'execute if {m("go", 60)} positioned {P(ST)} run ' + snd('block.piston.extend'), f'execute if {m("go", 60)} run setblock {P(BASE)} minecraft:redstone_block',
    f'execute if {m("go", "140..")} run {sc("go", 0)}',
    f'execute unless {m("go", "60..")} if block {P(BASE)} minecraft:redstone_block run setblock {P(BASE)} minecraft:polished_andesite',
    f'execute if {m("cs", 1)} unless {m("go", "60..")} run function bt_dungeon:d7/switch',
    f'execute if {m("p1", 0)} as @e[{CART},{TERM}] on passengers if entity @s[type=player] run function bt_dungeon:d7/open1']
W('d7/yard', yard)
sw = ['# 레버 → 갈림 선로(strict: 이웃 갱신 없이 모양만)']
for j in DV['갈림']:
    for on, k in (('true', '꺾어'), ('false', '곧게')):
        sw.append(f'execute if block {P(j["L"])} minecraft:lever[powered={on}] unless block {P(j["p"])} minecraft:rail[shape={j[k]}] positioned {P(j["p"])} run function bt_dungeon:d7/sw_{j["c"]}_{"on" if on == "true" else "off"}')
        W(f'd7/sw_{j["c"]}_{"on" if on == "true" else "off"}', [f'setblock {P(j["p"])} minecraft:rail[shape={j[k]},waterlogged=false] strict', snd('block.iron_trapdoor.close', .7), say(f'@a[{YARD}]', f'{j["n"]} 갈림: ' + ('꺾어' if on == 'true' else '곧게'))])
W('d7/switch', sw)
W('d7/cart_check', ['# 수레는 늘 하나: 이번 번호가 아닌 것(늦게 불러와진 옛 수레)은 지우고, 없으면 새로 놓음', sc('has', 0),
    f'execute as @e[{CART}] unless score @s bt_dg = #d7_cart bt_dg run function bt_dungeon:d7/cart_old', f'execute if entity @e[{CART}] run {sc("has", 1)}', f'execute if {m("has", 0)} {CH} run function bt_dungeon:d7/cart_new'])
W('d7/cart_old', ['scoreboard players reset @s bt_dg', 'kill @s'])
W('d7/cart_new', ['# 새 수레(부서지지 않음)와 이번 번호', 'scoreboard players add #d7_cart bt_dg 1', f'summon minecraft:minecart {ST[0] + .5} {ST[1] + .0625} {ST[2] + .5} {{Tags:["bt_d7cart","bt_d7new"],Invulnerable:1b,Rotation:[0f,0f]}}',
    'execute as @e[type=minecart,tag=bt_d7new] run scoreboard players operation @s bt_dg = #d7_cart bt_dg', 'tag @e[type=minecart,tag=bt_d7new] remove bt_d7new', sc('un', 0), sc('st', 0), sc('go', 0)])
W('d7/cart_lost', ['# 빈 수레가 승강장 밖에 4초, 또는 사람이 탄 수레가 종점·승강장 밖에서 5초 멈춰 있으면 승강장으로',
    f'execute store success score #d7_cs bt_dg if entity @e[{CART},{AT}]', f'execute store success score #d7_ct bt_dg if entity @e[{CART},{TERM}]', sc('rd', 0), f'execute as @e[{CART}] on passengers if entity @s[type=player] run {sc("rd", 1)}',
    f'execute if {m("cs", 0)} if {m("rd", 0)} run scoreboard players add #d7_un bt_dg 1', f'execute if {m("cs", 1)} run {sc("un", 0)}', f'execute if {m("rd", 1)} run {sc("un", 0)}',
    f'execute as @e[{CART},limit=1] store result score #d7_px bt_dg run data get entity @s Pos[0] 10', f'execute as @e[{CART},limit=1] store result score #d7_pz bt_dg run data get entity @s Pos[2] 10',
    sc('mv', 1), f'execute if score #d7_px bt_dg = #d7_qx bt_dg if score #d7_pz bt_dg = #d7_qz bt_dg run {sc("mv", 0)}', 'scoreboard players operation #d7_qx bt_dg = #d7_px bt_dg', 'scoreboard players operation #d7_qz bt_dg = #d7_pz bt_dg',
    f'execute if {m("mv", 0)} if {m("cs", 0)} if {m("ct", 0)} run scoreboard players add #d7_st bt_dg 1', f'execute unless {m("mv", 0)} run {sc("st", 0)}', f'execute if {m("cs", 1)} run {sc("st", 0)}',
    f'execute if {m("un", "4..")} run function bt_dungeon:d7/cart_back', f'execute if {m("st", "5..")} run function bt_dungeon:d7/cart_back'])
W('d7/cart_back', ['# 수레를 승강장으로(사람이 타고 있으면 먼저 내림)', sc('un', 0), sc('st', 0), f'execute as @e[{CART}] on passengers run ride @s dismount',
    f'execute as @e[{CART}] run tp @s {ST[0] + .5} {ST[1] + .0625} {ST[2] + .5}', f'execute as @e[{CART}] run data merge entity @s {{Motion:[0d,0d,0d]}}', say(f'@a[{YARD}]', '빈 수레가 승강장으로 돌아왔다')])
# ② 통
cg = ['# ② 통 셋: 화물 수가 장부와 똑같고 다른 물건이 없으면 위 등이 켜짐. 셋 다 맞으면 문 2', sc('ok', 0)]
for i, b in enumerate(DV['통']):
    cg += [f'execute store result score #d7_n bt_dg if items block {P(b["p"])} container.* *'] + [f'execute store result score #d7_{k} bt_dg if items block {P(b["p"])} container.* {CP(k)}' for k in 'gls']
    c = f'if {m("n", sum(b["수"].values()))} ' + ' '.join(f'if {m(k, b["수"][k])}' for k in 'gls')
    cg += [sc('o', 0), f'execute {c} run {sc("o", 1)}', f'execute if {m("o", 1)} run scoreboard players add #d7_ok bt_dg 1',
           f'execute if {m("o", 1)} if block {P(b["등"])} minecraft:waxed_copper_bulb[lit=false] positioned {P(b["등"])} run ' + snd('block.copper_bulb.turn_on'),
           f'execute if {m("o", 1)} run setblock {P(b["등"])} minecraft:waxed_copper_bulb[lit=true,powered=false]', f'execute if {m("o", 0)} run setblock {P(b["등"])} minecraft:waxed_copper_bulb[lit=false,powered=false]']
cg += [f'execute if {m("ok", 3)} run function bt_dungeon:d7/open2', '# 화물이 모자라면(누가 들고 나감·사라짐) 5초 뒤부터 1초에 하나씩 상자에 다시 채움', f'execute if {m("ok", "..2")} run function bt_dungeon:d7/stock']
W('d7/cargo', cg)
BC = BOX['cargo']; stk = ['# 화물 세기: 상자 + 통 셋 + 안에 있는 사람 + 떨어진 것', sc('lack', 0)]
for k, (it, nme, need, cp) in DV['화물'].items():
    t = f't{k}'; stk.append(sc(t, 0))
    for p in [(BC['x'], BC['y'], BC['z'])] + [b['p'] for b in DV['통']]: stk += [f'execute store result score #d7_n bt_dg if items block {P(p)} container.* {CP(k)}', f'scoreboard players operation #d7_{t} bt_dg += #d7_n bt_dg']
    stk += [f'execute as @a[{V1}] run function bt_dungeon:d7/cnt_{k}', f'execute as @e[type=item,{V1}] if items entity @s contents {CP(k)} run function bt_dungeon:d7/cnt_item_{k}', f'execute if {m(t, f"..{need - 1}")} run {sc("lack", 1)}']
    W(f'd7/cnt_{k}', [f'execute store result score #d7_n bt_dg run clear @s {CP(k)} 0', f'scoreboard players operation #d7_{t} bt_dg += #d7_n bt_dg'])
    W(f'd7/cnt_item_{k}', [f'execute store result score #d7_n bt_dg run data get entity @s Item.count', f'scoreboard players operation #d7_{t} bt_dg += #d7_n bt_dg'])
stk += [f'execute if {m("lack", 1)} run scoreboard players add #d7_lk bt_dg 1', f'execute if {m("lack", 0)} run {sc("lk", 0)}']
for k, (it, nme, need, cp) in DV['화물'].items():
    tb = '{"pools":[{"rolls":1,"entries":[{"type":"minecraft:item","name":"%s","functions":[{"function":"minecraft:set_components","components":{%s}}]}]}]}' % (it, cp)
    stk.append(f'execute if {m("lk", "5..")} if {m("t" + k, f"..{need - 1}")} run loot insert {BC["x"]} {BC["y"]} {BC["z"]} loot {tb}')
W('d7/stock', stk)
# ③ 박자
BT = [10, 24, 38]; SHUT = 74; CYC = 100; GC = (2940, 58, 4422)
W('d7/beat', [f'# ③ 박자 {CYC}틱: {BT} 에 다락문 하나씩 열리고(등 켜짐) {SHUT} 에 모두 닫힘', 'scoreboard players add #d7_bt bt_dg 1'] + [f'execute if {m("bt", t)} run function bt_dungeon:d7/gate{i + 1}' for i, t in enumerate(BT)]
  + [f'execute if {m("bt", SHUT)} run function bt_dungeon:d7/gates_close', f'execute if {m("bt", f"{CYC}..")} run {sc("bt", 0)}',
     '# 닫힌 다락문에 선 사람·굴 안에 2초 넘게 있는 사람은 뛰는 곳으로', f'execute as @a[{HOLE},{NS}] run scoreboard players add @s bt_d7t 1', f'scoreboard players set @a[x=2936,y=58,z=4422,dx=7,dy=3,dz=6] bt_d7t 0', f'scoreboard players set @a[x=2936,y=42,z=4417,dx=7,dy=1,dz=9] bt_d7t 0',
     f'execute as @a[{HOLE},{NS},nbt={{OnGround:1b}}] run function bt_dungeon:d7/back', f'execute as @a[{HOLE},{NS},scores={{bt_d7t=40..}}] run function bt_dungeon:d7/back'])
for i, (g, bl) in enumerate(zip(DV['다락문'], DV['박자등'])):
    W(f'd7/gate{i + 1}', [f'setblock {a[0]} {a[1]} {a[2]} minecraft:{a[4]}' for a in g] + [f'setblock {P(p)} minecraft:waxed_copper_bulb[lit=true,powered=false]' for p in bl] + [f'execute positioned {P(GC)} run ' + snd('block.note_block.bit', [.8, 1, 1.5][i]), f'execute positioned {P(GC)} run ' + snd('block.iron_trapdoor.open', 1, None, .6)])
shut = [f'setblock {a[0]} {a[1]} {a[2]} minecraft:{a[3]}' for g in DV['다락문'] for a in g] + [f'setblock {P(p)} minecraft:waxed_copper_bulb[lit=false,powered=false]' for bl in DV['박자등'] for p in bl]
W('d7/gates_close', shut + [f'execute positioned {P(GC)} run ' + snd('block.iron_trapdoor.close', .8)]); W('d7/gates_shut', ['# 아무도 없으면 닫고 박자 멈춤'] + shut + [sc('bt', 0)])
W('d7/back', ['# 닫힌 문에 걸림: 뛰는 곳으로 돌아옴(안 다침)', 'scoreboard players set @s bt_d7t 0', 'tp @s 2940.0 58 4424.5 180 20', say('@s', '닫힌 다락문에 걸렸다. 등 셋이 다 켜질 때 뛰어라', 'red'), 'playsound minecraft:block.note_block.bass block @s ~ ~ ~ 1 0.6'])
# ------------------------------------------------ 조각
W('d7/shard', ['# 7호 조각: 한 사람에 한 번(점수 bt_shard7 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="밀수굴의 조각",minecraft:lore=["일곱째 조각 · 버려진 섬","일곱 조각을 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:7b,bt_dungeon:"밀수굴"}] 1',
    'scoreboard players set @s bt_shard7 1', 'title @s times 10 60 20', 'title @s title {"text":"밀수굴의 조각","color":"light_purple","bold":true}', 'title @s subtitle {"text":"일곱째 조각을 얻었다","color":"gray"}',
    'tellraw @s [{"text":"버려진 섬 밀수굴의 조각을 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]', 'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ------------------------------------------------ 되돌림
I0 = DV['처음']; LEV, TRAP = DV['지름길']; K = lambda p: I0[','.join(map(str, p[:3]))]
trap = [f'setblock {P(LEV)} minecraft:air', f'setblock {P(LEV)} minecraft:{K(LEV)}', f'setblock {P(TRAP)} minecraft:{K(TRAP)}', sc('trap', 0)]
W('d7/trap_close', ['# 지름길 레버 끄고 다락문 닫음'] + trap)
R = ['# 7호 되돌림(첫 채우기도 이것). 문·레버·선로·등·다락문·통·상자·표지·수레·떨어진 물건']
for n in (1, 2, 3): R += door(n, '닫힘') + [sc(f'p{n}', 0)]
R += trap
for j in DV['갈림']: R += [f'setblock {P(j["L"])} minecraft:{K(j["L"])}', f'setblock {P(j["p"])} minecraft:{K(j["p"])} strict']
R += [f'setblock {P(BASE)} minecraft:polished_andesite', 'function bt_dungeon:d7/gates_shut']
for b in DV['통']: R += [f'setblock {P(b["등"])} minecraft:waxed_copper_bulb[lit=false,powered=false]', f'setblock {P(b["p"])} minecraft:air', f'setblock {P(b["p"])} minecraft:barrel[facing=north,open=false]{{CustomName:"{b["n"]} 배의 통"}}']
for c in C['상자']:
    its = ','.join(f'{{Slot:{i}b,id:"{iid}",count:{n}' + (f',components:{{{cp}}}' if cp else '') + '}' for i, iid, n, cp in c['Items'])
    nb = f'LootTable:"{c["보물표"]}"' if c.get('보물표') else f'Items:[{its}]' + (f',lock:{c["잠금"]},CustomName:"잠긴 상자"' if c.get('잠금') else '')
    R += [f"setblock {P((c['x'], c['y'], c['z']))} minecraft:air", f"setblock {P((c['x'], c['y'], c['z']))} minecraft:{c['상태']}{{{nb}}}"]
for s in C['표지']: R += [f"setblock {P((s['x'], s['y'], s['z']))} minecraft:air", f"setblock {P((s['x'], s['y'], s['z']))} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(f'"{t}"' for t in s['글']) + ']},is_waxed:1b}']
R += ['# 수레: 있던 것 지우고 새 번호로', f'execute as @e[{CART}] on passengers run ride @s dismount', f'execute as @e[{CART}] run function bt_dungeon:d7/cart_old', 'function bt_dungeon:d7/cart_new',
      f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V2}]'] + [sc(n, v) for n, v in (('dirty', 0), ('idle', 0), ('lk', 0), ('fresh', 1))] + ['scoreboard players add #d7_count bt_dg 1', 'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 7호 밀수굴을 처음 상태로 되돌림","color":"gray"}']
W('d7/reset', R)
W('d7/first', ['# 7호 첫 채우기(한 번만)', sc('new', 1), 'function bt_dungeon:d7/reset'])
W('now7', ['# 관리자: 7호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함)', 'function bt_dungeon:d7/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard7 dummy', 'scoreboard objectives add bt_d7t dummy'] + [f'scoreboard players add #d7_{n} bt_dg 0' for n in ('new', 'here', 'in', 'dirty', 'idle', 'fresh', 'count', 'cart', 'p1', 'p2', 'p3', 'bt', 'trap', 'un', 'st', 'go', 'lk')],
           off=['schedule clear bt_dungeon:d7/fast'], loop=['function bt_dungeon:d7/check'])
json.dump(ADD, open(HERE / 'd7/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('함수', len(N), '되돌림 줄', len(R))
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '던전7호 폴더 안에만 합침'
    shutil.copytree(HERE.parent / '던전옮김/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'; shutil.copytree(F, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd7_' not in t and 'd7/' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
