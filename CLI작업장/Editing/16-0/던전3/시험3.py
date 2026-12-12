r"""던전3 서버 시험 명령 파일 만들기: python -I -X utf8 시험3.py → 서버\in\01.txt (drv3.py 가 읽음). 각 보기 줄은 say 로 로그에 남음."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent; A = json.load(open(HERE / '활계산.json', encoding='utf8')); L = []
def w(s): L.append(f'#wait {s}')
def T(n): L.append(f'say === {n}')
def cond(name, c): L.append(f'execute if {c} run say {name} = 예'); L.append(f'execute unless {c} run say {name} = 아니오')
def state():
    cond('문열림', 'block 4535 95 905 minecraft:iron_door[open=true]')
    for i, x in enumerate((4542, 4545, 4548)): cond(f'등{i + 1}', f'block {x} 97 900 minecraft:redstone_lamp[lit=true]')
    cond('다락문열림', 'block 4548 94 925 minecraft:iron_trapdoor[open=true]')
def quiet():                                            # 되돌린 뒤 기억줄에 신호가 도는지: 0.1초 간격 12번
    for _ in range(12):
        L.append('execute ' + 'unless block {} 97 897 minecraft:repeater[powered=true] ' * 0 + ' '.join(f'unless block {x} 97 897 minecraft:repeater[powered=true]' for x in (4541, 4542, 4544, 4545, 4547, 4548)) + ' ' + ' '.join(f'if block {x} 97 900 minecraft:redstone_lamp[lit=false]' for x in (4542, 4545, 4548)) + ' run scoreboard players add #quiet bt_dg 1'); w(0.1)
    L.append('scoreboard players get #quiet bt_dg'); L.append('scoreboard players set #quiet bt_dg 0')
SL = [(82, 91), (92, 101)]
def base():
    for a, b in SL: L.append(f'clone 4507 {a} 896 4549 {b} 927 4507 {a - 142} 896 strict replace force')
def same():
    for a, b in SL: cond(f'처음과 같음 Y{a}-{b}', f'blocks 4507 {a} 896 4549 {b} 927 4507 {a - 142} 896 all')
def stock():
    cond('장화 있음', 'items block 4513 95 897 container.* minecraft:leather_boots'); cond('활 있음', 'items block 4548 95 912 container.* minecraft:bow'); cond('화살 있음', 'items block 4548 95 912 container.* minecraft:arrow'); cond('보물 있음', 'items block 4537 87 921 container.* minecraft:gold_ingot')
def shoot(i, k=0):
    o = A[f'과녁{i}'][k]; m = o['속도']; e = o['화살']; L.append(f'say 과녁{i} 화살 {o["선칸"]}에서'); L.append(f'summon minecraft:arrow {e[0]} {e[1]} {e[2]} {{Motion:[{m[0]}d,{m[1]}d,{m[2]}d],pickup:1b}}')
L += ['scoreboard players set #reset_sec bt_dg 10', 'forceload add 4496 880 4560 944']; w(8)
T('0 켬 전: now3 이 아무것도 안 함'); L.append('scoreboard players get #d3_built bt_dg'); L.append('setblock 4530 87 918 minecraft:candle[candles=4,lit=false]'); L.append('function bt_dungeon:now3'); w(1); cond('켬 전에 촛불이 되돌려짐(아니오여야)', 'block 4530 87 918 minecraft:candle[lit=true]'); w(1); stock(); state()
T('1 칸만 쓴 상태(붙임 전)에서 과녁 쏘기'); w(1)
for i in (1, 2, 3): shoot(i); w(2); state()
T('2 켬 + now3'); L.append('scoreboard players set #d3_built bt_dg 1'); L.append('function bt_dungeon:now3'); w(3); state(); stock(); L.append('data get block 4513 95 897 Items'); L.append('data get block 4547 96 913 front_text.messages'); L.append('execute as @e[type=arrow] run say 화살 남음')
T('기준 복사'); quiet(); base(); w(1); same()
L.append('scoreboard players set #d3_fresh bt_dg 0')   # 사람이 안에 있을 때와 같게
T('3 차례 바꿔 쏘기(3 → 1 → 2)')
for i, k in ((3, 5), (1, 20), (2, 8)): shoot(i, k); w(2); state()
w(5); T('3b 5초 뒤에도 열린 채'); state()
T('4 지름길 레버: 열림 → 10초 뒤 저절로 닫힘'); L.append('setblock 4547 93 925 minecraft:lever[face=ceiling,facing=west,powered=true]'); L.append('setblock 4548 95 926 minecraft:stone'); L.append('setblock 4548 95 925 minecraft:stone'); L.append('setblock 4548 95 925 minecraft:cave_air'); L.append('setblock 4548 95 926 minecraft:cave_air'); w(2); state(); w(11); state()
T('5 상자 비우고 자동 채움(사람 있음 흉내: #d3_in=1 로 채움 줄만)'); L += ['item replace block 4513 95 897 container.11 with minecraft:air', 'item replace block 4513 95 897 container.15 with minecraft:air', 'item replace block 4548 95 912 container.11 with minecraft:air', 'item replace block 4548 95 912 container.15 with minecraft:air', 'item replace block 4537 87 921 container.11 with minecraft:air']; stock()
for l in (HERE / 'd3/function/d3/check.mcfunction').read_text(encoding='utf8').splitlines():
    if 'unless items block' in l: L.append(l.replace('if score #d3_in bt_dg matches 1 ', ''))
w(1); stock(); L += ['item replace block 4513 95 897 container.11 with minecraft:air', 'item replace block 4548 95 912 container.11 with minecraft:air', 'setblock 4530 87 918 minecraft:candle[candles=4,lit=false]']
T('6 자동 되돌림(손댐=1, 10초)'); L += ['summon minecraft:item 4529.5 95.5 912.5 {Item:{id:"minecraft:dirt",count:1}}', 'scoreboard players set #d3_idle bt_dg 0', 'scoreboard players set #d3_dirty bt_dg 1']; w(6); T('6초'); state(); w(8); T('14초'); state(); stock(); cond('촛불 켜짐', 'block 4530 87 918 minecraft:candle[lit=true]'); cond('떨어진 물건', 'entity @e[type=item,x=4507,y=82,z=896,dx=42,dy=22,dz=31]'); cond('박힌 화살', 'entity @e[type=arrow,x=4507,y=82,z=896,dx=42,dy=22,dz=31]'); L.append('scoreboard players get #d3_count bt_dg')
quiet(); same()
L.append('scoreboard players set #d3_fresh bt_dg 0'); T('7 두 번째 풀기')
for i, k in ((2, 3), (3, 9), (1, 2)): shoot(i, k); w(2); state()
L.append('function bt_dungeon:now3'); w(3); T('7b 되돌림'); state(); stock(); quiet(); same()
T('7c 문 안쪽 단추(눌린 상태를 흉내)')
def poke(): L.extend(['setblock 4535 95 904 minecraft:stone', 'setblock 4535 95 904 minecraft:cave_air'])
L.append('setblock 4534 96 904 minecraft:stone_button[face=wall,facing=north,powered=true]'); poke(); w(1); state()
L.append('setblock 4534 96 904 minecraft:stone_button[face=wall,facing=north,powered=false]'); poke(); w(1); state(); same()
T('8 가루눈: 장화 없는 주민 / 장화 신은 주민')
L += ['summon minecraft:villager 4521.5 87.1 911.5 {Tags:["bare"],NoAI:0b,Silent:1b,attributes:[{id:"minecraft:movement_speed",base:0.0}]}', 'summon minecraft:villager 4521.5 87.1 914.5 {Tags:["boots"],Silent:1b,attributes:[{id:"minecraft:movement_speed",base:0.0}],equipment:{feet:{id:"minecraft:leather_boots",count:1}}}']
for i in range(8):
    for t in ('bare', 'boots'):
        L += [f'data get entity @e[tag={t},limit=1] Pos[1]', f'data get entity @e[tag={t},limit=1] TicksFrozen', f'data get entity @e[tag={t},limit=1] Health']
    w(0.5 if i < 5 else 4)
L += ['tp @e[tag=bare] 0 -100 0', 'tp @e[tag=boots] 0 -100 0']
T('9 조각·나감 함수(가짜 개체)'); L += ['summon minecraft:armor_stand 4530.5 87 924.5 {Tags:["fake","bt_d3_in"],NoGravity:1b}', 'execute as @e[tag=fake] run function bt_dungeon:d3/shard', 'scoreboard players get @e[tag=fake,limit=1] bt_shard3', 'execute as @e[tag=fake] run function bt_dungeon:d3/leave', 'tag @e[tag=fake] list', 'kill @e[tag=fake]']
L += ['clear @a *[minecraft:custom_data~{bt_d3:1b}]']; w(1)
T('끝'); w(1); L.append('stop')
(HERE / '서버/in/01.txt').write_text('\n'.join(L) + '\n', encoding='utf8'); print(len(L))
