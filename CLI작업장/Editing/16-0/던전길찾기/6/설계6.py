r"""16-0 던전길찾기 6호 뿌리 서고: 퍼즐 → 길찾기. 정본 d6 함수(읽기만)를 바꿔 6/d6/ 에 새 함수, 칸_6.json, 걷기 판정 걷기6.json.
python -I -X utf8 설계6.py"""
import sys, json, re, shutil, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / '1'))
from 길공용 import *
SRC = FN / 'd6'; OUT = HERE / 'd6'
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
KEEP = ['check', 'first', 'shard', 'leave', 'lift_on', 'open_trap']
GONE = ['fast', 'plate', 'seal', 'unseal', 'stock', 'toggle', 'open_bal', 'open_cat', 'open_map', 'open_sealdoor', 'open_sh1', 're_pc', 're_pm', 're_ps',
        'sw_0', 'sw_1', 'sw_2', 'sw_3', 'sw_a', 'sw_b'] + [f'{a}_{c}' for a in ('cnt', 'cnti') for c in ('b', 'g', 'r', 'w', 'key')]
for f in SRC.glob('*.mcfunction'): assert f.stem in GONE + KEEP + ['inside', 'reset'], f.stem
for k in KEEP: shutil.copyfile(SRC / f'{k}.mcfunction', OUT / f'{k}.mcfunction')
def rd(n): return (SRC / f'{n}.mcfunction').read_text(encoding='utf8').splitlines()
def wr(n, L): (OUT / f'{n}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
wr('leave', [l.replace('서고 물건(추·열쇠·책·안내)만 사라짐', '서고 안내 책(과 옛 판 추·열쇠·책)만 사라짐') for l in rd('leave')])
wr('inside', [
    '# 안에 사람이 있을 때 1초마다(길찾기형: 풀이 장치 없음)',
    'scoreboard players set #d6_dirty bt_dg 1',
    'scoreboard players set #d6_idle bt_dg 0',
    'scoreboard players set #d6_fresh bt_dg 0',
    'execute as @a[x=571,y=-5,z=2757,dx=17,dy=5,dz=16,gamemode=!spectator] unless score @s bt_shard6 matches 1.. run function bt_dungeon:d6/shard',
    '# 나가는 레버 셋: 한 번 당기면 열린 채(되돌림 때 닫힘)',
    'execute if score #d6_pt bt_dg matches 0 if block 531 2 2705 minecraft:lever[powered=true] run function bt_dungeon:d6/open_trap',
    'execute if score #d6_pl bt_dg matches 0 if block 571 -4 2770 minecraft:lever[powered=true] run function bt_dungeon:d6/lift_on',
    'execute if score #d6_pg bt_dg matches 0 if block 569 -4 2754 minecraft:lever[powered=true] run function bt_dungeon:d6/open_gate',
    'execute if score #d6_pg bt_dg matches 1 unless block 568 -5 2753 minecraft:iron_door[open=true] run function bt_dungeon:d6/open_gate',
    'execute if score #d6_pg bt_dg matches 1 unless block 569 -5 2753 minecraft:iron_door[open=true] run function bt_dungeon:d6/open_gate'])
GATE = [(568, 'left'), (569, 'right')]
def gate(op): return [f'setblock {x} {y} 2753 minecraft:iron_door[facing=north,half={h},hinge={hg},open={op},powered=false]' for x, hg in GATE for y, h in ((-5, 'lower'), (-4, 'upper'))]
wr('open_gate', ['# 수문 굴 북쪽 철문(굴 안 레버로만, 첫 책의 방 → 물웅덩이로 나가는 길): 되돌림까지 열린 채',
                 'execute unless score #d6_pg bt_dg matches 1 run playsound minecraft:block.iron_door.open block @a[x=518,y=-8,z=2702,dx=79,dy=28,dz=78] 568 -4 2753 1 0.8',
                 'scoreboard players set #d6_pg bt_dg 1'] + gate('true'))

def item(slot, i, n): return '{Slot:%db,id:"minecraft:%s",count:%d}' % (slot, i, n)
def chest(p, facing, items): return f'setblock {p[0]} {p[1]} {p[2]} minecraft:chest[facing={facing},type=single,waterlogged=false]' + '{Items:[' + ','.join(items) + ']}'
GUIDE = ["뿌리 서고 안내\n\n맨 밑 「첫 책의 방」에 증표가 있다.\n길은 여럿이고 막다른 곳도 많다. 천장의 뿌리와 촛불을 길잡이로 삼아라.",
         "1층 열람 마당\n\n북: 목록실. 책장 틈 뒤 미끄럼 → 잉크 공방(물).\n남: 목록실 → 굴 → 위층 발코니.\n동: 뿌리 계단 ↓ 뿌리 기둥 둘레(2층).",
         "2층 뿌리 기둥 둘레\n\n북동·남동: 서가 미로.\n북서: 잉크 공방. 남서: 지도실(곁 보물).\n뿌리 틈은 밑이 물이라 떨어져도 다치지 않는다.",
         "봉인 서고로\n\n북동 서가 미로에서 천장에 매달린 뿌리를 따라가면, 끝에 밀린 책장 뒤 계단이 3층 봉인 서고로 내려간다.\n봉인 문을 지나 남쪽이 첫 책의 방.",
         "나가는 길\n\n첫 책의 방 서쪽 레버 → 물기둥을 타면 열람 마당.\n또는 수문 굴 → 물웅덩이 → 서쪽 굴 사다리 꼭대기 레버 → 잉크 공방.\n\n아무도 없이 5분이 지나면 상자가 다시 찬다."]
CHEST = {
    (525, 15, 2738): 'setblock 525 15 2738 minecraft:chest[facing=east,type=single,waterlogged=false]{Items:[{Slot:13b,id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:"서고 안내",author:"뿌리 서고",pages:[' + ','.join(json.dumps(t, ensure_ascii=False) for t in GUIDE) + '],resolved:1b},"minecraft:custom_data":{bt_d6:1b}}}]}',
    (541, 15, 2774): chest((541, 15, 2774), 'north', [item(11, 'iron_ingot', 4), item(13, 'bread', 3), item(15, 'candle', 2)]),
    (521, 5, 2716): chest((521, 5, 2716), 'east', [item(11, 'ink_sac', 6), item(13, 'paper', 8), item(15, 'gold_nugget', 9)]),
    (568, 5, 2705): chest((568, 5, 2705), 'north', [item(11, 'book', 3), item(13, 'gold_ingot', 2), item(15, 'glow_berries', 4)]),
    (574, 5, 2714): chest((574, 5, 2714), 'north', [item(11, 'book', 2), item(13, 'lapis_lazuli', 6), item(15, 'bread', 3)]),
    (571, 5, 2762): chest((571, 5, 2762), 'north', [item(11, 'book', 2), item(13, 'emerald', 3), item(15, 'glow_berries', 4)]),
}
SIGN = {
    (508, 28, 2744): ['길잡이', '길은 여럿, 막다른', '곳도 많다. 천장 뿌리를', '따라 맨 밑으로'],
    (524, 16, 2738): ['열람 마당', '북: 목록실·미끄럼', '남: 목록실·굴', '동: 뿌리 계단 ↓'],
    (537, 15, 2772): ['금색 접시', '옛 서고지기가', '추를 달던 곳', ''],
    (539, 16, 2774): ['동쪽 문 너머', '굴을 지나면', '위층 발코니', ''],
    (568, 16, 2749): ['위층 발코니', '밑은 뿌리 기둥 둘레', '남쪽 굴: 목록실', '동쪽 책장 틈: 미로'],
    (551, 6, 2756): ['뿌리 기둥 둘레', '북동·남동: 서가 미로', '남: 지도실(보물)', '북: 잉크 공방'],
    (527, 6, 2718): ['잉크 공방', '서고지기가', '잉크를 쑤던 곳', ''],
    (535, 6, 2767): ['지도실', '옛 지도와', '보물 상자', ''],
    (567, 6, 2724): ['북동 서가 미로', '천장 뿌리를 따라가면', '봉인 서고로', '내려가는 계단'],
    (567, 6, 2757): ['남동 서가 미로', '막다른 곳이 많다', '동쪽 끝 계단은', '위층 발코니로'],
    (548, -4, 2733): ['뿌리 밑 물웅덩이', '서쪽 굴 → 사다리로', '잉크 공방(레버)', '동쪽 수문 굴 → 첫 책'],
    (579, -3, 2722): ['봉인 서고', '봉인은 풀렸다', '남쪽 복도 끝이', '첫 책의 방'],
    (586, -4, 2722): ['붉은·푸른·초록', '세 독서대', '책은 오래전에', '흩어졌다'],
    (569, -4, 2752): ['수문', '철문은 굴 안쪽', '레버로만 열린다', '안쪽: 첫 책의 방'],
}
def sign_line(l, p):
    m = re.match(r'(setblock -?\d+ -?\d+ -?\d+ minecraft:spruce_wall_sign\[[^\]]*\])', l)
    return m.group(1) + '{front_text:{messages:[' + ','.join(json.dumps(t, ensure_ascii=False) for t in SIGN[p]) + ']},is_waxed:1b}'
DOOR = {(545, 15, 2767): ('east', 'lower'), (545, 16, 2767): ('east', 'upper'), (534, 5, 2766): ('west', 'lower'), (534, 6, 2766): ('west', 'upper'),
        (579, -5, 2723): ('south', 'lower'), (579, -4, 2723): ('south', 'upper')}
AIR = {(591, y, z) for y in (5, 6) for z in (2704, 2705)} | {(x, y, 2757) for x in (589, 590) for y in (5, 6)} | {(576, y, z) for y in (15, 16) for z in (2745, 2746)} \
    | {(x, y, z) for x in (568, 569) for y in (-5, -4, -3) for z in range(2754, 2761)} | {(x, -3, 2760) for x in (568, 569)}
BTN = {(546, 16, 2769), (533, 6, 2767), (578, -4, 2724), (590, 6, 2704), (590, 6, 2759), (589, 6, 2764), (568, 6, 2759), (589, 6, 2756)}
DROP_SC = tuple(f'#d6_{k} ' for k in ('pc', 'pm', 'pd', 'ps', 'p1', 'pb', 'sw', 'nx', 'tk'))
R = []; seen = set(); n_s = n_c = 0
for l in rd('reset'):
    m = re.match(r'(setblock|fill) (-?\d+) (-?\d+) (-?\d+)', l); p = tuple(map(int, m.groups()[1:])) if m else None
    if l.startswith('# 6호 되돌림'): R.append('# 6호 되돌림(길찾기형): 풀이 문·책장·수문은 늘 열림. 나가는 레버 지름길(다락문·물기둥)·상자·표지·촛불·떨어진 물건'); continue
    if p in DOOR:
        if p not in seen:
            seen.add(p); f, h = DOOR[p]
            if h == 'lower': R += [f'setblock {p[0]} {p[1]} {p[2]} minecraft:iron_door[facing={f},half=lower,hinge=left,open=true,powered=false]', f'setblock {p[0]} {p[1] + 1} {p[2]} minecraft:iron_door[facing={f},half=upper,hinge=left,open=true,powered=false]']
        continue
    if p in AIR:
        if p not in seen: seen.add(p); R.append(f'setblock {p[0]} {p[1]} {p[2]} minecraft:cave_air')
        continue
    if p and p[2] == 2753 and p[0] in (568, 569) and p[1] in (-5, -4): continue
    if p in BTN: R.append(f'setblock {p[0]} {p[1]} {p[2]} minecraft:air'); continue
    if l.startswith('scoreboard players set') and any(k in l for k in DROP_SC): continue
    if p in CHEST and 'chest' in l: R.append(CHEST[p]); n_c += 1; continue
    if p in SIGN and 'wall_sign' in l: R.append(sign_line(l, p)); n_s += 1; continue
    R.append(l)
k = next(i for i, l in enumerate(R) if l.startswith('kill @e[type=item'))
R[k:k] = ['# 수문 굴: 물 없음, 남쪽 쇠창살 걷음. 북쪽(물웅덩이 쪽)은 굴 안 레버로만 여는 철문'] + gate('false') + ['setblock 569 -4 2754 minecraft:air', 'setblock 569 -4 2754 minecraft:lever[face=wall,facing=west,powered=false]', 'scoreboard players set #d6_pg bt_dg 0']
for p in sorted(AIR - seen): R.insert(-8, f'setblock {p[0]} {p[1]} {p[2]} minecraft:cave_air'); seen.add(p)
assert n_s == len(SIGN) and n_c == len(CHEST) and all(p in seen for p in DOOR), (n_s, n_c)
wr('reset', R)
for f in OUT.glob('*.mcfunction'):
    t = f.read_text(encoding='utf8')
    for g in GONE: assert f'd6/{g}\n' not in t + '\n' and f'd6/{g} ' not in t, (f.name, g)

B = Box('6'); NEW = parse_cmds(R)
cells = []
for p, (st, rep) in sorted(NEW.items()):
    cur = norm(B.get(p))
    if rep and cur.split('[')[0] != rep: continue
    if cur != st and not (cur in ('air', 'cave_air') and st in ('air', 'cave_air')): cells.append(dict(x=p[0], y=p[1], z=p[2], 전='minecraft:' + cur, 후='minecraft:' + st))
json.dump({'칸': cells}, open(HERE / '칸_6.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('새 되돌림 줄', len(R), '칸', len(cells)); print(collections.Counter((c['전'].split('[')[0], c['후'].split('[')[0]) for c in cells).most_common())
G = Overlay(B, NEW).get
# 물 샘: 새로 빈 칸 옆에 물
wet = [(p, q) for p in AIR for q in [(p[0] + a, p[1] + b, p[2] + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))] if q not in AIR and liquid(G(q))]
print('새 빈 칸 옆 물', wet[:10], len(wet))

BOX = (500, -10, 2700, 600, 35, 2782)
ENT = (503, 26, 2741); SH = (571, -5, 2757, 17, 5, 16)
LEV = [((569, -4, 2754), {(x, y, 2753): f'iron_door[facing=north,half={h},hinge={hg},open=true,powered=false]' for x, hg in GATE for y, h in ((-5, 'lower'), (-4, 'upper'))}), ((531, 2, 2705), {(530, 4, 2705): 'iron_trapdoor[facing=south,half=top,open=true,powered=false,waterlogged=false]'}),
       ((571, -4, 2770), {(537, -6, 2747): 'soul_sand', (537, 14, 2747): 'iron_trapdoor[facing=north,half=top,open=true,powered=false,waterlogged=true]', **{(537, y, 2747): 'bubble_column[drag=false]' for y in range(-5, 14)}})]
res = {}
w0 = World(G, BOX); s0, f0 = w0.reach([ENT])
tgt = min((p for p in s0 if inside(p, SH)), key=lambda p: len(w0.path(s0, p)), default=None)
res['레버 없이 입구→증표 방'] = tgt is not None; res['길 칸 수'] = len(w0.path(s0, tgt)) if tgt else None; res['길'] = w0.path(s0, tgt) if tgt else None
res['떨어짐(3칸 이상)'] = f0
back = {}
for name, st in [('증표 방', tgt)] + [(f'떨어진 곳 {b}', b) for a, b, h in f0]:
    sb, fb, plb, wb = reach_levers(G, BOX, [st], LEV); back[name] = dict(입구닿음=any(abs(p[0] - ENT[0]) <= 1 and abs(p[2] - ENT[2]) <= 1 and abs(p[1] - ENT[1]) <= 1 for p in sb), 당긴레버=[LEV[i][0] for i in plb])
res['되돌아가기'] = back
json.dump(res, open(HERE / '걷기6.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print({k: v for k, v in res.items() if k != '길'})
pth = res['길'] or []
for a, b in zip(pth, pth[1:]):
    if a[1] - b[1] >= 2: print('  길에서 떨어짐', a, '→', b)
print('  길', [(i, q) for i, q in enumerate(pth) if i % 20 == 0], pth[-1:] if pth else '')
# 막다른 곳: 닿는 칸 중 이웃(같은 높이 걷기) 1개인 칸 수
dead = [p for p in s0 if len([n for n, f in w0.nbrs(p) if f == 0]) == 1]; print('막다른 칸(이웃 하나)', len(dead))
