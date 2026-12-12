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

# 시험5: 붙임 전 과녁3 실패 원인 — 같은 화살을 여러 번, 화살·과녁·줄을 찍음
L += ['forceload add 4496 880 4560 944']; w(8)
def probe():
    L.append('data get entity @e[type=arrow,limit=1,sort=nearest,x=4547,y=97,z=900] Pos')
    cond('과녁3힘', 'block 4547 97 900 minecraft:target[power=0]')
    for n, p in (('중계899', '4547 97 899'), ('중계897a', '4547 97 897'), ('중계897b', '4548 97 897')): cond(n, f'block {p} minecraft:repeater[powered=true]')
T('가 붙임 전, 1→2→3 그대로')
for i in (1, 2): shoot(i); w(2)
shoot(3); w(0.3); probe(); w(0.3); probe(); w(1.5); state()
for r in range(6):
    T(f'나{r} 화살3 다시'); L.append('kill @e[type=arrow]'); shoot(3); w(0.3); probe(); w(0.3); probe(); w(1.5); state()
L += ['scoreboard players set #d3_built bt_dg 1']
for r in range(12):
    T(f'다{r} 붙임 뒤 세 과녁'); L += ['function bt_dungeon:now3']; w(2); L += ['scoreboard players set #d3_fresh bt_dg 0']
    for i in [(1,2,3),(2,3,1),(3,1,2),(3,2,1),(1,3,2),(2,1,3)][r % 6]: shoot(i, r); w(1.2); 
    state()
T('끝'); w(1); L.append('stop'); (HERE / '서버/in/01.txt').write_text('\n'.join(L) + '\n', encoding='utf8'); print(len(L))
