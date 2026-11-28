r"""12-12 동작 시험 실행(서버는 dt_drv.py로 먼저 띄움): python -I -X utf8 dt_run.py <old|new> [extra]
같은 명령 순서: 사례 1–5 설치(스냅 S1–S5) → 메뉴·미리보기 직접 호출 → 되돌리기 5회(스냅 U) → 저장·종료. extra = 새 판에만 있는 b223 설치·되돌리기."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name = sys.argv[1]; use(name)
from lib12 import send, do, wait, loglines, wait_idle, fl, logof
A = '@e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy,limit=1]'; T = '@e[tag=tester,limit=1]'
YAW = {0: 180, 1: -90, 2: 0, 3: 90}
#        이름,          번호, x,    z,    처음 방향 r, 돌리기 횟수, 뒤집기, 지면, 둘레(ym)
CASES = [('1_작은건물_그대로', 181, 2975, 5107, 0, 0, 0, 1, 3),
         ('2_뒤집음_한번돌림', 181, 3020, 5107, 0, 1, 1, 1, 3),
         ('3_큰건물_풍차', 88, 3160, 5127, 0, 0, 0, 1, 3),
         ('4_봉화등대망루', 222, 2978, 5139, 0, 0, 0, 1, 3),
         ('5_비우기만', 190, 3035, 5139, 0, 0, 0, 0, 1)]
if 'c123' in sys.argv: CASES = CASES[:3]
def say(l, m, lim=120): return do(l, m, lim)
def show(out, pats):
    for l in out:
        if any(p in l for p in pats) and 'blended' not in l: print('   ', re.sub(r'^\[[\d:]+\] \[[^\]]+\]: ', '', l)[:330])
def install(tag, n, x, z, r, rot, mir, gd, ym):
    print('##', name, tag)
    pre = ['forceload remove all', fl(x - 100, z - 100, x + 100, z + 100), '#wait 5', 'kill @e[tag=tester]',
           f'summon minecraft:armor_stand {x}.5 110 {z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b,Rotation:[{YAW[r]}f,0f]}}', '#wait 1',
           f'execute as {T} at @s run function bt_place:sel/{1000 + n}', '#wait 1.5',
           f'execute as {A} at @s run function bt_place:pvm with storage bt_place:s sel', f'execute as {A} at @s run function bt_place:hsm with storage bt_place:s sel', f'execute as {A} at @s run function bt_place:ov']
    for _ in range(rot): pre += [f'scoreboard players set {T} bt_p 21', f'execute as {T} at @s run function bt_place:ctl', '#wait 0.3']
    if mir: pre += [f'execute as {T} at @s run function bt_place:mirror', '#wait 0.3']
    pre += [f'scoreboard players set {T} bt_p 33', f'execute as {T} at @s run function bt_place:ground', f'execute as {T} at @s run function bt_place:gnd', f'data modify storage bt_place:s sel.gd set value {gd}',
            f'scoreboard players set {T} bt_p {35 + ym}', f'execute as {T} at @s run function bt_place:ymode', '#wait 1.2',
            f'execute as {A} at @s run function bt_place:pvm with storage bt_place:s sel', f'data get entity {A} Pos', 'data get storage bt_place:s sel.r', 'data get storage bt_place:s sel.gm', 'data get storage bt_place:s sel.gd', 'data get storage bt_place:s opt.ym',
            fl(x - 100, z - 100, x + 100, z + 100), '#wait 1', f'execute as {T} at @s run function bt_place:install', f'say GO_{n}']
    out = say(pre, f'GO_{n}'); show(out, ('Executed', 'Marker has', 'contents:', 'rror', 'ailed', 'nknown', 'xpected', 'ncorrect', "Can't", 'macro', 'nstantiat'))
    time.sleep(3); wait_idle(f'IDLE_{n}')
    out = say(['execute if entity @e[type=item] run say ITEMS_PRESENT', 'kill @e[type=item]', 'data get storage bt_place:s log[-1]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'gamerule random_tick_speed',
               fl(x - 100, z - 100, x + 100, z + 100), '#wait 2', 'save-all flush', '#wait 5', f'say SAVED_{n}'], f'SAVED_{n}')
    show(out, ('contents: {', '#c has', 'ITEMS', 'Gamerule', 'Killed'))
    snap(name, 'S' + tag[0])
def undo(i, x, z):
    out = say(['forceload remove all', 'kill @e[tag=tester]', fl(x - 100, z - 100, x + 100, z + 100), '#wait 5', f'summon minecraft:armor_stand {x}.5 150 {z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}}', '#wait 1', 'data get storage bt_place:s log[-1].label',
               f'execute as {T} at @s run function bt_place:undo', f'say UGO_{i}'], f'UGO_{i}'); show(out, ('contents: "', 'rror', 'ailed'))
    time.sleep(4); wait_idle(f'UIDLE_{i}')
    out = say(['kill @e[type=item]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', fl(x - 100, z - 100, x + 100, z + 100), '#wait 2', 'save-all flush', '#wait 5', f'say USAVED_{i}'], f'USAVED_{i}'); show(out, ('#c has',))
if 'extra' not in sys.argv:
    # S0: 시험 자리 전체를 한 번 불러 저장(두 판 모두 같은 출발점인지 볼 스냅)
    out = say(['gamerule random_tick_speed 0', 'datapack list enabled', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', fl(2880, 5010, 3090, 5230), fl(3091, 5010, 3250, 5230), '#wait 10', 'save-all flush', '#wait 6', 'say S0_SAVED'], 'S0_SAVED', 180)
    show(out, ('data pack', '#c has', 'Marked')); snap(name, 'S0')
    for c in CASES: install(*c)
    # 메뉴·대화창·기록 창(직접 호출)
    out = say(['kill @e[tag=tester]', 'summon minecraft:armor_stand 2990.5 110 5100.5 {Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b,Rotation:[180f,0f]}', '#wait 1'] +
              [f'execute as {T} at @s run function bt_place:{f}' for f in ('menu', 'dmain', 'dctl', 'logd', 'help', 'hello', 'pos', 'recent with storage bt_place:s sel', 'wand/give')] +
              [f'scoreboard players set {T} bt_p 100', f'execute as {T} at @s run function bt_place:catq', f'scoreboard players set {T} bt_p 110', f'execute as {T} at @s run function bt_place:catq'] +
              [f'dialog show @a bt_place:{k}' for k in ['main'] + [f'cat_{i}' for i in range(13)]] + ['say MENU_DONE'], 'MENU_DONE')
    show(out, ('Executed', 'rror', 'ailed', 'nknown', 'xpected', "Can't", 'No player'))
    for i, c in enumerate(reversed(CASES)): undo(i, c[2], c[3])
    snap(name, 'U')
else:
    install('6_새건물_b223', 223, 3020, 5107, 0, 0, 0, 1, 3)
    undo(9, 3020, 5107); snap(name, 'U2')
out = say(['kill @e[tag=tester]', 'kill @e[type=minecraft:marker,tag=bt_probe]', 'kill @e[type=minecraft:block_display,tag=bt_ghost]', f'kill {A}', 'forceload remove all', 'gamerule random_tick_speed 3', 'save-all flush', '#wait 5', 'say END'], 'END')
print('끝', name, '— 서버는 dt_stop.py로 내림')
