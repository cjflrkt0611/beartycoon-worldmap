"""05-0B5 /tp 좌표 14곳: 볼 것(바이옴·바닥 조건)에 맞는 칸을 시작점 둘레에서 찾아, 적용 후 판독의 표면 바이옴·바닥·덮개·전 바이옴을 함께 적는다.
발 높이 = 지면+1(풀 칸은 설 수 있음). 출력 QA/05-0B5_tp좌표.json. 실행: python -I Source/05-0B5_좌표.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from b50_공통 import *
A, na, ba = load_read('05-0B5_전'); B, nb, bb = load_read('05-0B5_적용후')
NB = np.array(nb, dtype=object); BB = np.array(bb, dtype=object); BA = np.array(ba, dtype=object); NA = np.array(na, dtype=object)
g = B['g'].astype(int)
PL = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('선인장', '눈층')), []))
SOLID = {'grass_block', 'stone', 'andesite', 'podzol', 'coarse_dirt', 'gravel', 'tuff', 'dirt', 'moss_block', 'cobblestone', 'sand', 'red_sand', 'terracotta', 'mud', 'mossy_cobblestone'}
Z = np.load(ED/'05-0B5_설계.npz'); J = json.loads((ED/'05-0B5_설계.json').read_text(encoding='utf8')); w = J['창']
def full(k):
    a = np.zeros((6000, 6000), bool); h, w_ = Z[k].shape; a[w['z0']:w['z0']+h, w['x0']:w['x0']+w_] = Z[k]; return a
APN = full('APN'); LK = full('LAKESIDE'); M5 = full('M5'); MC = full('MOSSC'); GD = full('GARDEN')
TC = [n for n in na if 'terracotta' in n and n != 'terracotta']
# (이름, 시작점, 바이옴, 조건, 바라볼 방향)
SPOTS = [('사막 외벽 바깥 바닥(남쪽, 단색 테라코타)', (5390, 4120), ('badlands',), lambda s: APN[s] & (NB[B['gid'][s]] == 'terracotta'), (0.3, -1)),
         ('옛 자갈·거친 흙 타원 고리 자리(사막 북서)', (4430, 2660), None, lambda s: (NA[A['gid'][s]] != NB[B['gid'][s]]), (1, 0.6)),
         ('색 테라코타 등고선 띠 자리(사막 동쪽 외벽 바깥 바닥 쪽)', (5780, 3250), None, lambda s: APN[s] | np.isin(NB[B['gid'][s]], TC), (-1, 0)),
         ('사막 남쪽 붉은 모래 띠', (5640, 4030), None, lambda s: np.isin(NB[B['gid'][s]], ['red_sand', 'terracotta']), (-1, -0.3)),
         ('사바나(사막 북서 잔디 가장자리)', (4600, 2700), ('savanna',), lambda s: np.isin(NB[B['cov'][s]], ['short_dry_grass', 'tall_dry_grass', 'air']), (1, 0.4)),
         ('④ 건조 시험 구역 서쪽 옛 반점 자리', (4935, 2605), None, None, (1, 0)),
         ('사막 분지(desert)', (4990, 3250), ('desert',), None, (0, 1)),
         ('포니 협곡 사이 잔디 고원', (3080, 5100), ('wooded_badlands',), lambda s: NB[B['gid'][s]] == 'grass_block', (1, 0.2)),
         ('포니 새 모래사장(06-2)', (3337, 4993), ('beach',), None, (0.37, -0.93)),
         ('멜레멜레 화원 가장자리', (3823, 5066), ('meadow',), lambda s: ~GD[s], (1, 0)),
         ('아칼라 호숫가(3층 호수 둘레)', (3718, 4432), None, lambda s: (B['fl'][s] > B['g'][s]-1) | (NB[B['gid'][s]] == 'grass_block'), (0, -1)),
         ('버려진 섬 폐허 둘레', (3077, 4438), ('plains',), lambda s: (NB[B['gid'][s]] == 'grass_block'), (1, 0.3)),
         ('로비–사막 연결(W6)', (3980, 3150), None, None, (1, 0)),
         ('B3·B4·B1 남긴띠 이음(r.7.6)', (3700, 3450), None, lambda s: M5[s], (-1, 0.3)),
         ('B4 남긴띠 이음(r.9.4)', (4900, 2530), None, lambda s: M5[s], (0, 1))]
out = []
for nm, seed, bios, cond, look in SPOTS:
    x0, z0 = seed
    for r in (90, 300):          # 가까이 없으면 넓혀 찾음
        s = (slice(max(z0-r, 0), z0+r), slice(max(x0-r, 0), x0+r))
        land = (B['g'][s] > -64) & (B['fl'][s] <= B['g'][s])
        m = land & np.isin(NB[B['gid'][s]], list(SOLID)) & ~np.isin(NB[B['tid'][s]], [n for n in nb if 'leaves' in n])
        if bios: m &= np.isin(BB[B['bio'][s]], bios)
        if cond is not None: m &= cond(s)
        hd = (NB[B['cov'][s]] == 'air') | np.isin(NB[B['cov'][s]], list(PL))
        m &= hd & (B['top'][s] <= B['g'][s] + 2)
        zz, xx = np.nonzero(m)
        if len(zz): break
    if not len(zz): out.append(dict(이름=nm, 실패=True, 시작점=seed)); continue
    k = np.argmin((zz+s[0].start-z0)**2 + (xx+s[1].start-x0)**2); x, z = int(xx[k])+s[1].start, int(zz[k])+s[0].start
    yaw = round(float(np.degrees(np.arctan2(-look[0], look[1])) % 360))
    out.append(dict(이름=nm, 명령=f'/tp @s {x} {g[z, x]+1} {z} {yaw} 10', x=x, z=z, 표면바이옴_후=str(BB[B['bio'][z, x]]), 표면바이옴_전=str(BA[A['bio'][z, x]]),
                    바닥_후=str(NB[B['gid'][z, x]]), 덮개_후=str(NB[B['cov'][z, x]]), 바닥_전=str(NA[A['gid'][z, x]]), 덮개_전=str(NA[A['cov'][z, x]])))
(QA/'05-0B5_tp좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for o in out: print(o)
