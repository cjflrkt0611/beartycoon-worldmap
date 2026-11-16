"""05-0B4 /tp 좌표 12곳: 볼 것(바이옴·바닥 조건)에 맞는 칸을 시작점 둘레에서 찾아, 적용 후 판독의 표면 바이옴·바닥·덮개·전 바이옴을 함께 적는다.
발 높이 = 지면+1(눈층·풀 칸은 설 수 있음). 출력 QA/05-0B4_tp좌표.json. 실행: python -I Source/05-0B4_좌표.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from b50_공통 import *
A, na, ba = load_read('05-0B4_전'); B, nb, bb = load_read('05-0B4_적용후')
NB = np.array(nb, dtype=object); BB = np.array(bb, dtype=object); BA = np.array(ba, dtype=object); NA = np.array(na, dtype=object)
g = B['g'].astype(int)
PL = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('선인장',)), []))
SOLID = {'grass_block', 'snow_block', 'stone', 'andesite', 'podzol', 'coarse_dirt', 'gravel', 'tuff', 'dirt', 'moss_block', 'cobblestone', 'sand'}
SN = ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'grove')
# (이름, 시작점, 바이옴, 덮개 조건, 바라볼 방향)
SPOTS = [('툰드라 평원(눈밭)', (3850, 700), ('snowy_plains',), 'snow', (0, -1)),
         ('툰드라 숲(눈 덮인 가문비)', (3650, 1100), ('snowy_taiga',), 'snow', (1, 0.2)),
         ('툰드라 눈밭 안 옛 맨땅 → 눈층(툰드라화)', None, SN, 'addsnow', (0, -1)),
         ('설산(03-1) 둘레 이음', (4420, 950), None, None, (1, 0)),
         ('툰드라–바람 산맥(W3) 눈 없는 풀밭', (4300, 1500), ('meadow', 'forest', 'plains'), 'plant', (1, 0.5)),
         ('바람 고원 윗면 meadow(높이 날아도 비)', (4960, 1660), ('meadow',), None, (0.3, 1)),
         ('C 다리 서쪽 끝 앞(고원①)', (4680, 1935), None, None, (1, 0)),
         ('바람 동쪽 저지대(옛 snowy_taiga → forest·plains)', (5450, 2380), ('forest', 'plains', 'meadow'), 'plant', (-1, -0.3)),
         ('북쪽 해안(앞바다 cold_ocean)', (4000, 230), None, None, (0, -1)),
         ('B3 경계 이음 r.6.2(X3300 Z1250)', (3330, 1250), None, None, (-1, 0)),
         ('B3 경계 이음 r.7.3(X3650 Z1650)', (3650, 1650), ('plains', 'forest', 'meadow', 'snowy_taiga', 'snowy_plains', 'copper', 'russet', 'maple', 'olive'), None, (-1, 0.3)),
         ('툰드라 남동 옛 windswept', (4560, 1160), None, None, (1, 0.3))]
Z = np.load(ED/'05-0B4_설계.npz'); J = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8')); w = J['창']
ADD = np.zeros((6000, 6000), bool); h, w_ = Z['ADDSNOW'].shape; ADD[w['z0']:w['z0']+h, w['x0']:w['x0']+w_] = Z['ADDSNOW']
out = []
for nm, seed, bios, cov, look in SPOTS:
    if seed is None:
        zz, xx = np.nonzero(ADD[::8, ::8]); k = len(zz)//2; seed = (int(xx[k])*8, int(zz[k])*8)
    x0, z0 = seed; r = 80; s = (slice(max(z0-r, 0), z0+r), slice(max(x0-r, 0), x0+r))
    land = (B['g'][s] > -64) & (B['fl'][s] <= B['g'][s])
    m = land & np.isin(NB[B['gid'][s]], list(SOLID)) & ~np.isin(NB[B['tid'][s]], [n for n in nb if 'leaves' in n]) | (land & nm.startswith('C 다리'))
    if bios: m &= np.isin(BB[B['bio'][s]], bios)
    if cov == 'snow': m &= (NB[B['cov'][s]] == 'snow') | (NB[B['gid'][s]] == 'snow_block')
    if cov == 'plant': m &= np.isin(NB[B['cov'][s]], list(PL - {'snow'}))
    if cov == 'addsnow': m &= ADD[s] & (NB[B['cov'][s]] == 'snow')
    hd = (NB[B['cov'][s]] == 'air') | np.isin(NB[B['cov'][s]], list(PL))
    m &= hd
    zz, xx = np.nonzero(m)
    if not len(zz): out.append(dict(이름=nm, 실패=True, 시작점=seed)); continue
    k = np.argmin((zz+s[0].start-z0)**2 + (xx+s[1].start-x0)**2); x, z = int(xx[k])+s[1].start, int(zz[k])+s[0].start
    yaw = round(float(np.degrees(np.arctan2(-look[0], look[1])) % 360))
    out.append(dict(이름=nm, 명령=f'/tp @s {x} {g[z, x]+1} {z} {yaw} 10', x=x, z=z, 표면바이옴_후=str(BB[B['bio'][z, x]]), 표면바이옴_전=str(BA[A['bio'][z, x]]),
                    바닥_후=str(NB[B['gid'][z, x]]), 덮개_후=str(NB[B['cov'][z, x]]), 바닥_전=str(NA[A['gid'][z, x]]), 덮개_전=str(NA[A['cov'][z, x]])))
(QA/'05-0B4_tp좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for o in out: print(o)
