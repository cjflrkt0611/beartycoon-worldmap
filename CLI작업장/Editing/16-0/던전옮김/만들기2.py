r"""(12/13 옮김판) 1호 지하 왕묘·2호 기계 무덤 좌표를 새 자리로 옮겨 씀: 옛 좌표로 만든 뒤 d1·d2 함수 글만 sh() 로 옮김. 원본 ../던전반복/만들기.py
16-0 던전 되풀이 데이터팩 bt_dungeon 만들기(6호 뿌리 서고·2호 기계 무덤). python -I -X utf8 만들기.py
바탕: ../던전6/던전6_붙임.mcfunction(17줄 괄호 하나 고쳐 씀), ../던전2/던전2_붙임.mcfunction, 두 던전 칸 json(장치 칸 상태 확인).
규칙(체크 26절 ★): 던전 상자 범위에 사람이 없고 #reset_sec 초(기본 300) 지나면 되돌림. 사람이 한 번도 안 들어왔으면 안 함.
청크가 안 불러와졌으면 미룸(execute if loaded, 사람이 다가와 청크가 불러와지면 그때). 검사는 20틱마다 한 번.
조각은 마지막 방에 들어선 사람에게 한 사람당 한 번 give(점수 bt_shard6 / bt_shard2)."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parent; import sys; sys.path.insert(0, str(HERE)); from 옮김 import D1, D2, sh
P = HERE / 'bt_dungeon'; F = P / 'data/bt_dungeon/function'
for d in ('d6', 'd2', 'd1'): (F / d).mkdir(parents=True, exist_ok=True)
(P / 'data/minecraft/tags/function').mkdir(parents=True, exist_ok=True)
(P / 'pack.mcmeta').write_text(json.dumps({'pack': {'description': 'BearTycoon 던전 되풀이(1호 지하 왕묘·6호 뿌리 서고·2호 기계 무덤): 비면 5분 뒤 처음 상태, 조각은 한 사람에 한 번',
                                                    'min_format': [107, 1], 'max_format': [107, 1]}}, ensure_ascii=False), encoding='utf8')
(P / 'data/minecraft/tags/function/load.json').write_text(json.dumps({'values': ['bt_dungeon:load']}), encoding='utf8')
def W(name, lines): lines = [sh(l, {'d1': D1, 'd2': D2}.get(name[:2])) for l in lines]; (F / f'{name}.mcfunction').write_text('\n'.join(lines) + '\n', encoding='utf8')
def cells(f):
    d = json.load(open(f, encoding='utf8')); return {(c['x'], c['y'], c['z']): c['후'] for c in d['칸']}
C6 = cells(E / '던전6/던전6_칸.json'); C2 = cells(E / '던전2/던전2_칸.json'); C1 = cells(E / '소재다시/영묘던전_칸.json')
def st(C, p): return C[p].replace('minecraft:', '')
def loaded(x1, z1, x2, z2):
    return ' '.join(f'if loaded {cx*16} 0 {cz*16}' for cx in range(x1 >> 4, (x2 >> 4) + 1) for cz in range(z1 >> 4, (z2 >> 4) + 1))

# ---------------------------------------------------------------- 공통
W('load', [
    '# bt_dungeon 불러오기: 점수판·기본값, 20틱 고리 시작',
    'scoreboard objectives add bt_dg dummy',
    'scoreboard objectives add bt_shard6 dummy',
    'scoreboard objectives add bt_shard2 dummy',
    'scoreboard objectives add bt_shard1 dummy',
    'execute unless score #reset_sec bt_dg matches 1.. run scoreboard players set #reset_sec bt_dg 300',
    'scoreboard players add #d6_dirty bt_dg 0', 'scoreboard players add #d2_dirty bt_dg 0',
    'scoreboard players add #d6_idle bt_dg 0', 'scoreboard players add #d2_idle bt_dg 0',
    'scoreboard players add #d6_count bt_dg 0', 'scoreboard players add #d2_count bt_dg 0',
    'scoreboard players add #d1_dirty bt_dg 0', 'scoreboard players add #d1_idle bt_dg 0', 'scoreboard players add #d1_count bt_dg 0',
    'scoreboard players set #d2_built bt_dg 1', 'scoreboard players add #d2_new bt_dg 0', 'scoreboard players add #d1_new bt_dg 0',
    'schedule function bt_dungeon:loop 20t replace'])
W('loop', ['# 20틱마다: 세 던전 검사', 'schedule function bt_dungeon:loop 20t replace', 'function bt_dungeon:d1/check', 'function bt_dungeon:d6/check', '# 2호: 12/12 밤 정본에 씀(load 가 #d2_built 1 로 켬)', 'execute if score #d2_built bt_dg matches 1 run function bt_dungeon:d2/check'])
W('off', ['# 되풀이 멈춤(데이터팩을 빼기 전에)', 'schedule clear bt_dungeon:loop', 'schedule clear bt_dungeon:d2/sand', 'schedule clear bt_dungeon:d2/latch_end'])
W('time', ['# 관리자: 되돌림까지 기다리는 초를 바꿈. 예: /function bt_dungeon:time {s:300}', '$scoreboard players set #reset_sec bt_dg $(s)'])
W('now6', ['# 관리자: 6호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함)', 'function bt_dungeon:d6/reset'])
W('now2', ['# 관리자: 2호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함)', 'function bt_dungeon:d2/reset'])
W('now1', ['# 관리자: 1호를 바로 되돌림(청크가 불러와져 있어야 함, 안에 사람이 있어도 함). bt_tour16:fix_dungeon1 대신 써도 됨', 'function bt_dungeon:d1/reset'])

# ---------------------------------------------------------------- 6호 뿌리 서고
B6 = 'x=522,y=44,z=2719,dx=56,dy=33,dz=49'          # 칸 범위 x522–578, Y45–76, z2719–2768
LAST6 = 'x=523,y=47,z=2752,dx=16,dy=6,dz=15'        # 뿌리 서고 x523–539, z2752–2767
W('d6/check', [
    '# 6호: 안에 사람 → 손댄 표시·시간 0 / 비면 시간 +1초 / 다 지나고 청크가 불러와져 있으면 되돌림',
    f'execute store success score #d6_in bt_dg if entity @a[{B6},gamemode=!spectator]',
    'execute if score #d6_in bt_dg matches 1 run scoreboard players set #d6_dirty bt_dg 1',
    'execute if score #d6_in bt_dg matches 1 run scoreboard players set #d6_idle bt_dg 0',
    'execute if score #d6_in bt_dg matches 1 run scoreboard players set #d6_fresh bt_dg 0',
    f'execute if score #d6_in bt_dg matches 1 as @a[{LAST6},gamemode=!spectator] unless score @s bt_shard6 matches 1.. run function bt_dungeon:d6/shard',
    'execute if score #d6_in bt_dg matches 0 if score #d6_dirty bt_dg matches 1 run scoreboard players add #d6_idle bt_dg 1',
    f'execute if score #d6_dirty bt_dg matches 1 if score #d6_idle bt_dg >= #reset_sec bt_dg {loaded(522, 2719, 578, 2768)} run function bt_dungeon:d6/reset',
    '# 되돌린 뒤 엔티티가 늦게 불러와져도 떨어진 물건을 치움(사람이 들어올 때까지)',
    f'execute if score #d6_fresh bt_dg matches 1 if loaded 547 47 2762 run kill @e[type=item,{B6}]'])
W('d6/shard', [
    '# 6호 조각: 한 사람에 한 번(점수 bt_shard6 = 1 이면 이미 받음)',
    'give @s minecraft:echo_shard[minecraft:item_name="뿌리 서고의 조각",minecraft:lore=["여섯째 조각 · 엘프 서쪽 숲","일곱 조각을 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:6b,bt_dungeon:"뿌리 서고"}] 1',
    'scoreboard players set @s bt_shard6 1',
    'title @s times 10 60 20',
    'title @s title {"text":"뿌리 서고의 조각","color":"light_purple","bold":true}',
    'title @s subtitle {"text":"여섯째 조각을 얻었다","color":"gray"}',
    'tellraw @s [{"text":"뿌리 서고의 조각을 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
src6 = (E / '던전6/던전6_붙임.mcfunction').read_text(encoding='utf8')
bad = 'bt_dungeon:"뿌리 서고"}},{Slot:1b'; assert src6.count(bad) == 1
src6 = src6.replace(bad, 'bt_dungeon:"뿌리 서고"}}},{Slot:1b')        # 붙임 17줄 괄호 하나 빠짐(26.2가 함수 통째로 못 읽음)
L6 = []
for l in src6.splitlines():
    if l.startswith('#'): continue
    if l.startswith('setblock 531 48 2766 minecraft:chest'):          # 마지막 상자: 조각 빼고(조각은 give) 발광 열매·책
        l = 'setblock 531 48 2766 minecraft:chest[facing=north,type=single,waterlogged=false]{Items:[{Slot:0b,id:"minecraft:glow_berries",count:16},{Slot:1b,id:"minecraft:book",count:3}]}'
    if l.startswith('setblock 553 48 2766 minecraft:chest'):          # 돌 추 8개에 설명
        n0 = l.count('"minecraft:max_stack_size":1}'); assert n0 == 8
        l = l.replace('"minecraft:max_stack_size":1}', '"minecraft:max_stack_size":1,"minecraft:lore":["접시(오목한 금색 판)에 Q로 떨어뜨린다","촛불 수만큼"]}')
    if l.startswith('setblock 547 50 2757 minecraft:spruce_wall_sign'):  # 저울 표지: 더 알기 쉽게(4줄)
        l = 'setblock 547 50 2757 minecraft:spruce_wall_sign[facing=south,waterlogged=false]{front_text:{messages:["촛불 수만큼","돌 추를 금색 접시에","Q로 떨어뜨려라","틀리면 접시서 줍기"]},is_waxed:1b}'
    L6.append(l)
assert sum('flint' in l for l in L6) == 1 and not any('echo_shard' in l for l in L6)
reset6 = ['# 6호 되돌림: 다락문·레버, 퇴비통 0, 촛불, 블록 엔티티(상자 다시 채움·비교기·독서대·표지), 반전 횃불 다시 놓기(문 닫힘), 떨어진 물건 치우기',
          f'setblock 542 56 2740 minecraft:{st(C6, (542, 56, 2740))}',
          f'setblock 543 57 2740 minecraft:{st(C6, (543, 57, 2740))}']
for x in (552, 554, 556): reset6.append(f'setblock {x} 58 2742 minecraft:{st(C6, (x, 58, 2742))}')
reset6.append(f'setblock 547 48 2757 minecraft:{st(C6, (547, 48, 2757))}')
reset6 += L6
reset6 += [f'kill @e[type=item,{B6}]', 'scoreboard players set #d6_dirty bt_dg 0', 'scoreboard players set #d6_idle bt_dg 0',
           'scoreboard players set #d6_fresh bt_dg 1', 'scoreboard players add #d6_count bt_dg 1',
           'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 6호 뿌리 서고를 처음 상태로 되돌림","color":"gray"}']
W('d6/reset', reset6)

# ---------------------------------------------------------------- 2호 기계 무덤
B2 = 'x=4716,y=40,z=3083,dx=45,dy=23,dz=63'        # 새 자리 지상(Y70)까지 안 걸치게 dy 23
LAST2 = 'x=4727,y=45,z=3101,dx=6,dy=5,dz=8'         # 보물 묘실 x4727–4733, z3101–3109
W('d2/check', [
    '# 2호: 6호와 같은 규칙',
    '# 처음 한 번: 블록 엔티티(상자·항아리·표지·모래 무더기)를 채움. 청크가 불러와지면 저절로',
    f'execute if score #d2_new bt_dg matches 0 {loaded(4716, 3083, 4761, 3146)} run function bt_dungeon:d2/first',
    f'execute store success score #d2_in bt_dg if entity @a[{B2},gamemode=!spectator]',
    'execute if score #d2_in bt_dg matches 1 run scoreboard players set #d2_dirty bt_dg 1',
    'execute if score #d2_in bt_dg matches 1 run scoreboard players set #d2_idle bt_dg 0',
    'execute if score #d2_in bt_dg matches 1 run scoreboard players set #d2_fresh bt_dg 0',
    f'execute if score #d2_in bt_dg matches 1 as @a[{LAST2},gamemode=!spectator] unless score @s bt_shard2 matches 1.. run function bt_dungeon:d2/shard',
    'execute if score #d2_in bt_dg matches 0 if score #d2_dirty bt_dg matches 1 run scoreboard players add #d2_idle bt_dg 1',
    f'execute if score #d2_dirty bt_dg matches 1 if score #d2_idle bt_dg >= #reset_sec bt_dg {loaded(4716, 3083, 4761, 3146)} run function bt_dungeon:d2/reset',
    f'execute if score #d2_fresh bt_dg matches 1 if loaded 4742 53 3105 run kill @e[type=item,{B2}]'])
W('d2/shard', [
    '# 2호 조각: 한 사람에 한 번(점수 bt_shard2)',
    'give @s minecraft:echo_shard[minecraft:item_name="모래에 묻힌 기계 무덤의 조각",minecraft:lore=["둘째 조각 · 사막","일곱 조각을 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:2b,bt_dungeon:"기계 무덤"}] 1',
    'scoreboard players set @s bt_shard2 1',
    'title @s times 10 60 20',
    'title @s title {"text":"기계 무덤의 조각","color":"light_purple","bold":true}',
    'title @s subtitle {"text":"둘째 조각을 얻었다","color":"gray"}',
    'tellraw @s [{"text":"모래에 묻힌 기계 무덤의 조각을 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
src2 = (E / '던전2/던전2_붙임.mcfunction').read_text(encoding='utf8')
L2 = []
for l in src2.splitlines():
    if l.startswith('#'): continue
    if l.startswith('setblock 4728 46 3105 minecraft:chest'):
        l = 'setblock 4728 46 3105 minecraft:chest[facing=east,type=single,waterlogged=false]{Items:[{Slot:0b,id:"minecraft:gold_ingot",count:6},{Slot:1b,id:"minecraft:bread",count:6}]}'
    L2.append(l)
assert not any('echo_shard' in l for l in L2)
# ④ 모래 굴 안(x4757–4758, z3092–3097, Y53–58)은 모래·빈칸뿐이어야 fill 로 되살릴 수 있음
SAND = {}
for z in range(3092, 3098):
    for x in (4757, 4758):
        for y in range(53, 59):
            s = C2[(x, y, z)]; assert s in ('minecraft:sand', 'minecraft:cave_air'), (x, y, z, s)
            if s == 'minecraft:sand': SAND[z] = max(SAND.get(z, 0), y)
for z in range(3092, 3098): assert all(C2[(x, 52, z)].startswith('minecraft:piston_head') for x in (4757, 4758))
WIRE_CLR = st(C2, (4725, 51, 3094)); WIRE_LEV = st(C2, (4754, 53, 3093))
reset2 = ['# 2호 되돌림: ④ 모래(구덩이 비움 → 레버 켬 → 10틱 뒤 모래 더미), ② 걸쇠 지움(레드스톤 블록 6틱), 지름길 레버·다락문,',
          '# 블록 엔티티(의심스러운 모래·소리통·비교기·항아리·상자·표지), ③ 반전 횃불, 떨어진 물건·떨어지는 모래 치우기',
          f'kill @e[type=falling_block,{B2}]',
          'fill 4757 46 3092 4758 51 3097 minecraft:cave_air',
          'fill 4757 52 3092 4758 52 3097 minecraft:cave_air replace minecraft:sand',
          'execute if block 4754 53 3091 minecraft:lever[powered=false] run function bt_dungeon:d2/lever_on',
          'schedule function bt_dungeon:d2/sand 10t replace',
          'setblock 4725 51 3094 minecraft:redstone_block',
          'schedule function bt_dungeon:d2/latch_end 6t replace',
          f'setblock 4745 51 3117 minecraft:{st(C2, (4745, 51, 3117))}',
          f'setblock 4746 52 3117 minecraft:{st(C2, (4746, 52, 3117))}']
reset2 += L2
reset2 += [f'kill @e[type=item,{B2}]', 'scoreboard players set #d2_dirty bt_dg 0', 'scoreboard players set #d2_idle bt_dg 0',
           'scoreboard players set #d2_fresh bt_dg 1', 'scoreboard players add #d2_count bt_dg 1',
           'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 2호 기계 무덤을 처음 상태로 되돌림","color":"gray"}']
W('d2/reset', reset2)
W('d2/first', ['# 2호 첫 채우기(한 번만)', 'scoreboard players set #d2_new bt_dg 1', 'function bt_dungeon:d2/reset'])
W('d2/lever_on', ['# ④ 레버를 켜고 레버 옆 줄을 다시 놓아 힘을 퍼뜨림(→ 중계기 → 피스톤 뻗음)',
                  'setblock 4754 53 3091 minecraft:lever[face=wall,facing=north,powered=true]',
                  'setblock 4754 53 3093 minecraft:air', f'setblock 4754 53 3093 minecraft:{WIRE_LEV}'])
heads = ' '.join(f'if block {x} 52 {z} minecraft:piston_head' for z in (3092, 3097) for x in (4757, 4758))
sandL = ['# ④ 피스톤 머리가 다 있으면 모래 더미를 처음 꼴로, 없으면 다음 초에 다시 되돌림', 'scoreboard players set #d2_sand bt_dg 0',
         f'execute {heads} run scoreboard players set #d2_sand bt_dg 1',
         'execute if score #d2_sand bt_dg matches 1 run fill 4757 53 3092 4758 58 3097 minecraft:cave_air']
for z in range(3092, 3098): sandL.append(f'execute if score #d2_sand bt_dg matches 1 run fill 4757 53 {z} 4758 {SAND[z]} {z} minecraft:sand')
sandL += ['execute if score #d2_sand bt_dg matches 0 run scoreboard players set #d2_dirty bt_dg 1',
          'execute if score #d2_sand bt_dg matches 0 run scoreboard players operation #d2_idle bt_dg = #reset_sec bt_dg']
W('d2/sand', sandL)
W('d2/latch_end', ['# ② 걸쇠 지움 끝: 레드스톤 블록을 원래 줄로', f'setblock 4725 51 3094 minecraft:{WIRE_CLR}'])
# ---------------------------------------------------------------- 1호 지하 왕묘(팔각 영묘 지하)
B1 = 'x=2130,y=28,z=2693,dx=72,dy=36,dz=63'        # x2130–2202, Y28–64(지상 Y67– 은 뺌), z2693–2756
LAST1 = 'x=2160,y=30,z=2726,dx=19,dy=7,dz=16'       # 보물 묘실 안 x2160–2179, Y31–37, z2726–2742
FBOX1 = 'x=2187,y=31,z=2740,dx=14,dy=6,dz=1'        # ④ 액자 벽 앞(액자 4개 2189·2192·2195·2198, 33, 2741)
W('d1/first', ['# 1호 첫 채우기(새 자리에서 한 번만)', 'scoreboard players set #d1_new bt_dg 1', 'function bt_dungeon:d1/reset'])
W('d1/check', [
    '# 1호: 6호와 같은 규칙. 되돌린 뒤 사람이 들어올 때까지 1초마다 떨어진 물건과 늦게 불러와진 옛 액자를 치움',
    f'execute if score #d1_new bt_dg matches 0 {loaded(2130, 2693, 2202, 2756)} run function bt_dungeon:d1/first',
    f'execute store success score #d1_in bt_dg if entity @a[{B1},gamemode=!spectator]',
    'execute if score #d1_in bt_dg matches 1 run scoreboard players set #d1_dirty bt_dg 1',
    'execute if score #d1_in bt_dg matches 1 run scoreboard players set #d1_idle bt_dg 0',
    'execute if score #d1_in bt_dg matches 1 run scoreboard players set #d1_fresh bt_dg 0',
    f'execute if score #d1_in bt_dg matches 1 as @a[{LAST1},gamemode=!spectator] unless score @s bt_shard1 matches 1.. run function bt_dungeon:d1/shard',
    'execute if score #d1_in bt_dg matches 0 if score #d1_dirty bt_dg matches 1 run scoreboard players add #d1_idle bt_dg 1',
    f'execute if score #d1_dirty bt_dg matches 1 if score #d1_idle bt_dg >= #reset_sec bt_dg {loaded(2130, 2693, 2202, 2756)} run function bt_dungeon:d1/reset',
    '# 옛 액자(이번 되돌림 번호가 아닌 것)가 엔티티 늦게 불러오기로 나타나면 지움 → 액자 겹침 막기',
    f'execute if score #d1_fresh bt_dg matches 1 if loaded 2192 33 2741 as @e[type=item_frame,{FBOX1}] unless score @s bt_dg = #d1_count bt_dg run function bt_dungeon:d1/frame_old',
    f'execute if score #d1_fresh bt_dg matches 1 if loaded 2170 31 2734 run kill @e[type=item,{B1}]'])
W('d1/frame_old', ['# 옛 액자 하나 지움(점수 기록도 지움)', 'scoreboard players reset @s bt_dg', 'kill @s'])
W('d1/frame_tag', ['# 새 액자에 이번 되돌림 번호', 'scoreboard players operation @s bt_dg = #d1_count bt_dg'])
W('d1/shard', [
    '# 1호 조각: 한 사람에 한 번(점수 bt_shard1)',
    'give @s minecraft:echo_shard[minecraft:item_name="지하 왕묘의 조각",minecraft:lore=["첫째 조각 · 가운데 들","일곱 조각을 지하 왕묘의 제단에"],minecraft:rarity="epic",'
    'minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:custom_data={bt_shard:1b,bt_dungeon:"지하 왕묘"}] 1',
    'scoreboard players set @s bt_shard1 1',
    'title @s times 10 60 20',
    'title @s title {"text":"지하 왕묘의 조각","color":"light_purple","bold":true}',
    'title @s subtitle {"text":"첫째 조각을 얻었다","color":"gray"}',
    'tellraw @s [{"text":"지하 왕묘의 조각을 얻었다 ","color":"light_purple"},{"text":"(한 사람에 한 번. 상자의 다른 것은 누구나 가져갈 수 있다)","color":"gray"}]',
    'playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1'])
src1 = (E / '소재다시/영묘던전_붙임.mcfunction').read_text(encoding='utf8')
L1 = []; FR1 = []
for l in src1.splitlines():
    if l.startswith('#'): continue
    if l.startswith('summon minecraft:item_frame'): FR1.append(l); continue
    L1.append(l)
assert len(FR1) == 4 and sum('chest[' in l for l in L1) == 4 and not any('echo_shard' in l for l in L1)
def air_set(p):                                     # 레버·단추: 빈칸을 거쳐 놓아야 붙은 블록 이웃(문·다락문·전구)에 갱신이 감
    return [f'setblock {p[0]} {p[1]} {p[2]} minecraft:air', f'setblock {p[0]} {p[1]} {p[2]} minecraft:{st(C1, p)}']
LEV2, LEVS, BTN3, BULB3, TRAP = (2177, 46, 2710), (2135, 70, 2727), (2181, 46, 2697), (2181, 46, 2696), (2134, 71, 2727)
assert st(C1, LEV2).startswith('lever[') and 'powered=false' in st(C1, LEV2) and st(C1, LEVS).startswith('lever[') and 'powered=false' in st(C1, LEVS)
assert st(C1, BTN3).startswith('stone_button[') and st(C1, BULB3) == 'waxed_copper_bulb[lit=false,powered=false]' and st(C1, TRAP).startswith('iron_trapdoor[') and 'open=false' in st(C1, TRAP)
CAND1 = sorted(p for p, s in C1.items() if s.startswith('minecraft:candle[') and 'lit=true' in s)
reset1 = ['# 1호 되돌림: ② 문간 레버 끔(철문 닫힘), ③ 단추·구리 전구 꺼짐(다리 들어감), 지름길 레버 끔·다락문 닫음, 촛불 다시 켬,',
          '# ①④ 블록 엔티티(조각된 책장 빔 → 숨은 벽 닫힘, 비교기, 독서대, 상자 다시 채움), ④ 액자 지우고 다시 놓기(처음 회전), 떨어진 물건 치우기']
reset1 += air_set(LEV2) + air_set(LEVS) + [f'setblock {TRAP[0]} {TRAP[1]} {TRAP[2]} minecraft:{st(C1, TRAP)}']
reset1 += air_set(BTN3) + [f'setblock {BULB3[0]} {BULB3[1]} {BULB3[2]} minecraft:{st(C1, BULB3)}']
reset1 += [f'setblock {x} {y} {z} minecraft:{st(C1, (x, y, z))}' for (x, y, z) in CAND1]
reset1 += [f'execute as @e[type=item_frame,{FBOX1}] run function bt_dungeon:d1/frame_old']
# ④ C줄 깨우기: 칸 쓰기로 놓인 C줄은 힘 0 그대로(갱신 없음)라, 네 액자를 한꺼번에 맞추면 줄 힘이 0→0 이라 문 밑 횃불에 갱신이 안 가 문이 안 열림(서버 시험).
# 줄 한 칸을 다시 놓아 입력 횃불 힘을 다시 계산 → 처음 상태(C줄 켜짐)를 실제 값으로 맞춤
CW = (2189, 33, 2755)                                  # 입력 횃불(2189 33 2754) 바로 앞 줄 칸; assert st(C1, CW).startswith('redstone_wire[')
reset1 += [f'setblock {CW[0]} {CW[1]} {CW[2]} minecraft:air', f'setblock {CW[0]} {CW[1]} {CW[2]} minecraft:{st(C1, CW)}']
reset1 += L1
# 큰 묘실의 해골 둘·상자: 블록 엔티티가 없으면 안 보이거나 안 열림 → 다시 놓음(상자는 옛것과 같이 빈 것)
for q, s in (('2165 60 2717', 'skeleton_skull[powered=false,rotation=9]'), ('2165 60 2727', 'skeleton_skull[powered=false,rotation=13]'), ('2192 60 2722', 'chest[facing=west,type=single,waterlogged=false]')): reset1 += [f'setblock {q} minecraft:air', f'setblock {q} minecraft:{s}']
reset1 += ['scoreboard players add #d1_count bt_dg 1']
reset1 += [l.replace('{Facing:2b,', '{Tags:["bt_d1f"],Facing:2b,') for l in FR1]
reset1 += [f'execute as @e[type=item_frame,tag=bt_d1f,{FBOX1}] unless score @s bt_dg matches 1.. run function bt_dungeon:d1/frame_tag']
reset1 += [f'kill @e[type=item,{B1}]', 'scoreboard players set #d1_dirty bt_dg 0', 'scoreboard players set #d1_idle bt_dg 0',
           'scoreboard players set #d1_fresh bt_dg 1',
           'tellraw @a[tag=bt_dg_log] {"text":"[bt_dungeon] 1호 지하 왕묘를 처음 상태로 되돌림","color":"gray"}']
W('d1/reset', reset1)

n = sum(1 for _ in F.rglob('*.mcfunction'))
print('bt_dungeon 함수', n, '| 1호 되돌림 줄', len(reset1), '(촛불', len(CAND1), ') | 6호 되돌림 줄', len(reset6), '| 2호 되돌림 줄', len(reset2), '| 모래 높이', SAND)
