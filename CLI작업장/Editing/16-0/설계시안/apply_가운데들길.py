"""16-0 설계시안 3번: 가운데 들 새 흙길 쓰기 스크립트. 사용: python -I -X utf8 apply_가운데들길.py 보기|쓰기
- 보기: 정본을 읽어 바꿀 칸 목록(칸마다 '전 블록'·'후 블록')을 만든다 → 바꿀칸_가운데들길.json, 바꿀 칸 수·리전·건너뛸 칸을 적는다. 세계에 쓰지 않는다.
- 쓰기(주 세션이 돌림): 게임(javaw) 꺼짐 확인 → handoff/교신/세계잠금.md 잠금 줄(16-0_가운데들길) → 리전 백업
  CLI작업장/백업/16-0/16-0_가운데들길_전/region(있으면 덮지 않음) → 타일마다 지금 블록이 '전 블록'과 같은 칸만 바꿈(다르면 건너뛰고 셈)
  → L.write_box → 다시 읽어 대조(불일치 0) → finally 잠금 줄 지움 → 기록 CLI작업장/QA/16-0/16-0_가운데들길_write.json
길 칸 규칙(설계 p1_가운데들길.py): 땅 맨 위(잔디·흙·회백토·뿌리 흙·거친 흙)를 흙길로. 길 위 1–2칸 풀·꽃은 걷음.
 옆 길 칸보다 1단 낮은 칸은 흙 + 진흙 벽돌 반블록(아래)으로 반 칸 턱(큰길과 같은 방식). 땅을 깎거나 쌓지 않는다.
 땅 높이가 설계와 다르거나, 윗면이 다른 재질이거나, 머리 위(1–2칸)에 줄기·잎·블록이 있으면 그 칸은 건너뛴다. 블록 엔티티는 바꾸지 않는다."""
import sys, json, time, shutil, subprocess, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
HERE = Path(__file__).resolve().parent
MODE = sys.argv[1] if len(sys.argv) > 1 else '보기'
TAG = '16-0_가운데들길'
PLAN = HERE/'바꿀칸_가운데들길.json'
OK_TOP = {'grass_block', 'dirt', 'podzol', 'rooted_dirt', 'coarse_dirt'}
SOFT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'leaf_litter', 'sweet_berry_bush',
        'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac',
        'rose_bush', 'peony', 'torchflower', 'pitcher_plant', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'pink_petals', 'wildflowers',
        'short_dry_grass', 'tall_dry_grass', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'open_eyeblossom', 'closed_eyeblossom', 'snow'}
def game_on(): return b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower()
def nm(i): return io.REG.names[i]
def kid(key):
    """블록 키 문자열('minecraft:이름[속성=값,...]') → 번호"""
    i = io.REG.idx.get(key)
    if i is not None: return i
    name, _, pr = key.partition('[')
    props = dict(kv.split('=') for kv in pr.rstrip(']').split(',')) if pr else {}
    return io.REG.get(name, **props)
