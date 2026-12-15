r"""16-0 던전길찾기 서버 시험: python -X utf8 시험.py <N>  (먼저 서버준비.py <N>). 결과 <N>/시험<N>_결과.txt
가짜 사람(모험 모드)이 입구에서 걷기 모델 길(걷기<N>.json)을 따라 실제 서버에서 걸어 증표 방까지 감 → 증표 → now<N> 뒤 칸·길 다시 확인 → 비면 저절로 되돌림 → 다시 걸어 감."""
import sys, json, time, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 길봇 import *
N = N_; G = Path(__file__).resolve().parents[1]; H = G / N
C = json.load(open(H / f'칸_{N}.json', encoding='utf8'))['칸']; WK = json.load(open(H / f'걷기{N}.json', encoding='utf8'))
PATH = [tuple(p) for p in WK['길']]
BOXA = {'1': (3616, 2420, 3735, 2559), '6': (496, 2688, 607, 2791)}[N]
OUT = open(H / f'시험{N}_결과.txt', 'w', encoding='utf8'); BAD = []
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); OUT.write(t + '\n'); OUT.flush()
def ok(n, v, x=''): say(('통과 ' if v else '실패 ') + n, x); v or BAD.append(n)
def cells_ok():
    bad = [c for c in C if not s.yes(f"if block {c['x']} {c['y']} {c['z']} {c['후']}")]; return len(C) - len(bad), bad[:5]
def errs(frm=0):
    return [l for l in s.lines[frm:] if ('ERROR' in l or 'Failed to load' in l or 'Unknown function' in l or 'Unknown or incomplete' in l) and 'beartycoon:' not in l and 'Unknown registry key' not in l]
def walk(path):
    """길 칸을 차례로: 같은 높이·한 칸 오르내림은 go, 두 칸 넘게 내려가면 떨어지기. 돌려줌: (끝까지 갔나, 서버가 되돌린 곳)"""
    s.ask(f'tp Tester {path[0][0] + .5} {path[0][1]} {path[0][2] + .5}'); time.sleep(1.2)
    seg = []; drops = []
    for a, b2 in zip(path, path[1:] + [None]):
        seg.append((a[0] + .5, a[1], a[2] + .5))
        if b2 is None or a[1] - b2[1] >= 2:
            if not b.go(seg): return False, (b.pos, seg[-1]), drops
            seg = []
            if b2 is None: break
            hp0 = b.hp[-1] if b.hp else 20.0
            b.pos = (b2[0] + .5, b.pos[1], b2[2] + .5); r = b.fall(lambda: [b2[1]], b2[1], 120); time.sleep(1.0)
            drops.append((a, b2, r, hp0, b.hp[-1] if b.hp else None))
            if r[0] == 'tp': s.ask(f'tp Tester {b2[0] + .5} {b2[1]} {b2[2] + .5}'); time.sleep(1)
    return True, None, drops
