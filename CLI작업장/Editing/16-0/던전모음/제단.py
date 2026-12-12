"""1호 지하 왕묘 보물 묘실 남쪽: 일곱 조각의 제단(둥근 방)과 마지막 보물방. 세계 쓰기 없음 → 제단_칸.json, 제단_함수.json, 그림.
수정은 그 방에 있는 사람이 조각을 지녔거나 이미 받은 적이 있으면(점수) 빛난다 → 조각을 잃어버려도 막히지 않음. 일곱이 다 빛나면 남쪽 문이 열린다."""
import sys, json, collections; from pathlib import Path
HERE = Path(__file__).resolve().parent; E0 = HERE.parent; sys.path.insert(0, str(E0/'검토_1212')); sys.path.insert(0, str(E0/'던전옮김'))
from b1_입구안 import *
import b31_io as io; HERE = Path(__file__).resolve().parent
X0, Z0, X1, Z1 = 3670, 2495, 3730, 2565; w = W(X0, Z0, X1, Z1); V = w.V; V0 = w.V0; X0, Z0 = w.o
cx, cz, F = 3690, 2532, 23; WALL = ('deepslate_tiles', 'deepslate_bricks', 'cracked_deepslate_tiles', 'cracked_deepslate_bricks')
def inside(x, z): return np.hypot(x-cx, z-cz) <= 9.5
def ceil_(r): return F+6+int(round(4.4*np.sqrt(max(0, 1-(r/9.6)**2))))
for x in range(cx-12, cx+13):                         # 둥근 방
    for z in range(cz-12, cz+13):
        r = np.hypot(x-cx, z-cz)
        if r <= 9.5:
            t = ceil_(r)
            w.put(x, F, z, 'polished_deepslate' if abs(r-8.6) < .5 or abs(r-3.6) < .5 else w.mix(*WALL))
            for y in range(F+1, t+1): w.put(x, y, z, 'cave_air')
            n = min(ceil_(np.hypot(x+a-cx, z+b-cz)) if inside(x+a, z+b) else F+5 for a, b in ((1,0),(-1,0),(0,1),(0,-1)))
            for y in range(t+1, t+2): w.put(x, y, z, w.mix(*WALL))
        elif r <= 10.8:
            for y in range(F, F+8): w.put(x, y, z, w.mix(*WALL))
for a in range(8):                                     # 벽기둥
    t = np.radians(22.5+45*a); x, z = int(round(cx+9.1*np.cos(t))), int(round(cz+9.1*np.sin(t)))
    for y in range(F+1, F+6): w.put(x, y, z, 'polished_deepslate' if y in (F+1, F+5) else 'deepslate_tiles')
PED = [(1, cx, cz, 'gold_block', ('첫째 조각', '지하 왕묘')), (2, cx-5, cz-5, 'chiseled_sandstone', ('둘째 조각', '기계 무덤')), (3, cx-7, cz, 'blue_ice', ('셋째 조각', '얼음 굴')),
       (4, cx-5, cz+5, 'mud_bricks', ('넷째 조각', '잠긴 저장고')), (5, cx+5, cz+5, 'amethyst_block', ('다섯째 조각', '별똥 굴')), (6, cx+7, cz, 'moss_block', ('여섯째 조각', '뿌리 서고')), (7, cx+5, cz-5, 'spruce_planks', ('일곱째 조각', '밀수굴'))]
for i, x, z, b, _ in PED:                              # 바닥 금줄 + 받침
    n = max(abs(x-cx), abs(z-cz))
    for k in range(1, n): w.put(cx+round((x-cx)*k/n), F, cz+round((z-cz)*k/n), 'gilded_blackstone')
for x in range(cx-1, cx+2):
    for z in range(cz-1, cz+2): w.put(x, F+1, z, 'polished_deepslate')
for i, x, z, b, _ in PED:
    y = F+1+(i == 1); w.put(x, y, z, 'chiseled_deepslate' if i > 1 else b); w.put(x, y+1, z, b)
def crystal(i): x, z = next((p[1], p[2]) for p in PED if p[0] == i); return x, F+3+(i == 1), z
# 사람이 밟는 가운데 단은 한 칸 높이(오를 수 있음)
for z in range(2519, 2524):                            # 묘실 남벽 → 제단 방
    for x in range(cx-2, cx+3):
        for y in range(F, F+6):
            if abs(x-cx) <= 1 and F < y <= F+4: w.put(x, y, z, 'cave_air')
            elif z in (2520, 2521): w.put(x, y, z, 'polished_deepslate' if abs(x-cx) == 2 and y > F else w.mix(*WALL))
            elif z == 2519 and abs(x-cx) == 2 or y == F: w.put(x, y, z, 'polished_deepslate')
