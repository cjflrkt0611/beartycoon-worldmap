r"""16-0 던전새 6호 판정·되돌림 함수 만들기(바탕 팩은 고치지 않음).
python -I -X utf8 만들기6.py               → d6/function/{d6/*.mcfunction, now6.mcfunction}, d6/더할줄.json
python -I -X utf8 만들기6.py 합치기 <대상>    → 바탕 bt_dungeon 을 <대상>(이 폴더 안만)에 복사하고 d6 을 더함(시험 서버용)
칸이 세계에 없으면(표식 블록이 없으면) 아무것도 안 함. 칸이 있고 청크가 처음 불러와지면 저절로 한 번 채움(#d6_new)."""
import json, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; F = HERE / 'd6/function'; (F / 'd6').mkdir(parents=True, exist_ok=True)
for f in (F / 'd6').glob('*.mcfunction'): f.unlink()                      # 내 폴더 안 옛 판만(다시 만들 것)
DV = json.load(open(HERE / '던전새6_장치.json', encoding='utf8')); C = json.load(open(HERE / '던전새6_칸.json', encoding='utf8'))['칸']
N = {}
def W(n, L): (F / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8'); N[n] = len(L)
def P(p): return ' '.join(map(str, p[:3]))
def sc(n, v): return f'scoreboard players set #d6_{n} bt_dg {v}'
def m(n, r): return f'score #d6_{n} bt_dg matches {r}'
NS = 'gamemode=!spectator'
V1 = 'x=518,y=40,z=2702,dx=79,dy=28,dz=78'          # 땅속 본체 Y40–68(땅 위 Y71 이상과 겹치지 않음)
V2 = 'x=509,y=69,z=2739,dx=8,dy=10,dz=4'            # 뿌리 문 안 + 내림 계단
LAST = 'x=571,y=43,z=2757,dx=17,dy=5,dz=16'         # 첫 책의 방
CATS = 'x=530,y=63,z=2760,dx=14,dy=4,dz=14'; SEAL = 'x=571,y=43,z=2706,dx=17,dy=4,dz=16'; KZ = 'x=535,y=53,z=2765,dx=1,dy=1,dz=1'
PL = DV['접시']; PLV = f'x={PL[0]},y={PL[1]},z={PL[2]},dx=0,dy=0,dz=0'
MK = DV['표식']; MB = DV['표식블록']
CH = ' '.join(f'if loaded {cx * 16} 0 {cz * 16}' for cx in range(509 >> 4, (597 >> 4) + 1) for cz in range(2702 >> 4, (2780 >> 4) + 1))
def say(sel, txt, col='yellow'): return f'title {sel} actionbar {{"text":"{txt}","color":"{col}"}}'
def snd(s, p=1, at='~ ~ ~', vol=1): return f'playsound minecraft:{s} block @a[{V1}] {at} {vol} {p}'
DEVS = DV['장치']
def dev(k, s): return [f'setblock {p.replace(",", " ")} minecraft:{b}' for p, b in DEVS[k][s].items()]
def devfill(k, s):                                                         # 같은 블록 줄은 fill 로
    return dev(k, s)
# ---------------------------------------------------------------- 물건
def comps(d): return d
BOOKTXT = {
    'r': ('붉은 뿌리의 책', 'red', '붉은', ['뿌리가 처음 물을 마신 날을 적은 책.\n\n봉인 서고(3층 북동) 북벽의 붉은 독서대에 올려라.']),
    'b': ('푸른 뿌리의 책', 'blue', '푸른', ['뿌리가 처음 빛을 피한 날을 적은 책.\n\n봉인 서고(3층 북동) 북벽의 푸른 독서대에 올려라.']),
    'g': ('초록 뿌리의 책', 'green', '초록', ['뿌리가 처음 잎을 올린 날을 적은 책.\n\n봉인 서고(3층 북동) 북벽의 초록 독서대에 올려라.'])}
GUIDE = ['뿌리 서고 안내\n\n맨 밑 「첫 책의 방」에 증표가 있다.\n길: 열람 마당 동쪽 난간 → 뿌리 계단 → 뿌리 기둥 둘레(2층).',
         '책 세 권\n\n붉은·푸른 책: 북동 서가 미로의 막다른 곳 상자.\n초록 책: 남동 서가 미로의 막다른 곳 상자.\n촛불 색이 책 색.',
         '봉인 서고(3층)\n\n북동 미로에서 천장 뿌리를 따라가면 끝에 붉은 책등 단추. 누르면 책장이 밀려 계단이 나온다.\n독서대 셋에 같은 색 책을 올리면 문이 열린다.',
         '남동 서가 미로\n\n붉은 버섯 단추를 누를 때마다 책장 둘이 자리를 바꾼다. 한 번은 책 쪽, 한 번은 발코니 계단 쪽.\n\n지도실(2층 남서): 잉크 공방 상자의 잉크 열쇠를 손에 들고 문 앞에 선다.',
         '떨어져도 밑은 물이다.\n뿌리 밑 물웅덩이에 떨어지면 서쪽 굴 → 사다리 꼭대기 레버 → 잉크 공방.\n\n아무도 없이 5분이 지나면 서고는 처음 모습으로 돌아간다.']
def pages(L): return '[' + ','.join('"' + t.replace('\n', '\\n') + '"' for t in L) + ']'
ITEM = {
    'W': ('minecraft:flint', {'minecraft:item_name': '"돌 추"', 'minecraft:lore': '[{text:"금색 접시에 Q로 던진다",color:"gold",italic:0b},{text:"촛불 수만큼",color:"gray",italic:0b}]', 'minecraft:max_stack_size': '1', 'minecraft:custom_data': '{bt_w6:1b,bt_d6:1b}'}),
    'KEY': ('minecraft:tripwire_hook', {'minecraft:item_name': '"잉크 열쇠"', 'minecraft:lore': '[{text:"지도실 문 앞에서 손에 들고 선다",color:"gray",italic:0b}]', 'minecraft:max_stack_size': '1', 'minecraft:enchantment_glint_override': 'true', 'minecraft:custom_data': '{bt_k6:1b,bt_d6:1b}'}),
    'GUIDE': ('minecraft:written_book', {'minecraft:written_book_content': '{title:"서고 안내",author:"뿌리 서고",pages:' + pages(GUIDE) + ',resolved:1b}', 'minecraft:custom_data': '{bt_d6:1b}'})}
for k, (t, col, kn, pg) in BOOKTXT.items():
    ITEM[k.upper()] = ('minecraft:written_book', {'minecraft:written_book_content': '{title:"%s",author:"뿌리 서고",pages:%s,resolved:1b}' % (t, pages(pg)),
                                                  'minecraft:lore': '[{text:"%s 독서대에 올린다",color:"%s",italic:0b}]' % (kn, col), 'minecraft:custom_data': '{bt_b6:"%s",bt_d6:1b}' % k})
def nbt_item(slot, key, n):
    if key in ITEM:
        i, c = ITEM[key]; return f'{{Slot:{slot}b,id:"{i}",count:{n},components:{{' + ','.join(f'"{a}":{b}' for a, b in c.items()) + '}}'
    return f'{{Slot:{slot}b,id:"{key}",count:{n}}}'
def stack(key):
    i, c = ITEM[key]; return i + '[' + ','.join(f'{a}={b}' for a, b in c.items()) + ']'
def pred(key):
    return {'W': '*[minecraft:custom_data~{bt_w6:1b}]', 'KEY': '*[minecraft:custom_data~{bt_k6:1b}]', 'R': '*[minecraft:custom_data~{bt_b6:"r"}]', 'B': '*[minecraft:custom_data~{bt_b6:"b"}]', 'G': '*[minecraft:custom_data~{bt_b6:"g"}]'}[key]
BOX = {c['키']: c for c in DV['상자']}
LEC = {l['c']: l['p'] for l in DV['독서대']}
# ---------------------------------------------------------------- 1초마다
L = ['# 6호 뿌리 서고: 20틱마다(바탕 loop 가 부름). 칸이 아직 없으면 아무것도 안 함',
     f'execute unless loaded {P(MK)} run {sc("here", 0)}',
     f'execute if loaded {P(MK)} store success score #d6_here bt_dg if block {P(MK)} minecraft:{MB}',
     f'execute if {m("here", 1)} if {m("new", 0)} {CH} run function bt_dungeon:d6/first',
     sc('in', 0), f'execute if entity @a[{V1},{NS}] run {sc("in", 1)}', f'execute if entity @a[{V2},{NS}] run {sc("in", 1)}', f'execute if {m("here", 0)} run {sc("in", 0)}',
     f'execute if {m("here", 1)} run tag @a[{V1},{NS}] add bt_d6_in', f'execute if {m("here", 1)} run tag @a[{V2},{NS}] add bt_d6_in',
     f'execute if {m("in", 1)} run function bt_dungeon:d6/inside',
     '# 서고를 나간 사람: 서고 물건(추·열쇠·책·안내)만 사라짐',
     f'execute as @a[tag=bt_d6_in] unless entity @s[{V1}] unless entity @s[{V2}] run function bt_dungeon:d6/leave',
     f'execute if {m("in", 0)} if {m("dirty", 1)} run scoreboard players add #d6_idle bt_dg 1',
     f'execute if {m("dirty", 1)} if score #d6_idle bt_dg >= #reset_sec bt_dg {CH} run function bt_dungeon:d6/reset',
     '# 되돌린 뒤 늦게 불러와진 떨어진 물건을 사람이 들어올 때까지 치움',
     f'execute if {m("fresh", 1)} if loaded {P(MK)} run kill @e[type=item,{V1}]', f'execute if {m("fresh", 1)} if loaded {P(MK)} run kill @e[type=item,{V2}]']
W('d6/check', L)
LV_T, LV_F = DV['레버']['다락문'], DV['레버']['승강']
inside = ['# 안에 사람이 있을 때 1초마다', sc('dirty', 1), sc('idle', 0), sc('fresh', 0), 'schedule function bt_dungeon:d6/fast 1t replace',
    f'execute as @a[{LAST},{NS}] unless score @s bt_shard6 matches 1.. run function bt_dungeon:d6/shard',
    'function bt_dungeon:d6/plate', 'function bt_dungeon:d6/seal',
    '# 지도실 문: 잉크 열쇠를 손에 든 사람이 문 앞에',
    f'execute if {m("pm", 0)} as @a[{KZ},{NS}] if items entity @s weapon.* {pred("KEY")} run function bt_dungeon:d6/open_map',
    f'execute if {m("pm", 0)} as @a[{KZ},{NS}] unless items entity @s weapon.* {pred("KEY")} run ' + say('@s', '잉크 열쇠를 손에 들어라 (잉크 공방 상자)', 'gold'),
    '# 레버 둘: 한 번 당기면 열린 채(되돌림 때 닫힘)',
    f'execute if {m("pt", 0)} if block {P(LV_T)} minecraft:lever[powered=true] run function bt_dungeon:d6/open_trap',
    f'execute if {m("pl", 0)} if block {P(LV_F)} minecraft:lever[powered=true] run function bt_dungeon:d6/lift_on',
    '# 푼 문은 열린 채로(문 옆 단추 힘이 빠지며 닫혀도 다시 엶)']
for k, n in (('문_목록', 'pc'), ('문_지도', 'pm'), ('문_봉인', 'ps')):
    p0 = next(iter(DEVS[k]['열림'])); inside.append(f'execute if {m(n, 1)} unless block {p0.replace(",", " ")} minecraft:iron_door[open=true] run function bt_dungeon:d6/re_{n}')
    W(f'd6/re_{n}', dev(k, '열림'))
inside += ['scoreboard players add #d6_tk bt_dg 1', f'execute if {m("tk", "5..")} run function bt_dungeon:d6/stock']
W('d6/inside', inside)
W('d6/leave', ['# 서고를 나감', 'tag @s remove bt_d6_in', 'execute store result score #d6_c bt_dg run clear @s *[minecraft:custom_data~{bt_d6:1b}]',
               f'execute if {m("c", "1..")} run tellraw @s {{"text":"서고에서 가져온 추·열쇠·책이 사라졌다(서고 상자로 돌아감)","color":"aqua"}}'])
# ---------------------------------------------------------------- 틱마다: 단추
BT = DV['단추']
fast = ['# 안에 사람이 있는 동안 틱마다: 단추', f'execute if {m("in", 1)} run schedule function bt_dungeon:d6/fast 1t replace',
        f'execute if {m("pc", 0)} if block {P(BT["목록"])} #minecraft:buttons[powered=true] run function bt_dungeon:d6/open_cat',
        f'execute if {m("pm", 0)} if block {P(BT["지도"])} #minecraft:buttons[powered=true] run function bt_dungeon:d6/open_map',
        f'execute if {m("pd", 0)} if block {P(BT["봉인"])} #minecraft:buttons[powered=true] run function bt_dungeon:d6/open_sealdoor',
        f'execute if {m("p1", 0)} if block {P(BT["북동"])} #minecraft:buttons[powered=true] run function bt_dungeon:d6/open_sh1']
for i, b in enumerate(BT['남동']):
    fast.append(f'execute if block {P(b)} minecraft:crimson_button[powered=true] run function bt_dungeon:d6/sw_{i}')
    st0 = next(c['후'] for c in C if (c['x'], c['y'], c['z']) == tuple(b)).replace('minecraft:', '')
    W(f'd6/sw_{i}', [f'setblock {P(b)} minecraft:{st0}', 'function bt_dungeon:d6/toggle'])
W('d6/fast', fast)
W('d6/toggle', ['# 남동 미로: 책장 둘이 자리를 바꿈', f'execute if {m("sw", 1)} run function bt_dungeon:d6/sw_a', f'execute if {m("sw", 0)} run function bt_dungeon:d6/sw_b', 'scoreboard players operation #d6_sw bt_dg = #d6_nx bt_dg'])
W('d6/sw_a', [sc('nx', 0)] + dev('책장_gK', '열림') + dev('책장_gX', '닫힘') + [snd('block.piston.contract', .7, '579 54 2767'), say(f'@a[{V1}]', '책장이 움직였다: 책 쪽 길이 열리고 출구 책장이 닫혔다')])
W('d6/sw_b', [sc('nx', 1)] + dev('책장_gK', '닫힘') + dev('책장_gX', '열림') + [snd('block.piston.extend', .7, '579 54 2767'), say(f'@a[{V1}]', '책장이 움직였다: 출구 책장이 열리고 책 쪽 길이 닫혔다'),
                                                                                       f'execute if {m("pb", 0)} run function bt_dungeon:d6/open_bal'])
W('d6/open_bal', ['# 발코니 숨은 책장(한 번 열리면 되돌림까지 열린 채)', sc('pb', 1)] + dev('책장_발코니', '열림') + [snd('block.piston.extend', .6, '576 63 2745')])
def opener(name, k, flag, txt, at, extra=()):
    W(f'd6/{name}', [f'# {k} 엶', f'execute unless {m(flag, 1)} run ' + say(f'@a[{V1}]', txt, 'green'), f'execute unless {m(flag, 1)} run ' + snd('block.note_block.chime', 1.2, at), sc(flag, 1)] + dev(k, '열림') + [snd('block.iron_door.open', 1, at)] + list(extra))
opener('open_cat', '문_목록', 'pc', '덜컹, 남쪽 목록실 동쪽 문이 열렸다', '545 63 2767')
opener('open_map', '문_지도', 'pm', '잉크 열쇠가 맞았다. 지도실 문이 열렸다', '534 53 2766')
opener('open_sealdoor', '문_봉인', 'pd', '봉인 서고 문이 열렸다', '579 43 2723')
W('d6/open_sh1', ['# 붉은 책등: 책장 문이 밀림', sc('p1', 1)] + dev('책장_북동', '열림') + [snd('block.piston.extend', .6, '591 53 2704'), say(f'@a[{V1}]', '붉은 책등을 누르자 책장이 밀렸다. 계단이 봉인 서고로 내려간다', 'green')])
W('d6/open_trap', ['# 뿌리 굴 사다리 꼭대기 다락문(밑에서만)', sc('pt', 1)] + dev('다락문', '열림') + [snd('block.iron_trapdoor.open', 1, '530 52 2705'), say(f'@a[{V1}]', '잉크 공방 바닥 다락문이 열렸다', 'green')])
W('d6/lift_on', ['# 뿌리 승강: 물기둥(위로)', sc('pl', 1), f'setblock {P((537, 42, 2747))} minecraft:soul_sand', f'fill 537 43 2747 537 61 2747 minecraft:bubble_column[drag=false]',
                 f'setblock {P(DV["승강꼭대기"])} minecraft:iron_trapdoor[facing=north,half=top,open=true,powered=false,waterlogged=true]',
                 f'setblock {P(LV_F)} minecraft:lever[face=wall,facing=east,powered=true]', snd('block.bubble_column.upwards_inside', 1, '537 50 2747'),
                 say(f'@a[{V1}]', '뿌리 승강이 열렸다: 서쪽 굴 끝 문 안 물기둥을 타면 열람 마당', 'green')])
# ---------------------------------------------------------------- 접시(무게)
W('d6/plate', ['# 남쪽 목록실 금색 접시: 돌 추가 꼭 3개면 문이 열림(한 번 열리면 되돌림까지)',
    f'execute store result score #d6_w bt_dg if entity @e[type=item,{PLV}]', sc('wb', 0), f'execute as @e[type=item,{PLV}] unless items entity @s contents {pred("W")} run {sc("wb", 1)}',
    f'execute if {m("pc", 0)} if entity @a[{CATS}] if {m("wb", 0)} run title @a[{CATS}] actionbar [{{"text":"접시 위 돌 추: ","color":"yellow"}},{{"score":{{"name":"#d6_w","objective":"bt_dg"}},"color":"gold"}},{{"text":"  (촛불은 받침 위에)","color":"gray"}}]',
    f'execute if {m("pc", 0)} if {m("wb", 1)} run ' + say(f'@a[{CATS}]', '접시에는 돌 추만 센다', 'red'),
    f'execute if {m("pc", 0)} if {m("wb", 0)} if {m("w", 3)} run function bt_dungeon:d6/open_cat'])
# ---------------------------------------------------------------- 봉인 서고 독서대
def lec_ok(c, w='if'): return f'{w} data block {P(LEC[c])} Book.components."minecraft:custom_data"{{bt_b6:"{c}"}}'
seal = ['# 봉인 서고: 독서대 셋에 같은 색 책', sc('bk', 0)]
for c in 'rbg':
    seal += [f'execute {lec_ok(c)} run scoreboard players add #d6_bk bt_dg 1']
    seal += [f'execute if {m("ps", 0)} if block {P(LEC[c])} minecraft:lectern[has_book=true] {lec_ok(c, 'unless')} run ' + say(f'@a[{SEAL}]', f'{BOOKTXT[c][2]} 독서대에 다른 책이 있다', 'red')]
seal += [f'execute if {m("ps", 0)} if entity @a[{SEAL}] run title @a[{SEAL}] actionbar [{{"text":"맞게 올린 책: ","color":"yellow"}},{{"score":{{"name":"#d6_bk","objective":"bt_dg"}},"color":"gold"}},{{"text":" / 3","color":"yellow"}}]',
         f'execute if {m("ps", 0)} if {m("bk", 3)} run function bt_dungeon:d6/unseal']
W('d6/seal', seal)
W('d6/unseal', ['# 책 셋이 맞음: 봉인 문 + 수문 물 빠짐', sc('ps', 1), 'function bt_dungeon:d6/open_sealdoor'] + dev('수문', '열림')
   + [snd('block.water.ambient', .8, '568 44 2757', 2), snd('entity.player.splash.high_speed', .6, '568 44 2757'), say(f'@a[{V1}]', '봉인이 풀렸다. 문이 열리고 뿌리 밑 수문의 물이 빠졌다', 'green')])
# ---------------------------------------------------------------- 물건 다시 채움(5초마다): 없어진 책·열쇠·추
stk = ['# 서고 물건 세기: 상자 + 독서대 + 안에 있는 사람 + 떨어진 것. 모자라면 제 상자에', sc('tk', 0)]
for key, box, need in (('R', 'r', 1), ('B', 'b', 1), ('G', 'g', 1), ('KEY', 'key', 1), ('W', 'w', 6)):
    t = 't' + key.lower(); bp = (BOX[box]['x'], BOX[box]['y'], BOX[box]['z'])
    stk += [sc(t, 0), f'execute store result score #d6_n bt_dg if items block {P(bp)} container.* {pred(key)}', f'scoreboard players operation #d6_{t} bt_dg += #d6_n bt_dg']
    if key in 'RBG': stk.append(f'execute {lec_ok(key.lower())} run scoreboard players add #d6_{t} bt_dg 1')
    stk += [f'execute as @a[{V1}] run function bt_dungeon:d6/cnt_{key.lower()}', f'execute as @a[{V2}] run function bt_dungeon:d6/cnt_{key.lower()}',
            f'execute as @e[type=item,{V1}] if items entity @s contents {pred(key)} run function bt_dungeon:d6/cnti_{key.lower()}']
    W(f'd6/cnt_{key.lower()}', [f'execute store result score #d6_n bt_dg run clear @s {pred(key)} 0', f'scoreboard players operation #d6_{t} bt_dg += #d6_n bt_dg'])
    W(f'd6/cnti_{key.lower()}', ['execute store result score #d6_n bt_dg run data get entity @s Item.count', f'scoreboard players operation #d6_{t} bt_dg += #d6_n bt_dg'])
    for slot in [it[0] for it in BOX[box]['Items']]:                  # 모자란 만큼 빈 칸에 하나씩
        stk += [f'execute if {m(t, f"..{need - 1}")} unless items block {P(bp)} container.{slot} * run scoreboard players add #d6_{t} bt_dg 100',
                f'execute if {m(t, f"100..")} run item replace block {P(bp)} container.{slot} with {stack(key)} 1', f'execute if {m(t, f"100..")} run scoreboard players remove #d6_{t} bt_dg 99']
W('d6/stock', stk)
# ---------------------------------------------------------------- 증표
W('d6/shard', ['# 6호 증표: 첫 책의 방에 들어선 사람에게 한 번(점수 bt_shard6 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="뿌리 서고의 증표",minecraft:lore=["여섯째 증표 · 엘프 서쪽 숲","일곱 증표를 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:6b,bt_dungeon:"뿌리 서고"}] 1',
    'scoreboard players set @s bt_shard6 1', 'title @s times 10 60 20', 'title @s title {"text":"뿌리 서고의 증표","color":"light_purple","bold":true}', 'title @s subtitle {"text":"여섯째 증표를 얻었다","color":"gray"}',
    'tellraw @s [{"text":"뿌리 서고의 증표를 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다. 서쪽 레버를 당기면 열람 마당으로 올라가는 물기둥)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
# ---------------------------------------------------------------- 되돌림(첫 채우기도 이것)
R = ['# 6호 되돌림: 문·책장·다락문·승강·수문·독서대·상자·표지·촛불·떨어진 물건']
for k in DEVS:
    st_ = '열림' if k in DV['처음열림'] else '닫힘'
    if k in ('문_목록', '문_지도', '문_봉인'):
        lo = [p for p, b in DEVS[k][st_].items() if 'half=lower' in b][0]; up = [p for p, b in DEVS[k][st_].items() if 'half=upper' in b][0]
        R += [f'setblock {up.replace(",", " ")} minecraft:air', f'setblock {lo.replace(",", " ")} minecraft:air', f'setblock {lo.replace(",", " ")} minecraft:{DEVS[k][st_][lo]}', f'setblock {up.replace(",", " ")} minecraft:{DEVS[k][st_][up]}']
    elif k == '승강':
        R += [f'setblock {P(LV_F)} minecraft:air', 'fill 537 43 2747 537 61 2747 minecraft:air', f'setblock 537 42 2747 minecraft:packed_mud'] + dev(k, st_)
    elif k == '다락문':
        R += [f'setblock {P(LV_T)} minecraft:air'] + dev(k, st_)
    elif k == '수문':
        R += [b for b in dev(k, st_) if 'iron_bars' in b] + [b for b in dev(k, st_) if 'iron_bars' not in b]
    else: R += dev(k, st_)
for n in ('pc', 'pm', 'pd', 'ps', 'p1', 'pb', 'pt', 'pl', 'sw', 'nx', 'tk'): R.append(sc(n, 0))
for b in [BT['목록'], BT['지도'], BT['봉인'], BT['북동']] + BT['남동']:
    s0 = next(c['후'] for c in C if (c['x'], c['y'], c['z']) == tuple(b)).replace('minecraft:', ''); R.append(f'setblock {P(b)} minecraft:{s0}')
for l in DV['독서대']: R += [f'setblock {P(l["p"])} minecraft:air', f'setblock {P(l["p"])} minecraft:lectern[facing=south,has_book=false,powered=false]']
for c in [c for c in C if 'candle' in c['후'] and 'lit=true' in c['후']]: R.append(f"setblock {c['x']} {c['y']} {c['z']} {c['후']}")
for c in DV['상자']:
    nb = f'LootTable:"{c["보물표"]}"' if c.get('보물표') else 'Items:[' + ','.join(nbt_item(s, k, n) for s, k, n in c['Items']) + ']'
    R += [f"setblock {c['x']} {c['y']} {c['z']} minecraft:air", f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{{nb}}}"]
for s in DV['표지']: R += [f"setblock {s['x']} {s['y']} {s['z']} minecraft:air", f"setblock {s['x']} {s['y']} {s['z']} minecraft:{s['상태']}{{front_text:{{messages:[" + ','.join(f'"{t}"' for t in s['글']) + ']},is_waxed:1b}']
R += [f'kill @e[type=item,{V1}]', f'kill @e[type=item,{V2}]'] + [sc(n, v) for n, v in (('dirty', 0), ('idle', 0), ('fresh', 1))] + ['scoreboard players add #d6_count bt_dg 1', 'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 6호 뿌리 서고를 처음 상태로 되돌림","color":"gray"}']
W('d6/reset', R)
W('d6/first', ['# 6호 첫 채우기(한 번만): 옛 6호에서 남은 떨어진 물건 치우고 처음 상태', sc('new', 1), 'kill @e[type=item,x=505,y=38,z=2700,dx=95,dy=45,dz=82]', 'function bt_dungeon:d6/reset'])
W('now6', ['# 관리자: 6호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함)', 'function bt_dungeon:d6/reset'])
ADD = dict(load=['scoreboard objectives add bt_shard6 dummy'] + [f'scoreboard players add #d6_{n} bt_dg 0' for n in ('new', 'here', 'in', 'dirty', 'idle', 'fresh', 'count', 'pc', 'pm', 'pd', 'ps', 'p1', 'pb', 'pt', 'pl', 'sw', 'nx', 'tk', 'w', 'bk')],
           off=['schedule clear bt_dungeon:d6/fast'], loop=['function bt_dungeon:d6/check'])
json.dump(ADD, open(HERE / 'd6/더할줄.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('함수', len(N), '되돌림 줄', len(R), '가장 긴 줄', max(len(l) for f in F.rglob('*.mcfunction') for l in f.read_text(encoding='utf8').splitlines()))
if len(sys.argv) > 2 and sys.argv[1] == '합치기':
    T = Path(sys.argv[2]).resolve(); assert HERE in T.parents, '6 폴더 안에만 합침'
    shutil.copytree(HERE.parent / '바탕/bt_dungeon', T, dirs_exist_ok=True); TF = T / 'data/bt_dungeon/function'; shutil.copytree(F, TF, dirs_exist_ok=True)
    for n, L in ADD.items():
        t = (TF / f'{n}.mcfunction').read_text(encoding='utf8'); assert 'd6_' not in t and 'd6/' not in t
        (TF / f'{n}.mcfunction').write_text(t.rstrip('\n') + '\n' + '\n'.join(L) + '\n', encoding='utf8')
    print('합침', T)
