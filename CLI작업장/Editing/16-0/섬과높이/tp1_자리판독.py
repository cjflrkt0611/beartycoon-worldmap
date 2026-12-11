# 게임 확인용 /tp 자리 판독(정본 읽기만): 설 수 있는 칸(단단한 블록 위 두 칸이 비고 물이 아님, 인공 블록 아님)을 목표 가까이에서 찾는다.
# 섬은 지금 자리와, 권장안대로 옮긴 뒤 같은 기둥이 갈 자리(변환 좌표)를 함께 적는다. → tp자리.json
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
import b94_lib as L, b31_io as io
from c12 import kind_of, is_art
import importlib; P = importlib.import_module('p0_공통')
IS = P.isl_masks(); FIN = json.load(open(HERE/'최종자리.json', encoding='utf8'))
def stand(x, z, R=40, want=None, miny=-64):
    V, (ax, az) = L.read_box(x-R, z-R, x+R, z+R)
    names = io.REG.names; kd = np.array([kind_of(n) for n in names]); art = np.array([is_art(n) for n in names])
    k = kd[V]; best = None
    for r in range(0, R):
        for dz in range(-r, r+1):
            for dx in range(-r, r+1):
                if max(abs(dx), abs(dz)) != r: continue
                col = k[:, z+dz-az, x+dx-ax]; sol = np.nonzero(col == 3)[0]
                if not len(sol): continue
                g = sol[-1]
                if g+2 >= 384 or col[g+1] not in (0, 1) or col[g+2] not in (0, 1): continue
                b = V[g, z+dz-az, x+dx-ax]
                if art[b] or names[b] in ('water', 'lava') or kd[V[g+1, z+dz-az, x+dx-ax]] == 2: continue
                if want and names[b] not in want: continue
                if g-64+1 < miny: continue
                return dict(x=x+dx, y=int(g-64+1), z=z+dz, 발밑=names[b])
    return None
def mv_of(plan, nm):
    for m in FIN[plan]:
        if m.get('섬') == nm: return m
def after(nm, plan, x, z):
    m = mv_of(plan, nm); isl = IS[nm]; cx, cz = P.center(isl); tx, tz = P.solve_t(m['k'], cx, cz, m['dx'], m['dz'])
    X, Z = P.fwd(m['k'], tx, tz, np.array([x]), np.array([z])); return int(np.asarray(X)[0]), int(np.asarray(Z)[0])
OUT = {}
GOOD = ('grass_block', 'sand', 'coarse_dirt', 'dirt', 'podzol', 'red_sand', 'terracotta', 'stone', 'gravel', 'moss_block', 'rooted_dirt', 'packed_mud', 'mud')
for nm, plan in (('버려진', 'T1'), ('포니', 'T1'), ('멜레멜레', '안1'), ('아칼라', '안1')):
    cx, cz = P.center(IS[nm]); s = stand(int(cx), int(cz), 70, GOOD, 72)
    if s is None: OUT[nm] = None; continue
    ax_, az_ = after(nm, plan, s['x'], s['z'])
    OUT[nm] = dict(지금=s, 옮긴뒤=dict(x=ax_, y=s['y'], z=az_), 안=plan)
# 쌍둥이 해협을 바라보는 자리: 포니 땅 중 (옮긴 뒤) 버려진 땅에 가장 가까운 칸 근처, 북쪽(yaw 180)을 봄
def land_pts(nm, plan):
    isl = IS[nm]; m = mv_of(plan, nm); cx, cz = P.center(isl); tx, tz = P.solve_t(m['k'], cx, cz, m['dx'], m['dz'])
    D = P.data(); zz, xx = np.nonzero(isl['mask']); X = xx+isl['x0']; Z = zz+isl['z0']
    g = D['ground'][Z-D['Z0'], X-D['X0']]; sel = g >= 64; X, Z = X[sel], Z[sel]
    X2, Z2 = P.fwd(m['k'], tx, tz, X, Z); return X, Z, np.asarray(X2), np.asarray(Z2)
bx, bz, bx2, bz2 = land_pts('버려진', 'T1'); px_, pz_, px2, pz2 = land_pts('포니', 'T1')
from scipy.spatial import cKDTree
d, j = cKDTree(np.c_[bx2, bz2]).query(np.c_[px2, pz2]); i = int(np.argmin(d))
s = stand(int(px_[i]), int(pz_[i])+12, 20, GOOD)      # 지금 세계 기준 포니 북쪽 바닷가 조금 안쪽
if s:
    a = after('포니', 'T1', s['x'], s['z']); OUT['해협_포니북쪽'] = dict(지금=s, 옮긴뒤=dict(x=a[0], y=s['y'], z=a[1]), 바라볼곳='북쪽(버려진 섬) yaw 180', 땅사이=float(d[i]))
# 본토 엘프 서쪽 해안에서 서쪽(멜레멜레) 보기: z 2930, 해안 첫 땅 근처
D = P.data(); row = D['ground'][2930-D['Z0'], 0-D['X0']:800-D['X0']]; fx = int(np.argmax(row >= 64))
OUT['엘프서쪽해안'] = dict(지금=stand(fx+6, 2930, 20, GOOD), 바라볼곳='서쪽(멜레멜레·아칼라) yaw 90')
row = D['ground'][3600-D['Z0'], 0-D['X0']:900-D['X0']]; fx = int(np.argmax(row >= 64))
OUT['쌍둥이산서쪽해안'] = dict(지금=stand(fx+6, 3600, 20, GOOD), 바라볼곳='서쪽(아칼라) yaw 90')
# 구름 확인
OUT['로비광장'] = dict(지금=stand(3076, 3214, 12), 바라볼곳='위(구름 높이)')
OUT['바람마을'] = dict(지금=stand(5030, 1760, 20), 바라볼곳='위·동북 고원')
OUT['북부설산최고봉근처'] = dict(지금=stand(3663, 339, 12), 바라볼곳='아래(구름 위로 뚫는지)')
json.dump(OUT, open(HERE/'tp자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in OUT.items(): print(k, json.dumps(v, ensure_ascii=False))