DOOR = [(x, y, 2542) for x in range(cx-1, cx+2) for y in range(F+1, F+5)]
def door(p): return 'gold_block' if p[1] == F+3 and p[0] == cx else 'gilded_blackstone' if p[1] == F+4 or p[0] == cx else 'polished_blackstone_bricks'
VR = (3684, 3696, 2545, 2554)                          # 마지막 보물방
for x in range(VR[0]-1, VR[1]+2):
    for z in range(VR[2]-1, VR[3]+2):
        for y in range(F, F+8):
            e = x in (VR[0]-1, VR[1]+1) or z in (VR[2]-1, VR[3]+1) or y == F+7
            w.put(x, y, z, w.mix('polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'gilded_blackstone') if e else 'cave_air' if y > F else ('gold_block' if (x-cx) % 4 == 0 and (z-2549) % 4 == 0 else w.mix('polished_blackstone_bricks', 'blackstone')))
for z in range(2541, 2545):
    for x in range(cx-2, cx+3):
        for y in range(F, F+6):
            if abs(x-cx) <= 1 and F < y <= F+4: w.put(x, y, z, 'cave_air')
            elif z >= 2542: w.put(x, y, z, 'polished_deepslate')
for p in DOOR: w.put(*p, door(p))
for x, z in ((3685, 2546), (3695, 2546), (3685, 2553), (3695, 2553)):
    for y in range(F+1, F+7): w.put(x, y, z, 'polished_blackstone' if y != F+3 else 'gilded_blackstone')
# 왕좌(뒤쪽 가운데)
for x in range(cx-2, cx+3): w.put(x, F+1, 2553, 'polished_blackstone'); w.put(x, F+1, 2552, 'polished_blackstone_stairs[facing=south]')
w.put(cx, F+2, 2553, 'polished_blackstone_stairs[facing=south]'); w.put(cx, F+1, 2554, 'polished_blackstone'); w.put(cx, F+2, 2554, 'gold_block'); w.put(cx, F+3, 2554, 'gilded_blackstone'); w.put(cx, F+4, 2554, 'gold_block')
for s in (-1, 1): w.put(cx+s, F+2, 2553, 'polished_blackstone'); w.put(cx+s, F+2, 2554, 'gilded_blackstone'); w.put(cx+s, F+1, 2554, 'polished_blackstone'); w.put(cx+2*s, F+1, 2554, 'polished_blackstone'); w.put(cx+2*s, F+2, 2554, 'candle[candles=4,lit=true]')
CH = [(3687, F+1, 2549, 'east'), (3693, F+1, 2549, 'west'), (cx, F+1, 2549, 'north')]
for x, y, z, f in CH: w.put(x, y, z, f'chest[facing={f}]')
# 등불: 제단 방 8, 문간, 보물방 5
def hang(x, z, b):
    y = F+2
    while N[V[y+1+64, z-Z0, x-X0]] in ('cave_air', 'air'): y += 1
    for k in range(y, F+6, -1): w.put(x, k, z, 'iron_chain[axis=y]')
    yy = min(y, F+6); w.put(x, yy, z, f'{b}[hanging=true]')
for a in range(8):
    t = np.radians(45*a+22.5); hang(int(round(cx+5.8*np.cos(t))), int(round(cz+5.8*np.sin(t))), 'soul_lantern')
hang(cx, 2544, 'lantern'); [hang(x, z, 'lantern') for x in (3687, 3693) for z in (2547, 2552)]; hang(cx-1, cz+4, 'soul_lantern'); hang(cx+1, cz-4, 'soul_lantern')
SIGN = []
def sign(x, y, z, f, L_): SIGN.append((x, y, z, f, list(L_)+['']*(4-len(L_)))); w.put(x, y, z, f'dark_oak_wall_sign[facing={f}]')
for i, x, z, b, t in PED:
    if i == 1: sign(x, F+2, z-1, 'north', t); continue
    f = 'south' if z < cz else 'north' if z > cz else 'east' if x < cx else 'west'; a, c = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}[f]; sign(x+a, F+2, z+c, f, t)
sign(cx-2, F+2, 2518, 'north', ('일곱 조각의 제단', '조각을 얻은 이가', '들어서면 그 수정이', '빛난다')); sign(cx+2, F+2, 2518, 'north', ('일곱 던전의 조각', '일곱이 모두', '빛나면 안쪽의', '금빛 문이 열린다'))
sign(cx-2, F+3, 2541, 'north', ('금빛 문', '일곱 수정이', '모두 빛나면', '열린다')) if N[V[F+3+64, 2541-Z0, cx-2-X0]] == 'cave_air' else None
# 목록
cells = [{'x': int(x+X0), 'y': int(y-64), 'z': int(z+Z0), '전': io.REG.keys[V0[y, z, x]], '후': io.REG.keys[V[y, z, x]]} for y, z, x in np.argwhere(V != V0)]
c = collections.Counter(q['전'].split('[')[0] for q in cells); print('칸', len(cells), c); bad = [q for q in cells if q['전'].split('[')[0] not in ('minecraft:stone', 'minecraft:deepslate') and q['z'] > 2519]; assert not bad, bad[:3]
print('범위', [(min(q[k] for q in cells), max(q[k] for q in cells)) for k in 'xyz'], 'z<=2519', [q for q in cells if q['z'] < 2519])
json.dump({'칸': cells}, open(HERE/'제단_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
HALL = f'x={cx-10},y={F},z=2520,dx=20,dy=12,dz=22'; VB = f'x={VR[0]-1},y={F},z=2543,dx={VR[1]-VR[0]+2},dy=7,dz=12'
SH = lambda i: f'minecraft:echo_shard[minecraft:custom_data~{{bt_shard:{i}b}}]'
A = ['# 일곱 조각의 제단: 방에 사람이 있을 때 1초마다. 조각을 지녔거나 받은 적이 있으면 그 수정이 빛남(여럿이 나눠 가져와도 됨)',
     f'execute unless entity @a[{HALL},gamemode=!spectator] if score #d1_gate bt_dg matches 0 run function bt_dungeon:d1/altar_dark',
     f'execute if entity @a[{VB},gamemode=!spectator] if score #d1_gate bt_dg matches 0 run function bt_dungeon:d1/altar_open',
     f'execute unless entity @a[{HALL},gamemode=!spectator] run return 0', 'execute if score #d1_gate bt_dg matches 1 run return 0', 'scoreboard players set #d1_lit bt_dg 0']
for i in range(1, 8):
    p = '%d %d %d' % crystal(i)
    A += [f'scoreboard players set #d1_h bt_dg 0', f'execute if entity @a[{HALL},gamemode=!spectator,scores={{bt_shard{i}=1..}}] run scoreboard players set #d1_h bt_dg 1',
          f'execute if items entity @a[{HALL},gamemode=!spectator] container.* {SH(i)} run scoreboard players set #d1_h bt_dg 1', f'execute if items entity @a[{HALL},gamemode=!spectator] weapon.offhand {SH(i)} run scoreboard players set #d1_h bt_dg 1',
          f'execute if score #d1_h bt_dg matches 1 unless block {p} minecraft:amethyst_cluster run playsound minecraft:block.amethyst_block.resonate block @a {p} 1.5 {0.7+.12*i:.2f}',
          f'execute if score #d1_h bt_dg matches 1 unless block {p} minecraft:amethyst_cluster run setblock {p} minecraft:amethyst_cluster[facing=up,waterlogged=false]',
          f'execute if score #d1_h bt_dg matches 0 if block {p} minecraft:amethyst_cluster run setblock {p} minecraft:cave_air', 'scoreboard players operation #d1_lit bt_dg += #d1_h bt_dg']
A += ['execute if score #d1_lit bt_dg matches 7 run function bt_dungeon:d1/altar_open', f'execute unless score #d1_lit bt_dg matches 7 as @a[{HALL},gamemode=!spectator] run title @s actionbar [{{"text":"빛나는 수정 ","color":"light_purple"}},{{"score":{{"name":"#d1_lit","objective":"bt_dg"}},"color":"gold"}},{{"text":" / 7","color":"gray"}}]']
CL = [f'setblock {x} {y} {z} minecraft:air' for x, y, z in DOOR]
O = ['# 금빛 문 열림(던전이 되돌려질 때까지 열린 채)', 'scoreboard players set #d1_gate bt_dg 1', f'fill {cx-1} {F+1} 2542 {cx+1} {F+4} 2542 minecraft:cave_air', f'playsound minecraft:block.end_portal.spawn block @a {cx} {F+3} 2540 0.6 1.3', f'particle minecraft:end_rod {cx}.5 {F+3} 2541.5 1.2 1.5 0.3 0.04 80',
     f'title @a[{HALL}] times 10 70 20', f'title @a[{HALL}] title {{"text":"일곱 조각이 모였다","color":"gold","bold":true}}', f'title @a[{HALL}] subtitle {{"text":"금빛 문이 열린다","color":"light_purple"}}']
DK = [f'setblock {"%d %d %d" % crystal(i)} minecraft:cave_air' for i in range(1, 8)]
R = ['# ── 제단·마지막 보물방 되돌림', 'scoreboard players set #d1_gate bt_dg 0', 'function bt_dungeon:d1/altar_dark'] + [f'setblock {p[0]} {p[1]} {p[2]} minecraft:{door(p)}' for p in DOOR]
IT = ['{Items:[{Slot:11b,id:"minecraft:gold_block",count:3},{Slot:13b,id:"minecraft:diamond",count:7},{Slot:15b,id:"minecraft:golden_apple",count:3}]}', '{LootTable:"minecraft:chests/buried_treasure"}', '{LootTable:"minecraft:chests/stronghold_library"}']
for (x, y, z, f), it in zip([CH[2], CH[0], CH[1]], IT): R += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:chest[facing={f},type=single,waterlogged=false]{it}']
for x, y, z, f, L_ in SIGN: R += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:dark_oak_wall_sign[facing={f},waterlogged=false]{{front_text:{{messages:{json.dumps(L_, ensure_ascii=False)},color:"yellow",has_glowing_text:1b}},is_waxed:1b}}']
R += [f'setblock {cx+2*s} {F+2} 2554 minecraft:candle[candles=4,lit=true,waterlogged=false]' for s in (-1, 1)]
CR = ['# 마지막 보물방: 왕관 한 사람에 한 번(bt_final)', 'give @s minecraft:golden_helmet[minecraft:item_name="지하 왕의 관",minecraft:lore=["일곱 던전을 모두 지난 이에게","지하 왕묘의 마지막 보물"],minecraft:rarity="epic",minecraft:enchantment_glint_override=true,minecraft:unbreakable={},minecraft:custom_data={bt_crown:1b}] 1',
      'scoreboard players set @s bt_final 1', 'title @s times 10 70 20', 'title @s title {"text":"지하 왕의 관","color":"gold","bold":true}', 'title @s subtitle {"text":"일곱 던전을 모두 지났다","color":"gray"}', 'playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1']
A.insert(1, f'execute if score #d1_gate bt_dg matches 1 as @a[{VB},gamemode=!spectator] unless score @s bt_final matches 1.. run function bt_dungeon:d1/crown')
json.dump({'altar': A, 'altar_open': O, 'altar_dark': ['# 수정 꺼짐']+DK, 'crown': CR, 'reset': R, 'load': ['scoreboard objectives add bt_final dummy', 'scoreboard players add #d1_gate bt_dg 0'], 'HALL': HALL, 'VB': VB}, open(HERE/'제단_함수.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    V2 = V.copy(); ac = ps(M+'amethyst_cluster[facing=up]')
    for i in range(1, 8): x, y, z = crystal(i); V2[y+64, z-Z0, x-X0] = ac
    o = (X0, Z0); V3 = V2.copy()
    for x, y, z in DOOR: V3[y+64, z-Z0, x-X0] = ps(M+'cave_air')
    ims = [label(eye(A_, o, cam, yaw, pit, W=760, Hh=440, far=60), t) for A_, cam, yaw, pit, t in ((V2, (3690.5, 25.6, 2514.5), 0, 2, '보물 묘실에서 남쪽'), (V2, (3690.5, 25.6, 2523.5), 0, 4, '제단 방 들머리(수정 일곱이 다 빛난 때)'), (V2, (3682.5, 29, 2526.5), -50, 24, '제단 방 비스듬히'), (V3, (3690.5, 26.5, 2543.5), 0, 10, '마지막 보물방'))]
    grid(ims, 2).save(PRE/'던전1_제단.png')
