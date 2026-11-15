"""05-0B3 /tp 좌표 12곳: 볼 것(바이옴·바닥 조건)에 맞는 칸을 시작점 둘레에서 찾아, 적용 후 판독의 표면 바이옴·바닥·덮개·전 바이옴을 함께 적는다. 출력 QA/05-0B3_tp좌표.json"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
A, na, ba = load_read('05-0B3_전'); B, nb, bb = load_read('05-0B3_적용후')
NB = np.array(nb, dtype=object); BB = np.array(bb, dtype=object); BA = np.array(ba, dtype=object); NA = np.array(na, dtype=object)
g = B['g'].astype(int)
PL = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
SPOTS = [('황혼 체크무늬 자리(옛 다각형 줄)', (2600, 2250), ('russet', 'maple', 'amber', 'copper', 'olive'), True, (0, -1)),
         ('황혼 부채꼴 자리', (3200, 2000), ('russet', 'maple', 'amber', 'copper', 'olive'), True, (-1, -0.2)),
         ('단풍 4칸 점 자리', (2807, 2008), ('russet', 'maple', 'amber', 'copper', 'olive'), True, (0.3, -1)),
         ('황혼–로비 수관 구멍 자리', (2210, 1974), ('russet', 'maple', 'amber', 'copper', 'olive', 'plains'), True, (0, -1)),
         ('황혼 북쪽 눈 경계(눈밭 남쪽 끝)', (2520, 1010), ('russet', 'olive', 'maple'), True, (0, -1)),
         ('황혼 북쪽 옛 taiga → 단풍(높이 눈 없음)', (3300, 900), ('russet', 'olive', 'maple', 'copper'), True, (0, -1)),
         ('로비 고원 meadow', (3150, 3060), ('meadow',), True, (1, 0.3)),
         ('로비 산록 plains', (2560, 2950), ('plains',), True, (1, 0.4)),
         ('로비 바깥 sunflower_plains', (2447, 3078), ('sunflower_plains',), True, (1, 0.5)),
         ('서쪽 B2 경계 이음(X2048 Z1300)', (2052, 1300), None, True, (-1, 0)),
         ('서쪽 B1 경계 이음(X2048 Z2800)', (2052, 2800), None, True, (-1, 0)),
         ('r.4.7 쌍둥이산 동쪽(05-0B1b 곧은 경계 굽힌 곳)', (2232, 3990), None, True, (-1, -0.2))]
out = []
for nm, (x0, z0), bios, needplant, look in SPOTS:
    r = 60; s = (slice(z0-r, z0+r), slice(x0-r, x0+r))
    land = (B['g'][s] > -64) & (B['fl'][s] <= B['g'][s])
    m = land & (NB[B['gid'][s]] == 'grass_block') & ~np.isin(NB[B['tid'][s]], [n for n in nb if 'leaves' in n])
    if bios: m &= np.isin(BB[B['bio'][s]], bios)
    if needplant: m &= np.isin(NB[B['cov'][s]], list(PL))
    zz, xx = np.nonzero(m)
    if not len(zz): out.append(dict(이름=nm, 실패=True)); continue
    k = np.argmin((zz-r)**2 + (xx-r)**2); x, z = int(xx[k])+x0-r, int(zz[k])+z0-r
    yaw = round(float(np.degrees(np.arctan2(-look[0], look[1])) % 360))
    out.append(dict(이름=nm, 명령=f'/tp @s {x} {g[z, x]+1} {z} {yaw} 10', x=x, z=z, 표면바이옴_후=str(BB[B['bio'][z, x]]), 표면바이옴_전=str(BA[A['bio'][z, x]]),
                    바닥_후=str(NB[B['gid'][z, x]]), 덮개_후=str(NB[B['cov'][z, x]]), 바닥_전=str(NA[A['gid'][z, x]]), 덮개_전=str(NA[A['cov'][z, x]])))
(QA/'05-0B3_tp좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for o in out: print(o)
