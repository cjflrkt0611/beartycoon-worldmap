r"""16-0 던전길찾기 1호 지하 왕묘: 퍼즐 → 길찾기. 정본 d1 함수(읽기만)를 바꿔 1/d1/ 에 새 함수, 칸_1.json, 걷기 판정 걷기1.json.
python -I -X utf8 설계1.py"""
import sys, json, re, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from 길공용 import *
SRC = FN / 'd1'; OUT = HERE / 'd1'
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
GONE = ['bell', 'bell2', 'door_gate', 'door_sl', 'door_fin', 'open_fin', 'open_sl', 'drain', 'drain_start', 'gates_open', 'procession', 'press0', 'press1', 'press2', 'press3', 'frame_old', 'frame_tag']
KEEP = ['altar', 'altar_dark', 'altar_open', 'crown', 'collapse', 'fall_on', 'fall_off', 'lift_on', 'lift_go', 'lift_open', 'lift_top', 'lift_off', 'shard', 'first']
for f in SRC.glob('*.mcfunction'):
    assert f.stem in GONE + KEEP + ['check', 'inside', 'fast', 'reset', 'leave'], f.stem
for k in KEEP: shutil.copyfile(SRC / f'{k}.mcfunction', OUT / f'{k}.mcfunction')
def rd(n): return (SRC / f'{n}.mcfunction').read_text(encoding='utf8').splitlines()
def wr(n, L): (OUT / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')

# ---- check: 물빼기·옛 액자 줄 뺌
L = [l for l in rd('check') if 'd1/drain' not in l and 'd1/frame_old' not in l]
assert len(L) == len(rd('check')) - 2; wr('check', L)
# ---- inside: 증표·나가는 레버(승강기)만
wr('inside', [
    '# 안에 사람이 있을 때 1초마다(길찾기형: 풀이 장치 없음)',
    'scoreboard players set #d1_dirty bt_dg 1',
    'scoreboard players set #d1_idle bt_dg 0',
    'scoreboard players set #d1_fresh bt_dg 0',
    'schedule function bt_dungeon:d1/fast 1t replace',
    'execute as @a[x=3661,y=-24,z=2442,dx=23,dy=6,dz=16,gamemode=!spectator] unless score @s bt_shard1 matches 1.. run function bt_dungeon:d1/shard',
    '# 묘실 레버: 사슬 승강기(나가는 지름길, 되돌림까지)',
    'execute if score #d1_lift bt_dg matches 1 unless block 3662 3 2456 minecraft:iron_trapdoor[open=true] run function bt_dungeon:d1/lift_open',
    'execute if score #d1_lift bt_dg matches 0 if block 3665 -23 2458 minecraft:lever[powered=true] run function bt_dungeon:d1/lift_on'])
# ---- fast: 순장 행렬 뺌
L = [l for l in rd('fast') if 'd1/procession' not in l]; assert len(L) == len(rd('fast')) - 1; wr('fast', L)
# ---- leave: 그대로(옛 판 열쇠가 남아 있으면 치움), 글만
wr('leave', [l.replace('왕묘의 물건(열쇠)만 사라지고', '옛 판 열쇠만 치우고') for l in rd('leave')])

# ---- reset
SIGN = {   # 자리 → 새 네 줄(퍼즐 설명 → 길 안내·분위기)
    (3656, 5, 2452): (['묘지기의 글', '봉인된 보물방은', '우물 방 북동 끝', '봉인은 풀렸다'], None),
    (3676, 5, 2471): (['왕의 우물', '다리 덧문으로 뛰면', '우물 바닥(3층)', '다치지 않는다'], 'yellow'),
    (3698, 6, 2450): (['봉인된 보물방', '오래전에', '봉인이 풀렸다', ''], 'yellow'),
    (3704, 5, 2494): (['종지기 탑', '종은 오래전에', '울렸다', ''], 'yellow'),
    (3708, 5, 2494): (['우물 다리의', '덧문은 열려 있다', '뛰어들면', '우물 바닥(3층)'], 'yellow'),
    (3650, -6, 2505): (['사제의 상자', '사제가 남긴', '작은 보물', ''], None),
    (3692, -7, 2469): (['왕의 우물', '동쪽 벽 사다리로', '우물 바닥(3층)에', '내려간다'], 'yellow'),
    (3700, -6, 2449): (['북서 돌계단으로', '내려가면 3층', '순장 회랑 끝에', '왕의 묘실'], 'yellow'),
    (3714, -7, 2509): (['수문', '물은 오래전에', '빠졌다', ''], 'yellow'),
    (3649, -23, 2442): (['순장 회랑', '석상 넷을 지나', '동쪽 문 너머가', '왕의 묘실'], 'yellow'),
    (3651, -23, 2442): (['왕을 따르던 넷이', '지금도', '묘실을 지킨다', ''], 'yellow'),
}
def sign_line(l, p):
    lines, col = SIGN[p]; m = re.match(r'(setblock -?\d+ -?\d+ -?\d+ minecraft:dark_oak_wall_sign\[[^\]]*\])', l)
    msg = ','.join(json.dumps(t, ensure_ascii=False) for t in lines)
    return m.group(1) + '{front_text:{messages:[' + msg + ']' + (f',color:"{col}",has_glowing_text:1b' if col else '') + '},is_waxed:1b}'
DOOR_OPEN = {(3682, 4, 2480): 'north', (3682, 5, 2480): 'north', (3699, 4, 2451): 'east', (3699, 5, 2451): 'east', (3658, -24, 2447): 'east', (3658, -23, 2447): 'east'}
BTN = {(3644, -24, 2447), (3655, -24, 2453), (3644, -24, 2459), (3655, -24, 2465)}
DROP_SC = ('#d1_bell ', '#d1_sl ', '#d1_pfin ', '#d1_dr ', '#d1_seq ', '#d1_fr ', '#d1_bo0 ', '#d1_bo1 ', '#d1_bo2 ', '#d1_bo3 ')
R = []; seen_open = set(); done_well = False; n_sign = 0
for l in rd('reset'):
    m = re.match(r'(setblock|fill) (-?\d+) (-?\d+) (-?\d+)', l); p = tuple(map(int, m.groups()[1:])) if m else None
    if l.startswith('# 1호 되돌림'): R.append('# 1호 되돌림(길찾기형, 첫 채우기도 이것): 풀이 문은 늘 열림, 우물은 마른 채. 나가는 레버 지름길·무너지는 바닥·상자·표지·제단·떨어진 물건'); continue
    if p in DOOR_OPEN:
        if p in seen_open: continue
        seen_open.add(p); f = DOOR_OPEN[p]; half = 'lower' if (p[0], p[1] + 1, p[2]) in DOOR_OPEN else 'upper'
        R.append(f'setblock {p[0]} {p[1]} {p[2]} minecraft:iron_door[facing={f},half={half},hinge=left,open=true,powered=false]'); continue
    if l.startswith('scoreboard players set') and any(k in l for k in DROP_SC): continue
    if p == (3714, -7, 2507):                                                 # 수문 레버 → 걷음
        if 'minecraft:air' in l: R.append('setblock 3714 -7 2507 minecraft:air')
        continue
    if p in BTN:                                                              # 순장 석상 단추 → 걷음
        if 'minecraft:air' in l: R.append(l)
        continue
    if l.startswith('# 우물:'):
        R.append('# 우물: 마른 채(수문 둘 열림, 물 없음, 사다리 마름)'); continue
    if p and p[0] in range(3677, 3687) and p[2] in range(2474, 2484) and p[1] <= -10 and ('water' in l or 'waxed_oxidized_copper' in l):
        if done_well: continue
        done_well = True
        R += ['fill 3677 -24 2477 3677 -22 2479 minecraft:air', 'fill 3681 -24 2483 3683 -22 2483 minecraft:air',
              'fill 3678 -24 2474 3686 -10 2482 minecraft:air replace minecraft:water']
        R += [f'setblock 3686 {y} 2478 minecraft:ladder[facing=west,waterlogged=false]' for y in range(-24, -9)]
        continue
    if l.startswith('setblock 3686 ') and 'ladder[facing=west,waterlogged=true]' in l: continue
    if l.startswith('# ① 액자') or 'item_frame' in l and 'summon' in l or 'd1/frame_' in l: continue
    if p == (3651, -7, 2505) and 'chest' in l:                                # 열쇠 상자 → 보통 보물
        R.append('setblock 3651 -7 2505 minecraft:chest[facing=north,type=single,waterlogged=false]{Items:[{Slot:11b,id:"minecraft:gold_ingot",count:3},{Slot:13b,id:"minecraft:bread",count:4},{Slot:15b,id:"minecraft:candle",count:3}]}'); continue
    if p in SIGN and 'wall_sign' in l: R.append(sign_line(l, p)); n_sign += 1; continue
    R.append(l)
assert len(seen_open) == 6 and done_well and n_sign == len(SIGN), (seen_open, done_well, n_sign)
wr('reset', R)
for f in OUT.glob('*.mcfunction'):
    t = f.read_text(encoding='utf8')
    for g in GONE: assert f'd1/{g}' not in t.replace('d1/fall_off', ''), (f.name, g)

# ---- 칸: 새 되돌림이 놓는 블록 상태 − 지금 정본
B = Box('1'); NEW = parse_cmds(R)
cells = []
for p, (st, rep) in sorted(NEW.items()):
    cur = norm(B.get(p))
    if rep and cur.split('[')[0] != rep: continue
    if cur != st: cells.append(dict(x=p[0], y=p[1], z=p[2], 전='minecraft:' + cur, 후='minecraft:' + st))
json.dump({'칸': cells}, open(HERE / '칸_1.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('새 되돌림 줄', len(R), '칸', len(cells))
import collections; print(collections.Counter((c['전'].split('[')[0], c['후'].split('[')[0]) for c in cells).most_common())

# ---- 걷기 판정
BOX = (3627, -27, 2433, 3722, 27, 2556)
CRACK = {(x, 3, z): ('air', None) for x in range(3655, 3658) for z in range(2497, 2500)}   # 무너지는 바닥 = 밟으면 꺼짐
def dopen(p, f, hinge='left'): return {p: f'iron_door[facing={f},half=lower,hinge={hinge},open=true,powered=true]', (p[0], p[1] + 1, p[2]): f'iron_door[facing={f},half=upper,hinge={hinge},open=true,powered=true]'}
LEV = [((3713, -7, 2510), dopen((3712, -8, 2511), 'south')), ((3690, -7, 2494), dopen((3689, -8, 2493), 'north')),
       ((3648, 2, 2446), {(3647, 3, 2446): 'iron_trapdoor[facing=south,half=top,open=true,powered=true,waterlogged=false]'}),
       ((3665, -23, 2458), {(x, 3, z): 'iron_trapdoor[facing=north,half=top,open=true,powered=false,waterlogged=false]' for x in range(3661, 3664) for z in range(2455, 2458)})]
G = Overlay(B, NEW, CRACK).get
ENT = (3642, 17, 2540); SH = (3661, -24, 2442, 23, 6, 16); ALT = (3680, -25, 2520, 20, 12, 21)
res = {}
w0 = World(G, BOX); s0, f0 = w0.reach([ENT])
res['레버 없이 입구→증표 방'] = any(inside(p, SH) for p in s0)
tgt = min((p for p in s0 if inside(p, SH)), key=lambda p: len(w0.path(s0, p)), default=None)
res['길 칸 수'] = len(w0.path(s0, tgt)) if tgt else None
res['길'] = w0.path(s0, tgt) if tgt else None
res['레버 없이 입구→제단 방'] = any(inside(p, ALT) for p in s0)
res['떨어짐(3칸 이상)'] = [(a, b, h) for a, b, h in f0]
s1, f1, pl, w1 = reach_levers(G, BOX, [ENT], LEV); res['당긴 레버(앞으로)'] = [LEV[i][0] for i in pl]
# 되돌아가기: 증표 방·떨어진 곳마다 입구로(가까운 레버는 당김)
back = {}
for name, st in [('증표 방', tgt)] + [(f'떨어진 곳 {b}', b) for a, b, h in f0] + [('제단 방', p) for p in [next((p for p in s0 if inside(p, ALT)), None)] if p]:
    sb, fb, plb, wb = reach_levers(G, BOX, [st], LEV); back[name] = dict(입구닿음=ENT in sb or any(abs(p[0] - ENT[0]) <= 1 and abs(p[2] - ENT[2]) <= 1 and abs(p[1] - ENT[1]) <= 1 for p in sb), 당긴레버=[LEV[i][0] for i in plb])
res['되돌아가기'] = back
# 막다른 갈래 셈: 닿는 칸 중 바닥 칸의 이웃이 하나뿐인 곳(대략)
json.dump(res, open(HERE / '걷기1.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print({k: v for k, v in res.items() if k != '길'})
pth = res['길']; print('길 처음', pth[0], '끝', pth[-1])
for a, b in zip(pth, pth[1:]):
    if a[1] - b[1] >= 2: print('  길에서 떨어짐', a, '→', b)
print('  길 Y 바뀜', [(i, q) for i, q in enumerate(pth) if i % 20 == 0])
print('제단 되돌아가기', res['되돌아가기'].get('제단 방'))
GC = {(3682, 4, 2480): ('iron_door[facing=north,half=lower,hinge=left,open=false,powered=false]', None), (3682, 5, 2480): ('iron_door[facing=north,half=upper,hinge=left,open=false,powered=false]', None)}
w2 = World(Overlay(B, NEW, CRACK, GC).get, BOX); s2, f2 = w2.reach([ENT]); t2 = min((p for p in s2 if inside(p, SH)), key=lambda p: len(w2.path(s2, p)), default=None)
print('우물 덧문 없이(무너진 예배실로) 증표 방', t2 is not None, len(w2.path(s2, t2)) if t2 else None, [(a, b) for a, b in zip(w2.path(s2, t2), w2.path(s2, t2)[1:]) if a[1] - b[1] >= 2] if t2 else '')
CR0 = {}
w3 = World(Overlay(B, NEW, GC).get, BOX); s3, _ = w3.reach([ENT]); print('떨어지지 않고 걸어서만(덧문 닫고 바닥 안 꺼짐)', any(inside(p, SH) for p in s3), '닿는 칸', len(s3), '/', len(s0))
