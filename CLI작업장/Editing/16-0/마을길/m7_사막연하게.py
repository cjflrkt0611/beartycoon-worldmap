"""사막 마을 길을 연하게(세계 읽기만). python -I -X utf8 m7_사막연하게.py
지금 정본에서 이 작업이 사막에 쓴 길 칸(1차 + 보정, 지금도 붉은 사암·매끄러운 사암 계열인 칸)을 찾아,
재질 안 A·B·C마다 바꿀 칸(전 = 지금 블록, 후 = 새 재질, 반블록은 같은 계열 반블록)을 만든다.
무리: 주 재질 85%↑, 보조 둘은 10칸↑ 굽은 무리, 가장자리는 잔 잡음으로 흐리게(낱칸 점 없음).
출력: 연하게칸_<안>.npz, 연하게.json, 연하게2d.npz(그림용)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import mg_lib as M, route_lib as R
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.1f}s]', *a, flush=True)
def nm(k): return k.split('[')[0].replace('minecraft:', '')
OLDSET = {'cut_red_sandstone', 'red_sandstone', 'smooth_sandstone', 'cut_red_sandstone_slab', 'red_sandstone_slab', 'smooth_sandstone_slab'}
PALS = {  # (주, 보조1, 보조2), (반블록 셋), 설명
    'A': (('smooth_sandstone', 'sandstone', 'sand'), ('smooth_sandstone_slab', 'sandstone_slab', 'sandstone_slab'), '매끄러운 사암 + 사암·모래 얼룩'),
    'B': (('end_stone_bricks', 'smooth_sandstone', 'sandstone'), ('end_stone_brick_slab', 'smooth_sandstone_slab', 'sandstone_slab'), '연한 노란 벽돌(엔드 돌 벽돌) + 매끄러운 사암·사암'),
    'C': (('packed_mud', 'smooth_sandstone', 'mud_bricks'), ('mud_brick_slab', 'smooth_sandstone_slab', 'mud_brick_slab'), '다진 진흙(흙빛 갈색) + 매끄러운 사암·진흙 벽돌'),
    'D': (('white_terracotta', 'smooth_sandstone', 'sandstone'), ('smooth_sandstone_slab', 'smooth_sandstone_slab', 'sandstone_slab'), '흰 테라코타(옅은 분홍빛 베이지) + 매끄러운 사암·사암'),
}
STAR = 'B'
# 1) 이 작업이 쓴 길 칸 자리
pos = {}
for f in ('바꿀칸_사막.npz', '보정칸.npz'):
    d = np.load(os.path.join(HERE, f)); KT = [str(k) for k in d['KT']]
    for x, y, z, b, a in d['E']:
        if 5000 <= x <= 5400 and 2950 <= z <= 3250 and nm(KT[a]) in OLDSET: pos[(int(x), int(y), int(z))] = True
log('쓴 길 칸 자리', len(pos))
# 2) 지금 정본에서 아직 길 재질인 칸
cells = []
T = 128; tiles = {}
for (x, y, z) in pos: tiles.setdefault((x//T*T, z//T*T), []).append((x, y, z))
for (tx, tz), ps in sorted(tiles.items()):
    V, (ox, oz) = L.read_box(tx, tz, tx+T-1, tz+T-1)
    for (x, y, z) in ps:
        k = io.REG.keys[V[y+64, z-oz, x-ox]]
        bl = nm(io.REG.keys[V[y+63, z-oz, x-ox]])
        if nm(k) in OLDSET: cells.append((x, y, z, k, bl))
    del V
log('지금도 길 재질인 칸', len(cells))
# 3) 무리
xs = np.array([c[0] for c in cells]); zs = np.array([c[2] for c in cells])
X0, Z0 = xs.min()-2, zs.min()-2; SX, SZ = xs.max()-X0+3, zs.max()-Z0+3
COL = np.zeros((SZ, SX), bool); COL[zs-Z0, xs-X0] = True
def clusters(seed, frac, base):
    nz = R.noise((SZ, SX), 4.0, seed)+0.45*R.noise((SZ, SX), 1.3, seed+1)    # 잔 잡음 = 굽은 무리
    nz = (nz-nz[base].mean())/nz[base].std()+EDGEB                            # 길 가장자리 쪽에 보조 무리가 잘 생기게 = 경계가 흐려짐
    v = nz[base]; q = np.quantile(v, 1-frac)
    m = base & (nz > q); lab, n = nd.label(m); sz = nd.sum(m, lab, range(1, n+1)); ok = np.zeros(n+1, bool); ok[1:] = np.array(sz) >= 10
    return ok[lab]
DT = nd.distance_transform_edt(COL)
EDGEB = nd.gaussian_filter(0.7*np.exp(-(DT-1)/1.5)*(R.noise((SZ, SX), 6.0, 2333) > -0.3), 1.5)   # 가장자리 덤(곳곳 끊김 → 나란한 띠 아님)
MAT = np.zeros((SZ, SX), np.uint8)
S1 = clusters(2301, 0.12, COL); MAT[S1] = 1
S2 = clusters(2311, 0.07, COL & ~S1) & ~S1; MAT[S2] = 2
log('보조 무리 칸', int(S1.sum()), int(S2.sum()), '가장자리 칸 비율', round(float((DT[COL] <= 1).mean()), 2))
for a in range(-32, SZ, 32):            # 64칸 창 주 86%↑
    for b in range(-32, SX, 32):
        a0, b0 = max(0, a), max(0, b); r_ = COL[a0:a+64, b0:b+64]
        if r_.sum() < 30: continue
        while ((MAT[a0:a+64, b0:b+64] == 0) & r_).sum()/r_.sum() < 0.86:
            lab, n = nd.label((MAT > 0) & COL); ids = [i for i in np.unique(lab[a0:a+64, b0:b+64]) if i > 0]
            if not ids: break
            ids.sort(key=lambda i: (lab == i).sum()); MAT[lab == ids[0]] = 0
out = {'칸': len(cells), '주비율': round(float(((MAT == 0) & COL).sum()/COL.sum()), 3)}
recs = M.records(); AFTER = {}
for p, (mats, slabs, desc) in PALS.items():
    E = []
    for (x, y, z, k, bl) in cells:
        m = MAT[z-Z0, x-X0]
        if nm(k).endswith('_slab'): new = f'minecraft:{slabs[m]}[type=bottom,waterlogged=false]'
        else:
            new = 'minecraft:'+mats[m]
            if mats[m] == 'sand' and bl in ('air', 'cave_air', 'water', 'short_grass', 'dead_bush'):   # 모래는 떨어지는 블록
                new = 'minecraft:sandstone'
        E.append((x, y, z, k, new))
    # 모래 칸 밑 확인은 쓰기 때 '전 블록 비교'만 하므로 여기서 밑이 공기인 모래는 사암으로 바꿈
    E = [e for e in E if e[3] != e[4]]
    AFTER[p] = {(e[0], e[2]): e[4] for e in E}
    inb = lambda e: [r['i'] for r in recs if r['x0'] <= e[0] <= r['x1'] and r['z0'] <= e[2] <= r['z1'] and r['i'] != 48]
    kept = [(e[0], e[1], e[2], inb(e)) for e in E if inb(e)]
    E = [e for e in E if not inb(e)]                   # 설치 건물 상자 안 칸은 그대로 둠(1차에 상자 가장자리에 들어간 길 칸)
    inbox = [e for e in E if inb(e)]
    out.setdefault('상자안이라_그대로', kept)
    KT = sorted({e[3] for e in E} | {e[4] for e in E}); ki = {k: i for i, k in enumerate(KT)}
    arr = np.array([(e[0], e[1], e[2], ki[e[3]], ki[e[4]]) for e in E], np.int32).reshape(-1, 5)
    np.savez_compressed(os.path.join(HERE, f'연하게칸_{p}.npz'), E=arr, KT=np.array(KT), WHY=np.array([f'사막 길 연하게({p}안)']*len(E)))
    cnt = {}
    for e in E: cnt[nm(e[4])] = cnt.get(nm(e[4]), 0)+1
    out[p] = dict(설명=desc, 바꿀칸=len(E), 후재질=cnt, 설치상자안=len(inbox))
np.savez_compressed(os.path.join(HERE, '연하게2d.npz'), MAT=MAT, COL=COL, origin=np.array([X0, Z0]),
                    cells=np.array([(c[0], c[1], c[2], 1 if nm(c[3]).endswith('_slab') else 0) for c in cells], np.int32),
                    cur=np.array([nm(c[3]) for c in cells]), **{f'after_{p}': np.array([nm(AFTER[p].get((c[0], c[2]), c[3])) for c in cells]) for p in PALS})
print('밑이 빈 칸', sum(1 for c in cells if c[4] in ('air', 'cave_air', 'water')), '상자48 안', sum(1 for c in cells if 5103 <= c[0] <= 5234 and 3001 <= c[2] <= 3105))
json.dump(dict(out, 별=STAR), open(os.path.join(HERE, '연하게.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log(json.dumps(out, ensure_ascii=False))
