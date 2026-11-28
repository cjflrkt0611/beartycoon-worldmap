r"""12-12 3차: 설치 도중 ① 표시 지우기(cancel) ② sel 지우기 를 했을 때 설치가 끝까지 가는지. 서버(f2)가 떠 있을 때: python -I -X utf8 -u dt_t3.py f2
사례 1과 같은 자리·옵션(b181, 2975·5107, 지면 넣기, 마당+비탈)으로 설치해 결과를 옛 판 스냅 old_S1 과 칸 단위로 비교한다."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name = sys.argv[1]; use(name)
from lib12 import send, do, wait, loglines, fl, logof
A = '@e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy,limit=1]'; T = '@e[tag=tester,limit=1]'; X, Z = 2975, 5107
ns = {'__file__': str(HERE / 'dt_cmp.py')}; exec(compile(open(HERE / 'dt_cmp.py', encoding='utf8').read().split("tags = ['S0'")[0], 'h', 'exec'), ns); diff = ns['diff']
def body(out): return [re.sub(r'^\[[\d:]+\] \[[^\]]+\]: ', '', l) for l in out if 'blended' not in l]
def idle(mark, lim=90):
    s = len(loglines()); t0 = time.time()
    while time.time() - t0 < lim:
        send([f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] unless data storage bt_place:s uwait run say {mark}'])
        ok, h, n = wait(r'\] ' + re.escape(mark) + r'\b', 1, 1.2, s)
        if ok: return round(time.time() - t0, 1)
    return None
def start(tag):
    pre = ['forceload remove all', fl(X - 100, Z - 100, X + 100, Z + 100), '#wait 5', 'kill @e[tag=tester]', f'summon minecraft:armor_stand {X}.5 110 {Z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b,Rotation:[180f,0f]}}', '#wait 1',
           f'execute as {T} at @s run function bt_place:sel/1181', '#wait 1.5', f'scoreboard players set {T} bt_p 33', f'execute as {T} at @s run function bt_place:ground', 'data modify storage bt_place:s sel.gd set value 1',
           f'scoreboard players set {T} bt_p 38', f'execute as {T} at @s run function bt_place:ymode', '#wait 1', fl(X - 100, Z - 100, X + 100, Z + 100), f'execute as {T} at @s run function bt_place:install', f'say GO_{tag}']
    do(pre, f'GO_{tag}', 60)
def finish(tag, rep):
    t = idle(f'IDLE_{tag}'); rep['바쁨 표지 사라짐'] = (t is not None); rep['사라질 때까지(초)'] = t
    out = body(do(['execute if entity @e[type=minecraft:marker,tag=bt_busy] run say STILL_BUSY', 'data get storage bt_place:s qs', 'kill @e[type=item]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'data get storage bt_place:s log[-1]',
                   'data get storage bt_place:s mat', 'data get storage bt_place:s sel.n', 'gamerule random_tick_speed', 'gamerule max_block_modifications', fl(X - 100, Z - 100, X + 100, Z + 100), '#wait 2', 'save-all flush', '#wait 5', f'say SV_{tag}'], f'SV_{tag}', 60))
    rep['끝난 뒤 응답'] = [l[:400] for l in out if any(k in l for k in ('STILL', 'contents', '#c has', 'Gamerule', 'Found no', 'rror'))]
    d = snap(name, tag); n, ex, be, top = diff(HERE / 'snap' / 'old_S1', d); rep['옛 판 사례 1 결과와 다른 칸'] = n; rep['블록 엔티티 차이'] = be; rep['다른 칸 예'] = ex[:6]; rep['종류'] = top[:6]
    for k, v in rep.items(): print('  ', k, ':', str(v)[:700])
rep = {}
do(['gamerule random_tick_speed 0', fl(2880, 5010, 3090, 5230), fl(3091, 5010, 3250, 5230), '#wait 10', 'save-all flush', '#wait 6', 'say S0_SAVED'], 'S0_SAVED', 120); snap(name, 'T0')
print('출발점이 옛 판 S0와 같은가:', diff(HERE / 'snap' / 'old_S0', HERE / 'snap' / f'{name}_T0')[0], '칸 다름')
# ① 설치 도중 표시 지우기 두 번(1.0초 뒤 = 보관·둘레 정리 단계, 2.6초 뒤 = 조각 놓기 가까이)
print('## ① 설치 도중 cancel'); r = rep['cancel'] = {}; start('C')
for dt_, tg in ((1.0, 'a'), (1.6, 'b')):
    time.sleep(dt_)
    out = body(do(['title @a actionbar ""', 'data get storage bt_place:s qs', f'execute as {T} at @s run function bt_place:cancel', 'execute if entity @e[type=minecraft:marker,tag=bt_busy] run say BUSY_AFTER_CANCEL', 'execute if data storage bt_place:s sel.n run say SEL_KEPT', f'say CX_{tg}'], f'CX_{tg}', 20))
    r[f'cancel {tg}'] = [l[:160] for l in out if any(k in l for k in ('contents', 'cancel', 'BUSY', 'SEL', 'rror'))]
finish('C', r)
# 되돌리기 → 설치 전과 같은지
do(['kill @e[tag=tester]', fl(X - 100, Z - 100, X + 100, Z + 100), f'summon minecraft:armor_stand {X}.5 250 {Z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}}', '#wait 1', f'execute as {T} at @s run function bt_place:undo', 'say UGO'], 'UGO', 30); time.sleep(4); idle('UIDLE')
out = body(do(['kill @e[type=item]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', fl(X - 100, Z - 100, X + 100, Z + 100), '#wait 2', 'save-all flush', '#wait 5', 'say USV'], 'USV', 60))
d = snap(name, 'CU'); print('   되돌린 뒤 ↔ 설치 전 다른 칸:', diff(HERE / 'snap' / f'{name}_T0', d)[0], [l for l in out if '#c has' in l])
# ② 설치 도중 sel 지우기(1.5초 뒤)
print('## ② 설치 도중 data remove storage bt_place:s sel'); r = rep['sel 지움'] = {}; start('R'); time.sleep(1.5)
out = body(do(['data get storage bt_place:s qs', 'data remove storage bt_place:s sel', 'say RX'], 'RX', 20)); r['지울 때'] = [l[:160] for l in out if 'contents' in l or 'Removed' in l or 'Modified' in l or 'rror' in l]
finish('R', r)
if not r['바쁨 표지 사라짐']:
    out = body(do(['data get storage bt_place:s qs', 'data get entity @e[type=minecraft:marker,tag=bt_busy,limit=1] Pos', 'schedule clear bt_place:qrun', 'say STUCKQ'], 'STUCKQ', 20)); r['멈춘 자리'] = [l[:200] for l in out]
json.dump(rep, open(HERE / f'dt_3차_도중시험_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print('끝')