def tiles_of(cells, T=128):
    t = collections.defaultdict(list)
    for c in cells: t[(c['x']//T, c['z']//T)].append(c)
    return t
if game_on(): sys.exit('게임(javaw)이 켜져 있어 멈춤(읽기도 하지 않음)')
if MODE == '보기':
    s = np.load(HERE/'설계_가운데들길.npz'); ROAD = s['ROAD']; STEP1 = s['STEP1']; HGd = s['HG']; X0, Z0 = [int(v) for v in s['origin']]
    zz, xx = np.nonzero(ROAD)
    DP = io.REG.get('minecraft:dirt_path'); DIRT = io.REG.get('minecraft:dirt'); AIR = io.AIR
    MBS = io.REG.get('minecraft:mud_brick_slab', type='bottom', waterlogged='false')
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in io.REG.names]); air = np.array([n in ('air', 'cave_air', 'void_air') for n in io.REG.names])
    want = collections.defaultdict(list)
    for z, x in zip(zz, xx): want[(int(x+X0)//128, int(z+Z0)//128)].append((int(x+X0), int(z+Z0), bool(STEP1[z, x]), int(HGd[z, x])))
    cells = []; skip = collections.Counter(); regs = set(); n_cell = 0
    for (tx, tz), lst in sorted(want.items()):
        V, (OX, OZ) = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127)
        nn = len(io.REG.names)
        if len(soft) < nn:
            soft = np.array([n in SOFT or n.endswith('_sapling') for n in io.REG.names]); air = np.array([n in ('air', 'cave_air', 'void_air') for n in io.REG.names])
        for X, Z, st1, hd in lst:
            col = V[:, Z-OZ, X-OX]; y = hd+64
            t = int(col[y]); a1 = int(col[y+1]); a2 = int(col[y+2])
            if nm(t) not in OK_TOP:
                skip['윗면 재질 다름: '+nm(t)] += 1; continue
            if not (air[a1] or soft[a1]) or not (air[a2] or soft[a2]):
                skip['머리 위 막힘: '+(nm(a1) if not (air[a1] or soft[a1]) else nm(a2))] += 1; continue
            if not air[int(col[y+3])] and not soft[int(col[y+3])] and not nm(int(col[y+3])).endswith('_leaves'):
                skip['머리 위 3칸 막힘'] += 1; continue
            n_cell += 1; regs.add(f'r.{X >> 9}.{Z >> 9}.mca')
            new_top = DIRT if st1 else DP
            if t != new_top: cells.append(dict(x=X, y=hd, z=Z, 전=io.REG.keys[t], 후=io.REG.keys[new_top], 왜='턱 밑 흙' if st1 else '흙길'))
            if st1: cells.append(dict(x=X, y=hd+1, z=Z, 전=io.REG.keys[a1], 후=io.REG.keys[MBS], 왜='반 칸 턱(진흙 벽돌 반블록)'))
            elif soft[a1]: cells.append(dict(x=X, y=hd+1, z=Z, 전=io.REG.keys[a1], 후=io.REG.keys[AIR], 왜='길 위 풀 걷기'))
            if soft[a2] and soft[a1]: cells.append(dict(x=X, y=hd+2, z=Z, 전=io.REG.keys[a2], 후=io.REG.keys[AIR], 왜='길 위 키 큰 풀 윗동 걷기'))
        del V
    why = collections.Counter(c['왜'] for c in cells)
    res = dict(길칸_설계=int(ROAD.sum()), 길칸_쓸것=n_cell, 바꿀블록=len(cells), 까닭별=dict(why), 건너뛸칸=dict(skip), 건너뛸칸합=sum(skip.values()),
               리전=sorted(regs), 만든때=time.strftime('%Y-%m-%d %H:%M'))
    json.dump(dict(요약=res, 칸=cells), open(PLAN, 'w', encoding='utf8'), ensure_ascii=False)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    sys.exit(0)
if MODE != '쓰기': sys.exit('보기|쓰기')
# ---------------- 쓰기(주 세션)
P = json.load(open(PLAN, encoding='utf8')); cells = P['칸']
LOCK = ROOT/'handoff/교신/세계잠금.md'
if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l and '---' not in l):
    sys.exit('다른 잠금 줄이 있어 쓰지 않음')
regs = sorted({(c['x'] >> 9, c['z'] >> 9) for c in cells})
bk = WS/f'백업/16-0/{TAG}_전/region'; bk.mkdir(parents=True, exist_ok=True)
for a, b in regs:
    f_ = L.AR/f'r.{a}.{b}.mca'
    if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
if len(list(bk.glob('*.mca'))) < len(regs): sys.exit('백업 개수 부족')
LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 16-0 | {time.strftime("%m-%d %H:%M")} | {TAG} |\n', encoding='utf8')
done = 0; skipped = collections.Counter(); bad = 0
try:
    for (tx, tz), lst in sorted(tiles_of(cells).items()):
        V, (OX, OZ) = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127); V0 = V.copy(); mine = []
        for c in lst:
            cur = io.REG.keys[int(V[c['y']+64, c['z']-OZ, c['x']-OX])]
            if cur != c['전']: skipped['지금 블록이 전 블록과 다름'] += 1; continue
            V[c['y']+64, c['z']-OZ, c['x']-OX] = kid(c['후']); mine.append(c); done += 1
        if mine:
            L.write_box(V, V0, (OX, OZ), log=lambda *a: None)
            V2, _ = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127)
            bad += int((V2 != V).sum())
        del V, V0
finally:
    LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {TAG} |' not in l)+'\n', encoding='utf8')
res = dict(바꾼블록=done, 건너뜀=dict(skipped), 다시읽기불일치=bad, 백업=str(bk), 리전=[f'r.{a}.{b}.mca' for a, b in regs], 때=time.strftime('%Y-%m-%d %H:%M'))
(WS/'QA/16-0').mkdir(parents=True, exist_ok=True)
json.dump(res, open(WS/'QA/16-0'/(TAG+'_write.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(res)
