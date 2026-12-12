r"""② 쏘는 자리 전부를 서버에서 실제로 쏨 + 처음 상태 대조(strict 복사) + 두 번 풀기. python -I -X utf8 시험4.py → 서버\in\01.txt"""
import json
from pathlib import Path
src = open(Path(__file__).resolve().parent / '시험3.py', encoding='utf8').read().split("L += ['scoreboard players set #reset_sec")[0]
exec(src.replace("replace force')", "strict replace force')"))
L += ['scoreboard players set #reset_sec bt_dg 10', 'forceload add 4496 880 4560 944']; w(8)
L += ['scoreboard players set #d3_built bt_dg 1', 'function bt_dungeon:now3']; w(3); T('기준'); quiet(); base(); w(1); same()
for rnd in (1, 2):
    T(f'{rnd}번째 풀기'); L.append('scoreboard players set #d3_fresh bt_dg 0')   # 사람이 안에 있을 때와 같게(치움이 날아가는 화살을 지우지 않게)
    for i, k in ((1, 2), (2, 8), (3, 5)) if rnd == 1 else ((3, 9), (2, 3), (1, 12)): shoot(i, k); w(2); state()
    if rnd == 1: T('자동 되돌림'); L += ['scoreboard players set #d3_idle bt_dg 0', 'scoreboard players set #d3_dirty bt_dg 1']; w(14)
    else: T('now3'); L.append('function bt_dungeon:now3'); w(3)
    state(); quiet(); same(); stock()
T('전수'); L += ['scoreboard players set #d3_fresh bt_dg 0', 'kill @e[type=arrow]']
for i in (1, 2, 3):
    for k, o in enumerate(A[f'과녁{i}']):
        e, m = o['화살'], o['속도']; L.append(f'say SHOT {i} {o["선칸"][0]} {o["선칸"][2]}'); L.append(f'summon minecraft:arrow {e[0]} {e[1]} {e[2]} {{Motion:[{m[0]}d,{m[1]}d,{m[2]}d]}}'); w(0.9)
        L.append('data get entity @e[type=arrow,limit=1] Pos'); L.append('kill @e[type=arrow]')
T('끝'); w(1); L.append('stop'); (HERE / '서버/in/01.txt').write_text('\n'.join(L) + '\n', encoding='utf8'); print(len(L))
