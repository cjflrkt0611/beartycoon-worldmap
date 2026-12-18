"""18-0 승낙 항목(A1–A8, B1–B6, C4) → 고칠 칸 목록(읽기만). 사용자 12/18 "18개 전부 첫 안대로".
덩이는 QA/18-0/뜬덩이_나눔.json 의 씨앗 칸에서 둘레를 다시 읽어 26방으로 다시 묶는다(검사와 같은 기준).
- 걷음: 덩이 칸 → 공기(물에 잠긴 칸 = 물). 바로 위 풀·눈 덮개도 걷음.
- A1 줄기 세움: 덩이 안 원목 중 밑이 빈 칸 → 땅까지 같은 원목(세로)으로 이음(최대 8칸).
- A2 받침: 덩이 칸 위로 12칸 안 천장이 있으면 쇠사슬로 매닮(덩이마다 4줄, 서로 떨어진 줄), 없으면 아래로 같은 블록 기둥.
- A5–A8 밑 틈: 건물 밑면 칸 밑이 빈 열 → 땅 블록(잔디·균사·포드졸은 흙)으로 메움(최대 10칸, 밑이 물이면 건너뜀).
- B1 버섯: 대 꼭대기 위 빈칸 → 버섯 대(갓에 닿을 때까지, 최대 4칸).
출력: QA/18-0/고칠_떠있음.json (15-1_고침.py 형식) + 항목별 칸 수"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L, scan151
from scipy import ndimage as ndi
NM = io.REG.names
R = json.load(open(WS/'QA/18-0/뜬덩이_나눔.json', encoding='utf8'))
B = json.load(open(WS/'QA/18-0/뜬건물.json', encoding='utf8'))
fix = {}; why = collections.Counter(); diag = []
def key(i): return io.REG.keys[i]
def put(x, y, z, before, after, tag):
    k = (x, y, z)
    if k in fix: return
    x, y, z = int(x), int(y), int(z); k = (x, y, z)
    if k in fix: return
    fix[k] = dict(x=x, y=y, z=z, 전=key(before), 후=after, 항목=tag); why[tag] += 1

def group(r, pad=12):
    x0, y0, z0, x1, y1, z1 = r['bbox']
    V, (ox, oz) = L.read_box(x0-pad, z0-pad, x1+pad, z1+pad)
    solid = ~(scan151.tables()['air'][V] | scan151.tables()['plant'][V]) | np.isin(V, [i for i, n in enumerate(NM) if n in ('mangrove_roots', 'muddy_mangrove_roots')])
    lab, _ = ndi.label(solid, np.ones((3, 3, 3)), output=np.int32)
    c = lab[r['y']+64, r['z']-oz, r['x']-ox]; assert c, r
    m = lab == c; assert m.sum() == r['n'], (r['n'], m.sum(), r['bbox'])
    return V, ox, oz, m

def remove(r, tag):
    V, ox, oz, m = group(r)
    for yy, zz, xx in zip(*np.nonzero(m)):
        cur = V[yy, zz, xx]; wl = io.REG.props[cur].get('waterlogged') == 'true'
        put(int(xx+ox), int(yy-64), int(zz+oz), cur, 'minecraft:water[level=0]' if wl else 'minecraft:air', tag)
        for d in (1, 2):
            a = V[yy+d, zz, xx]
            if not scan151.tables()['plant'][a] or m[yy+d, zz, xx]: break
            put(int(xx+ox), int(yy-64+d), int(zz+oz), a, 'minecraft:air', tag+' 위 풀')

def empty(v): return scan151.tables()['air'][v] or scan151.tables()['plant'][v]

sel = lambda f: [r for r in R if f(r)]
inb = lambda r, a, b, c, d: a <= r['bbox'][0] and r['bbox'][3] <= b and c <= r['bbox'][2] and r['bbox'][5] <= d
# A1 레아 참나무 숲: 줄기 이어 세움
for r in sel(lambda r: r['곳'] == '건물:레아루카리아' and r['종류'].startswith('나무') and r['bbox'][0] >= 1820):
    V, ox, oz, m = group(r, 16)
    for yy, zz, xx in zip(*np.nonzero(m)):
        v = V[yy, zz, xx]; n = NM[v]
        if not n.endswith(('_log', '_wood')) or not empty(V[yy-1, zz, xx]): continue
        log = io.REG.get(n.replace('_wood', '_log'), axis='y'); col = []
        for d in range(1, 9):
            b = V[yy-d, zz, xx]
            if not empty(b): break
            col.append((yy-d, b))
        else: continue
        for y2, b in col: put(int(xx+ox), int(y2-64), int(zz+oz), b, key(log), 'A1 줄기')
# A2 노란 고리·안쪽 장식: 위가 트여 있어(천장 없음) 아래 바닥까지 받침 기둥 4개. 긴 기둥 = 벗긴 가문비 원목(서재 기둥과 같음), 짧은 기둥 = 맹그로브 울타리
for r in sel(lambda r: r['곳'] == '건물:레아루카리아' and r['종류'] == '인공 블록' and r['bbox'][1] >= 68 and r['bbox'][4] <= 87 and r['n'] >= 50):
    V, ox, oz, m = group(r, 16); rays = []
    for yy, zz, xx in zip(*np.nonzero(m)):
        if m[yy-1, zz, xx]: continue
        for d in range(1, 30):
            b = V[yy-d, zz, xx]
            if m[yy-d, zz, xx]: break
            if not empty(b): rays.append((d, int(xx), int(zz), int(yy))); break
    rays.sort(); pick = []
    cx, cz = np.mean([q[1] for q in rays]), np.mean([q[2] for q in rays])
    for d, xx, zz, yy in rays:
        if all(abs(xx-p[1])+abs(zz-p[2]) >= 8 for p in pick): pick.append((d, xx, zz, yy))
        if len(pick) == 4: break
    diag.append(('A2', r['bbox'], len(rays), pick))
    for d, xx, zz, yy in pick:
        mat = 'minecraft:stripped_spruce_log[axis=y]' if d > 6 else 'minecraft:mangrove_fence[east=false,north=false,south=false,waterlogged=false,west=false]'
        for k in range(1, d): put(xx+ox, yy-64-k, zz+oz, V[yy-k, zz, xx], mat, 'A2 받침 기둥')
# A3, A4(양털·작은 조각), A6 벽 2칸, B2–B6, C4: 걷음
for r in sel(lambda r: r['곳'] == '건물:레아루카리아' and r['종류'] == '인공 블록' and r['bbox'][4] < 0): remove(r, 'A3 걷음')
for r in sel(lambda r: r['곳'] == '건물:레아루카리아' and (r['n'] <= 3 or 'light_gray_wool' in r['블록']) and not (r['종류'] == '인공 블록' and r['bbox'][4] < 0)): remove(r, 'A4 걷음')
for r in sel(lambda r: r['곳'] == '건물:쌍탑 교회'): remove(r, 'A6 벽 걷음')
out = lambda r: r['곳'] == '건물 밖'
for r in sel(lambda r: out(r) and r['종류'].startswith('나무')):
    if inb(r, 3700, 4000, 4780, 4800): remove(r, 'B5 물가 잎')
    elif r['bbox'][0] < 1700 and 2200 < r['bbox'][2] < 3600: remove(r, 'B2 엘프 잎')
    else: remove(r, 'B6 1칸')
for r in sel(lambda r: out(r) and r['종류'] == '인공 블록'):
    remove(r, 'B3 색유리' if 'black_stained_glass' in r['블록'] else 'B6 1칸')
for r in sel(lambda r: out(r) and r['종류'] == '땅·돌' and r['n'] < 100):
    if r['bbox'][0] > 6000: remove(r, 'C4 경계 밖')
    elif r['bbox'][:3] == [3320, 96, 3224]: remove(r, 'B4 잔디')
    else: remove(r, 'B6 1칸')
# B1 버섯 대 늘림
def stem_fill(x0, z0, x1, z1, ylo, yhi, tag):
    V, (ox, oz) = L.read_box(x0, z0, x1, z1); n0 = 0
    for zz in range(V.shape[1]):
        for xx in range(V.shape[2]):
            col = V[:, zz, xx]
            for yy in range(ylo+64, yhi+65):
                if NM[col[yy]] != 'mushroom_stem' or not empty(col[yy+1]): continue
                for d in range(1, 5):
                    if NM[col[yy+d]].endswith('mushroom_block'):
                        for k in range(1, d): put(xx+ox, yy-64+k, zz+oz, col[yy+k], 'minecraft:mushroom_stem[down=true,east=true,north=true,south=true,up=true,west=true]', tag)
                        n0 += 1; break
                    if not empty(col[yy+d]): break
    return n0
for r in sel(lambda r: out(r) and 'mushroom_block' in ''.join(r['블록'])):
    x0, y0, z0, x1, y1, z1 = r['bbox']; diag.append(('B1', r['bbox'], stem_fill(x0, z0, x1, z1, y0-6, y1, 'B1 버섯 대')))
for x, y, z in [(746, 7, 2474), (602, 4, 3002), (652, 18, 3310), (833, 5, 2290), (1278, 9, 2255), (1539, 8, 2654)]:
    diag.append(('B1+', (x, y, z), stem_fill(x-3, z-3, x+3, z+3, y-2, y+2, 'B1 버섯 대(모서리)')))
# A5–A8 밑 틈 메움
want = {'거대 기둥 성소': 'A5', '쌍탑 교회': 'A6', '진입로 풍차': 'A7', '망대': 'A8', 'ㅁ자 길드 회관': 'A8', '유목 야영지': 'A8', '부엌 천막': 'A8', '용사 동상 남': 'A8', '하늘 제단': 'A8', '무선 전신탑': 'A8'}
DIRT = {'grass_block', 'podzol', 'mycelium', 'dirt_path', 'farmland', 'rooted_dirt'}
for b in B:
    tag = want.get(b['이름'])
    if not tag or b['틈2칸이상'] == 0: continue
    x1, y1, z1, x2, y2, z2 = b['상자']; V, (ox, oz) = L.read_box(x1, z1, x2, z2)
    sub = V[y1+64:y2+65, z1-oz:z2-oz+1, x1-ox:x2-ox+1]
    solid = ~(scan151.tables()['air'][sub] | scan151.tables()['plant'][sub] | scan151.tables()['fluid'][sub]); has = solid.any(0); low = np.argmax(solid, 0); nb = 0
    for zz, xx in zip(*np.nonzero(has)):
        y = y1+int(low[zz, xx])
        if y > b['바닥높이']+1: continue
        col = V[:, zz+z1-oz, xx+x1-ox]; g = []
        for yy in range(y+63, max(y+63-11, 0), -1):
            if empty(col[yy]): g.append(yy)
            else: break
        else: continue
        if not g or scan151.tables()['fluid'][col[g[-1]-1]]: continue
        if tag == 'A8' and len(g) < 2: continue          # A8 은 보고한 2칸 이상 열만
        base = NM[col[y+64]]
        gb = NM[col[g[-1]-1]]; mat = 'minecraft:dirt' if gb in DIRT else key(col[g[-1]-1])
        if gb in ('snow',): mat = 'minecraft:snow_block'
        if base.endswith(('_fence', '_wall', '_log')): mat = key(col[y+64])   # 울타리·담·원목 다리는 같은 블록으로 땅까지
        for yy in g: put(xx+x1, yy-64, zz+z1, col[yy], mat, f'{tag} 밑 틈 {b["이름"]}')
        nb += 1
    diag.append((tag, b['이름'], b['상자'][:3], nb))
F = list(fix.values()); json.dump(F, open(WS/'QA/18-0/고칠_떠있음.json', 'w', encoding='utf8'), ensure_ascii=False)
for d in diag: print(*d)
print(len(F)); [print(k, v) for k, v in sorted(why.items())]
print(collections.Counter(f['후'].split('[')[0] for f in F).most_common(12))
