"""0. 시험 설치: 아즈텍 작은 집(b190)·옛 왕국 이정표(b206)를 빈 고원에 설치 → 판독 → 되돌리기 → 백업과 비교"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
import cmpw
step = sys.argv[1]
T = [('b190', 0, 2975, 5105), ('b206', 0, 3010, 5105)]
if step == 'inst':
    brief(do(['gamerule random_tick_speed 0'], 'x', 3))
    for n, r, x, z in T:
        L = do(inst_lines(n, r, x, None, z, None, 3, 'T0' + n) + after_lines(x, z, 'T0' + n), f'T0{n}_SAVED'); brief(L)
if step == 'check':
    log = storage(WD / 'data/bt_place/command_storage.dat'); 
    W = World(WD); out = {}
    for e in json.load(open(E / 't0_log.json', encoding='utf8')):
        res, P, K, A = cmpw.cmp(W, e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], e.get('gd', 0)); out[e['n']] = dict(기록=e, 대조=res); print(e['n'], e['label'], (e['x'], e['y'], e['z']), res)
    json.dump(out, open(Q / '0_시험설치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
if step == 'undo':
    for i in range(2):
        L = do(['kill @e[tag=tester]', fl(2900, 5030, 3080, 5180), '#wait 3', 'summon minecraft:armor_stand 2990.5 120 5100.5 {Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}', '#wait 1', 'data get storage bt_place:s log[-1].label', f'say UNDO{i}_SENT',
                'execute as @e[tag=tester,limit=1] at @s run function bt_place:undo', '#wait 4', f'#poll 120 UNDO{i}_IDLE'] + after_lines(2990, 5100, f'UNDO{i}'), f'UNDO{i}_SAVED'); brief(L)
if step == 'diff':
    a = World(BK).box(2850, 40, 4980, 3130, 200, 5230); b = World(WD).box(2850, 40, 4980, 3130, 200, 5230); d = a != b; nm = names()
    print('시험 자리 둘레 280×250 상자, 백업과 다른 칸', int(d.sum()))
    yy, zz, xx = np.nonzero(d)
    for i in range(min(20, len(yy))): print(xx[i] + 2850, yy[i] + 40, zz[i] + 4980, io.REG.keys[a[yy[i], zz[i], xx[i]]], '→', io.REG.keys[b[yy[i], zz[i], xx[i]]])