s = Srv(); bots = []
try:
    e0 = errs(); ok('시작 로그 데이터팩·함수 오류 0', not e0, e0[:3])
    s.ask('difficulty peaceful'); s.ask('gamerule send_command_feedback true'); s.ask('scoreboard players set #reset_sec bt_dg 300')
    ok(f'#d{N}_ver 3 (새 판 첫 채우기 표시)', s.num(f'#d{N}_ver') == 3, s.num(f'#d{N}_ver'))
    c0 = s.num(f'#d{N}_count') or 0
    s.ask(f'forceload add {BOXA[0]} {BOXA[1]} {BOXA[2]} {BOXA[3]}'); time.sleep(4)
    ok('청크가 불러와지면 첫 채우기 1번', s.num(f'#d{N}_new') == 1 and (s.num(f'#d{N}_count') or 0) == c0 + 1, (s.num(f'#d{N}_new'), c0, s.num(f'#d{N}_count')))
    n, bad = cells_ok(); ok(f'칸 {len(C)} 모두 새 상태(첫 채우기 뒤)', n == len(C), bad)
    b = Bot(); bots.append(b); time.sleep(1); ok('모험 모드 봇', '2' in s.ask('data get entity Tester playerGameType')[-1][-3:])
    t0 = time.time(); r, where, drops = walk(PATH)
    ok(f'입구 → 증표 방 걸어서({len(PATH)}칸, {time.time() - t0:.0f}초)', r, where)
    for d in drops: ok(f'  떨어짐 {d[0]} → {d[1]} 다치지 않음', d[2][0] != 'tp' and (d[4] is None or d[4] >= d[3]), d[2:])
    time.sleep(1.5)
    sc = ' '.join(s.ask(f'scoreboard players get Tester bt_shard{N}')); ok('증표 받음(점수 1)', re.search(r'has 1 ', sc + ' ') is not None, sc[-80:])
    inv = ' '.join(s.ask('data get entity Tester Inventory')); ok('증표 물건 지님', 'echo_shard' in inv, re.findall(r'echo_shard.{0,120}', inv)[:1])
    time.sleep(2); inv = ' '.join(s.ask('data get entity Tester Inventory')); ok('증표 방에 더 있어도 한 번만', inv.count('echo_shard') == 1)
    # 관리자 되돌림
    e1 = len(s.lines); s.ask(f'function bt_dungeon:now{N}'); time.sleep(1)
    n, bad = cells_ok(); ok(f'now{N} 뒤 칸 {len(C)} 그대로(길 열림)', n == len(C), bad); ok(f'now{N} 오류 0', not errs(e1), errs(e1)[:3])
    # 사람이 나간 뒤 저절로 되돌림
    s.ask('scoreboard players set #reset_sec bt_dg 5'); s.ask(f'tp Tester {BOXA[0] - 40} 200 {BOXA[1] - 40}'); c1 = s.num(f'#d{N}_count'); time.sleep(10)
    ok('비면 저절로 되돌림', (s.num(f'#d{N}_count') or 0) > c1, (c1, s.num(f'#d{N}_count')))
    n, bad = cells_ok(); ok(f'저절로 되돌림 뒤 칸 {len(C)} 그대로', n == len(C), bad)
    s.ask('scoreboard players set #reset_sec bt_dg 300')
    r, where, drops = walk(PATH); ok('되돌림 뒤 다시 입구 → 증표 방 걸어서', r, where)
    inv = ' '.join(s.ask('data get entity Tester Inventory')); ok('두 번째 도착에 증표 더 안 줌', inv.count('echo_shard') == 1)
    if N == '1':                                                              # 무너지는 바닥(다른 내려가는 길)
        s.ask('tp Tester 3656.5 4 2496.5'); time.sleep(1); b.go([(3656.5, 4, 2498.5)]); time.sleep(1.2)
        ok('무너진 예배실 바닥 꺼짐', s.yes('if block 3656 3 2498 air'))
        hp0 = b.hp[-1] if b.hp else 20.0; rr = b.fall(lambda: [-9], -9, 120); time.sleep(1); ok('예배실 → 사제 숙소 물웅덩이 다치지 않음', rr[0] != 'tp' and (not b.hp or b.hp[-1] >= hp0), (rr, hp0, b.hp[-1:]))
        e2 = len(s.lines); s.ask('function bt_dungeon:now1'); time.sleep(1); ok('now1 뒤 바닥 다시 놓임', s.yes('if block 3656 3 2498 cracked_deepslate_tiles'))
    if N == '6':                                                              # 수문 굴 철문: 굴 안 레버로만
        ok('수문 북쪽 철문 처음엔 닫힘', s.yes('if block 568 -5 2753 iron_door[open=false]') and s.yes('if block 569 -5 2753 iron_door[open=false]'))
        s.ask('tp Tester 569.5 -5 2755.5'); time.sleep(1); b.use((569, -4, 2754)); time.sleep(1.5)
        ok('굴 안 레버 → 철문 둘 열림', s.yes('if block 568 -5 2753 iron_door[open=true]') and s.yes('if block 569 -5 2753 iron_door[open=true]'))
        b.use((569, -4, 2754)); time.sleep(1.5); ok('레버를 내려도 열린 채', s.yes('if block 568 -5 2753 iron_door[open=true]') and s.yes('if block 569 -5 2753 iron_door[open=true]'))
        ok('물웅덩이로 걸어 나감', b.go([(569.5, -5, 2754.5), (569.5, -5, 2753.5), (569.5, -5, 2752.5), (569.5, -5, 2751.5)]), b.pos)
    e3 = errs(); ok('전체 서버 기록 오류 0', not e3, e3[:5])
    hp = b.hp[-1] if b.hp else None; ok('봇 체력', hp is None or hp >= 19, hp)
finally:
    for x in bots:
        try: x.k.close()
        except Exception: pass
    s.stop()
say('실패', len(BAD), BAD)
