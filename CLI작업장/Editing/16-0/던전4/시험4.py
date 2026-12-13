r"""던전4 서버 시험 명령 파일: python -I -X utf8 시험4.py → 서버\in\01.txt (drv4.py 가 읽음). 보기 줄은 say 로 로그에 남음."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent; DV = json.load(open(HERE / '던전4_장치.json', encoding='utf8')); L = []
def w(s): L.append(f'#wait {s}')
def T(n): L.append(f'say === {n}')
def cond(name, c): L.append(f'execute if {c} run say {name} = 예'); L.append(f'execute unless {c} run say {name} = 아니오')
LEV = {k: tuple(v) for k, v in DV['레버'].items()}
def P(p): return ' '.join(map(str, p))
def lever(n, on): L.append(f'setblock {P(LEV[n])} minecraft:lever[face=wall,facing=south,powered={"true" if on else "false"}]')
def scores(*ks): L.extend(f'scoreboard players get #d4_{k} bt_dg' for k in ks)
def state():
    cond('③문열림', 'block 1845 67 4398 minecraft:iron_door[open=true]'); cond('못문열림', 'block 1842 62 4408 minecraft:iron_door[open=true]')
    cond('못 위층 물', 'block 1850 66 4407 minecraft:water'); cond('못 바닥 물', 'block 1846 62 4408 minecraft:water')
    cond('개구리불 초록 켜짐', 'block 1858 69 4393 minecraft:verdant_froglight'); cond('다락문열림', 'block 1856 66 4416 minecraft:iron_trapdoor[open=true]')
    scores('frog', 'pipe', 'lv')
    L.append('say 레버 켜짐: ' + ' '.join(f'{n}'for n in LEV)); [cond(f'  레버 {n}', f'block {P(p)} minecraft:lever[powered=true]') for n, p in LEV.items()]
SL = [(53, 70), (71, 88)]
def base():
    for a, b in SL: L.append(f'clone 1812 {a} 4389 1858 {b} 4426 1812 {a - 63} 4389 strict replace force')
def same(detail=True):
    for a, b in SL: cond(f'처음과 같음 Y{a}-{b}', f'blocks 1812 {a} 4389 1858 {b} 4426 1812 {a - 63} 4389 all')
    if detail:
        for y in range(53, 89): L.append(f'execute unless blocks 1812 {y} 4389 1858 {y} 4426 1812 {y - 63} 4389 all run say 다른 층 Y{y}')
def wake():
    P_ = DV['못']
    for (a, b, c, d, e, f) in ((P_[0], P_[1], P_[2], P_[3], P_[4], P_[5]), (1827, 62, 4394, 1838, 62, 4405), (1813, 55, 4390, 1823, 56, 4410), (1846, 56, 4391, 1853, 56, 4397)):
        L.append(f'fill {a} {b} {c} {d} {e} {f} minecraft:water[level=1] replace minecraft:water'); L.append(f'fill {a} {b} {c} {d} {e} {f} minecraft:water replace minecraft:water')
    for (x, z, n, s) in ((1814, 4402, 2, 'soul_sand'), (1818, 4402, 2, 'soul_sand'), (1814, 4397, 1, 'magma_block'), (1814, 4392, 1, 'magma_block'), (1820, 4393, 2, 'magma_block')):
        for dx in range(n):
            for dz in range(n): L.append(f'setblock {x + dx} 54 {z + dz} minecraft:stone'); L.append(f'setblock {x + dx} 54 {z + dz} minecraft:{s}')
def click(i, k):
    cx, cy = DV['관'][i]
    for _ in range(k): L.append(f'setblock {cx} {cy} 4400 minecraft:stone_button[face=wall,facing=south,powered=true]'); w(0.3)
def solve_frog():
    for n in ('초록', '분홍', '노랑'): lever(n, 1); w(0.4)
def solve_pipe():
    for i, k in enumerate((2, 3, 1, 2, 1, 2)): click(i, k)
L += ['scoreboard players set #reset_sec bt_dg 10', 'forceload add 1808 4384 1871 4431']; w(8)
T('0 첫 채우기(저절로)'); scores('new', 'count', 'r0', 'r5'); L += ['data get block 1856 57 4395 Items', 'data get block 1850 57 4390 LootTable', 'data get block 1840 83 4425 front_text']; state()
T('기준 복사'); base(); w(1); same(False)
T('물 깨우기 → 15초 → 처음과 같음(물 샘·흐름 0)'); wake(); w(15); same()
L.append('summon minecraft:armor_stand 1850 67 4394 {Tags:["sim"],NoGravity:1b,Marker:1b,Invisible:1b}'); w(2)
T('3a 노랑부터(틀림)'); lever('노랑', 1); w(0.5); state()
T('3b 초록 → 노랑(둘째 틀림)'); lever('초록', 1); w(0.4); scores('frog'); lever('노랑', 1); w(0.5); state()
T('3c 하늘 하나(틀림)'); lever('하늘', 1); w(0.5); scores('frog'); cond('하늘 올라감', 'block 1849 68 4390 minecraft:lever[powered=false]')
T('3d 초록 → 분홍 → 노랑'); solve_frog(); w(0.5); state()
T('3e 개구리불 보여 주기 멈춤(풀린 뒤 셋 다 켜짐)'); w(2); cond('노랑 켜짐', 'block 1858 69 4390 minecraft:ochre_froglight'); cond('분홍 켜짐', 'block 1858 70 4397 minecraft:pearlescent_froglight')
T('1a 관: 윗줄1만 맞춤(2번)'); click(0, 2); w(0.3); scores('w0', 'w1', 'p0', 'pipe'); L.append('data get block 1848 71 4399'); L.append('execute if block 1847 71 4399 minecraft:light_blue_concrete run say 윗줄1 왼팔 하늘색')
T('1b 나머지'); [click(i, k) for i, k in ((1, 3), (2, 1), (3, 2), (4, 1))]; scores('w4', 'w5', 'pipe'); click(5, 2); w(0.3); scores('pipe', 'lv', 'p5')
cond('배수구 하늘색', 'block 1856 68 4399 minecraft:light_blue_concrete'); w(1.5); T('1c 1.5초 뒤'); state(); w(3); T('1d 4.5초 뒤'); state()
T('1e 다 빠진 못 10초 그대로(물 샘 없음)'); w(10); L.append('data get block 1850 66 4407'); same(False); cond('못 바닥 마름', 'block 1850 62 4407 minecraft:cave_air'); cond('못 위층 마름', 'block 1850 66 4407 minecraft:cave_air'); cond('2층 계단 마름', 'block 1840 61 4408 minecraft:cave_air')
T('1f 풀린 뒤 단추를 눌러도 안 돌아감'); click(0, 1); scores('r0', 'pipe'); cond('단추 눌린 채', 'block 1848 71 4400 minecraft:stone_button[powered=true]')
T('2 흘림잎: 주민을 잎 위에'); L.append('summon minecraft:villager 1834.5 67.2 4404.5 {Tags:["leaf"],Silent:1b,attributes:[{id:"minecraft:movement_speed",base:0.0}]}'); w(0.3); L.append('data get entity @e[tag=leaf,limit=1] Pos[1]'); w(2.5)
L += ['data get entity @e[tag=leaf,limit=1] Pos[1]', 'data get entity @e[tag=leaf,limit=1] Health', 'data get block 1834 66 4404']; L.append('execute if block 1834 66 4404 minecraft:big_dripleaf[tilt=full] run say 잎 기울어짐(full)')
w(6); L.append('execute if block 1834 66 4404 minecraft:big_dripleaf[tilt=none] run say 잎 바로 섬')
T('4 물기둥: 높은관 밑 / 낮은관 밑 / 초록·주황·하늘 위'); L += [
    'summon minecraft:villager 1818.5 55.1 4402.5 {Tags:["up"],Silent:1b}', 'summon minecraft:villager 1814.5 55.1 4402.5 {Tags:["lo"],Silent:1b}',
    'summon minecraft:villager 1820.5 67.2 4393.5 {Tags:["g"],Silent:1b}', 'summon minecraft:villager 1814.5 67.2 4397.5 {Tags:["o"],Silent:1b}', 'summon minecraft:villager 1814.5 67.2 4392.5 {Tags:["b"],Silent:1b}',
    'effect give @e[type=villager,tag=g] minecraft:fire_resistance 30 0 true', 'effect give @e[type=villager,tag=o] minecraft:fire_resistance 30 0 true', 'effect give @e[type=villager,tag=g] minecraft:water_breathing 30 0 true', 'effect give @e[type=villager,tag=o] minecraft:water_breathing 30 0 true']
for t_ in range(4):
    w(1.5)
    for t in ('up', 'lo', 'g', 'o', 'b'): L.append(f'data get entity @e[tag={t},limit=1] Pos')
L += [f'data get entity @e[tag={t},limit=1] Health' for t in ('g', 'o', 'b')]
L += ['kill @e[type=villager]']
T('9 조각·저장고(갑옷 거치대)'); L += ['summon minecraft:armor_stand 1848.5 57 4395.5 {Tags:["fake","sim"],NoGravity:1b}', 'execute as @e[tag=fake] run function bt_dungeon:d4/shard', 'scoreboard players get @e[tag=fake,limit=1] bt_shard4', 'kill @e[tag=fake]']
T('10 지름길 레버 → 다락문, 10초 뒤 닫힘'); L += ['setblock 1855 65 4416 minecraft:lever[face=ceiling,facing=west,powered=true]', 'setblock 1856 67 4416 minecraft:stone', 'setblock 1856 67 4416 minecraft:cave_air']; w(1.5); state(); w(11); T('10b 11초 뒤'); state()
T('11 자동 되돌림(10초)'); L += ['kill @e[type=armor_stand,tag=sim]', 'summon minecraft:item 1832.5 67.5 4420.5 {Item:{id:"minecraft:dirt",count:1}}', 'item replace block 1856 57 4395 container.11 with minecraft:air']; w(6); T('11a 6초'); scores('count', 'idle'); w(9); T('11b 15초'); scores('count'); state()
cond('떨어진 물건', 'entity @e[type=item,x=1812,y=53,z=4389,dx=46,dy=26,dz=35]'); L.append('data get block 1856 57 4395 Items'); w(5); T('11c 되돌린 뒤 5초(물 흐름 멎음)'); same()
T('12 두 번째 풀기 → now4'); L.append('summon minecraft:armor_stand 1850 67 4394 {Tags:["sim"],NoGravity:1b,Marker:1b,Invisible:1b}'); w(2); solve_frog(); w(0.5); solve_pipe(); w(5); state()
L += ['kill @e[type=armor_stand,tag=sim]', 'function bt_dungeon:now4']; w(5); T('12b now4 뒤'); state(); same()
T('끝'); w(1); L.append('stop')
(HERE / '서버/in').mkdir(exist_ok=True); (HERE / '서버/in/01.txt').write_text('\n'.join(L) + '\n', encoding='utf8'); print(len(L))
