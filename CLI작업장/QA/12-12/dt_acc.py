r"""12-12 2차 쌓임 시험(서버는 dt_drv.py <이름> <메모리>로 먼저 띄움): 서로 다른 건물을 고르기 → 미리보기 → 설치 → 되돌리기 한 묶음씩 이어서, 몇 채째에 메모리 부족이 나는지.
python -I -X utf8 -u dt_acc.py <이름> [최대 채 수=60]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60; use(name)
from lib12 import send, do, wait, loglines, fl
A = '@e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy,limit=1]'; T = '@e[tag=tester,limit=1]'
man = json.load(open(PACKS['new'].parent / '목록.json', encoding='utf8'))
ok_ = [e for e in man if e['n'] != 'b000' and max(e['W'], e['L']) <= 70]
pick = [ok_[int(i * len(ok_) / N)] for i in range(N)]          # 목록 전체에 고르게(작은 것·큰 것 섞임)
X, Z = 2990, 5100; rep = []; t00 = time.time()
def dead():
    Ls = loglines(); return any('OutOfMemoryError' in l for l in Ls[-400:]) or any('Stopping server' in l or 'crash report' in l for l in Ls[-60:])
def idle(mark, lim=240):
    s = len(loglines()); t0 = time.time()
    while time.time() - t0 < lim:
        send([f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] unless data storage bt_place:s uwait run say {mark}'])
        ok, h, n = wait(r'\] ' + re.escape(mark) + r'\b', 1, 1.2, s)
        if ok: return True
        if dead(): return False
    return False
do(['gamerule random_tick_speed 0', fl(X - 100, Z - 100, X + 100, Z + 100), '#wait 8', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'say ACC_READY'], 'ACC_READY', 120)
res = '60채까지 안 남' if N == 60 else f'{N}채까지 안 남'
for i, e in enumerate(pick, 1):
    n = int(e['n'][1:]); t0 = time.time(); s0 = len(loglines())
    out = do(['kill @e[tag=tester]', fl(X - 100, Z - 100, X + 100, Z + 100), f'summon minecraft:armor_stand {X}.5 110 {Z + 2}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b,Rotation:[180f,0f]}}', '#wait 0.6',
              f'execute as {T} at @s run function bt_place:sel/{1000 + n}', '#wait 1.2', f'execute as {A} at @s run function bt_place:pvm with storage bt_place:s sel', f'execute as {A} at @s run function bt_place:hsm with storage bt_place:s sel',
              fl(X - 100, Z - 100, X + 100, Z + 100), f'execute as {T} at @s run function bt_place:install', f'say AGO_{i}'], f'AGO_{i}', 60)
    time.sleep(2); a = idle(f'AI_{i}')
    c1 = None
    if a:
        out = do(['kill @e[type=item]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'data get storage bt_place:s log[-1].n', fl(X - 100, Z - 100, X + 100, Z + 100),
                  'kill @e[tag=tester]', f'summon minecraft:armor_stand {X}.5 250 {Z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}}', '#wait 0.5',
                  f'execute as {T} at @s run function bt_place:undo', f'say UGO_{i}'], f'UGO_{i}', 60)
        m = [l for l in out if '#c has' in l]; c1 = int(re.search(r'has (\d+)', m[-1]).group(1)) if m else None
        inst = any(f'"{e["n"]}"' in l for l in out)
        time.sleep(2); b = idle(f'UI_{i}'); c2 = None
        for _ in range(15):                                   # 되돌리기 마무리(기록 지움)까지 기다림
            out = do(['kill @e[type=item]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', f'say UD_{i}'], f'UD_{i}', 60)
            m = [l for l in out if '#c has' in l]; c2 = int(re.search(r'has (\d+)', m[-1]).group(1)) if m else None
            if c2 == 32 or dead(): break
            time.sleep(1.5)
    else: b = False; c2 = None; inst = False
    new = loglines()[s0:]; err = sum(1 for l in new if re.search(r'ERROR|Exception|Failed to|nstantiat|Unknown function|Incorrect argument|Expected ', l))
    row = dict(i=i, n=e['n'], 건물=e['label'], 크기=(e['W'], e['H'], e['L']), 설치됨=bool(inst and c1 == 33), 되돌림=bool(c2 == 32), 초=round(time.time() - t0), 오류줄=err); rep.append(row)
    print(row, flush=True)
    json.dump(rep, open(HERE / f'dt_쌓임_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    if dead() or not (a and b):
        oom = any('OutOfMemoryError' in l for l in loglines()); res = f'{i}채째에서 ' + ('메모리 부족' if oom else '멈춤(메모리 부족 글 없음)'); break
print('결과', name, res, f'{time.time() - t00:.0f}초', '설치된 채', sum(r['설치됨'] for r in rep), '되돌린 채', sum(r['되돌림'] for r in rep), '오류 줄 합', sum(r['오류줄'] for r in rep))
json.dump(dict(결과=res, 줄=rep), open(HERE / f'dt_쌓임_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
