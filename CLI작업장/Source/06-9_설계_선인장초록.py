"""06-9 ③ 사막 선인장 조형 초록 통일(설계). 06-8 조형 15곳 중 마른 2곳(6·16)과 쓰러진 2곳(4·9)을
06-8 살아 있는 조형과 같은 재료(초록 테라코타 주재료 + 초록 콘크리트·라임 테라코타 세로 골)로 다시 칠한다. 모양은 그대로(쓰러진 모양 유지).
- 몸통 칸: Editing/06-8_편집_선인장조형.npz 의 body 중 그 조형 중심에 가장 가까운 칸, 지금(백업/06-9) 블록이 테라코타·콘크리트 계열인 칸
- 마른 조형의 '빈 골'(갈비뼈처럼 비운 칸)은 메운다: 공기 칸 중 수평 4이웃 중 3개 이상이 몸통인 칸(되풀이)
- 서 있는 것: 층마다 2D 덩어리 중심 기준 각도로 세로 골. 쓰러진 것: 누운 축(발자국 주성분) 기준 단면 각도로 골
- 검사: 15곳 몸통·둘레(반지름 24, 높이 0–30) 안 갈색·흰색 테라코타(brown/terracotta/light_gray/white) 칸 0
월드 쓰기 없음 → Editing/06-9_편집_선인장.npz, QA/06-9_선인장_설계.json
실행: python -I Source/06-9_설계_선인장초록.py [후]"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR
from b41_vol import load_box
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-9'
AFTER = len(sys.argv) > 1 and sys.argv[1] == '후'
SRC = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region' if AFTER else BK
S = REG.get
GT, GC, LT = S('green_terracotta'), S('green_concrete'), S('lime_terracotta')
BODYMAT = ('green_terracotta', 'green_concrete', 'lime_terracotta', 'brown_terracotta', 'terracotta', 'light_gray_terracotta')
BADMAT = ('brown_terracotta', 'terracotta', 'light_gray_terracotta', 'white_terracotta', 'white_concrete', 'brown_concrete')
D8 = json.loads((QA/'06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록']
CENT = {r['번호']: r for r in D8 if r.get('새중심')}
BODY = np.load(ED/'06-8_편집_선인장조형.npz', allow_pickle=True)['body']
cids = np.array(sorted(CENT)); cxz = np.array([[CENT[i]['새중심'][0], CENT[i]['새중심'][2]] for i in cids], float)
d = np.hypot(BODY[:, 0, None]-cxz[None, :, 0], BODY[:, 2, None]-cxz[None, :, 1])
owner = cids[np.argmin(d, 1)]
TARGET = [4, 6, 9, 16]
E = {}
REP = []
rng = np.random.default_rng(6909)
def mat(a, lit, rib_n, phase):
    rib = int(((a+phase) % (2*math.pi))/(2*math.pi)*rib_n)
    if rib % 2 == 1: return GC if lit < 0.3 else GT
    return LT if (lit > 0.55 and rib % 4 == 0) else GT
def box_of(cid, R=24):
    c = CENT[cid]['새중심']
    return c[0]-R, c[2]-R, c[0]+R+1, c[2]+R+1, c[1]-6, c[1]+30
for cid in sorted(CENT):
    x0, z0, x1, z1, y0, y1 = box_of(cid)
    V = load_box(x0, z0, x1, z1, y0, y1, src=SRC)
    nm = np.array(REG.names)
    N = nm[V]
    own = BODY[owner == cid]
    info = dict(번호=cid, 종류=CENT[cid]['종류'], 중심=CENT[cid]['새중심'])
    if cid in TARGET and not AFTER:
        bm = np.zeros(V.shape, bool)
        for (x, y, z) in own:
            if x0 <= x < x1 and z0 <= z < z1 and y0 <= y < y1 and N[y-y0, z-z0, x-x0] in BODYMAT: bm[y-y0, z-z0, x-x0] = True
        n_body = int(bm.sum())
        # 빈 골 메우기
        filled = 0
        air = np.isin(N, ['air', 'cave_air'])
        for _ in range(4):
            nb = np.zeros(V.shape, np.int8)
            nb[:, 1:, :] += bm[:, :-1, :]; nb[:, :-1, :] += bm[:, 1:, :]; nb[:, :, 1:] += bm[:, :, :-1]; nb[:, :, :-1] += bm[:, :, 1:]
            add = air & ~bm & (nb >= 3)
            if not add.any(): break
            bm |= add; air &= ~add; filled += int(add.sum())
        phase = rng.uniform(0, 2*math.pi); rib_n = int(rng.choice([8, 10, 12])); light = rng.uniform(0, 2*math.pi)
        yy, zz, xx = np.nonzero(bm)
        newm = np.zeros(len(yy), np.int32)
        fallen = CENT[cid]['종류'].startswith('쓰러진')
        if fallen:
            fp = np.unique(np.stack([xx, zz], 1), axis=0).astype(float)
            mu = fp.mean(0); u, s_, vt = np.linalg.svd(fp-mu); ax = vt[0]; pv = np.array([-ax[1], ax[0]])
            ycen = np.median(yy)
            for i, (y, z, x) in enumerate(zip(yy, zz, xx)):
                a_ = (np.array([x, z])-mu) @ pv; h_ = y-ycen
                a = math.atan2(h_, a_+0.01)
                newm[i] = mat(a, math.cos(a-light), rib_n, phase)
        else:
            for y in np.unique(yy):
                lay = bm[y]; lab, n = nd.label(lay)
                for k in range(1, n+1):
                    zk, xk = np.nonzero(lab == k); cz_, cx_ = zk.mean(), xk.mean()
                    sel = (yy == y)
                    for i in np.nonzero(sel)[0]:
                        if lab[zz[i], xx[i]] != k: continue
                        a = math.atan2(zz[i]-cz_, xx[i]-cx_+0.01)
                        newm[i] = mat(a, math.cos(a-light), rib_n, phase)
        nch = 0
        for i, (y, z, x) in enumerate(zip(yy, zz, xx)):
            o = int(V[y, z, x]); s = int(newm[i])
            if o != s: E[(int(x+x0), int(y+y0), int(z+z0))] = (s, o); nch += 1; V[y, z, x] = s
        info.update(몸통칸=n_body, 빈골메움=filled, 바꾼칸=nch)
    N = np.array(REG.names)[V]
    # 검사: 몸통 자리 둘레의 갈색·흰색 조형 블록
    near = np.zeros(V.shape[1:], bool)
    for (x, y, z) in own:
        if x0 <= x < x1 and z0 <= z < z1: near[z-z0, x-x0] = True
    near = nd.binary_dilation(near, iterations=2)
    bad = np.isin(N, BADMAT) & near[None]
    if bad.any() and not AFTER:
        # 몸통 밑 모래 속에 묻힌 옛 테라코타(06-8 전 조형 찌꺼기) → 모래
        SAND = S('sand'); nsand = 0
        for y, z, x in zip(*np.nonzero(bad)):
            if N[y+1, z, x] in ('sand', 'red_sand') or (N[y+1, z, x] in ('green_terracotta', 'green_concrete', 'lime_terracotta') and N[y-1, z, x] in ('sand', 'red_sand', 'sandstone')):
                E[(int(x+x0), int(y+y0), int(z+z0))] = (SAND, int(V[y, z, x])); V[y, z, x] = SAND; nsand += 1
        info['묻힌옛테라코타_모래로'] = nsand
        N = np.array(REG.names)[V]; bad = np.isin(N, BADMAT) & near[None]
    gr = np.isin(N, ['green_terracotta', 'green_concrete', 'lime_terracotta']) & near[None]
    u, c = np.unique(N[bad], return_counts=True)
    info.update(갈색흰색칸=int(bad.sum()), 갈색흰색=dict(zip(u.tolist(), c.tolist())), 초록계열칸=int(gr.sum()))
    REP.append(info); print(info)
out = dict(조형=len(REP), 갈색흰색칸합=sum(r['갈색흰색칸'] for r in REP), 목록=REP)
if not AFTER:
    keys = list(E)
    e = np.array([(k[0], k[1], k[2], E[k][0]) for k in keys], np.int32).reshape(-1, 4); old = np.array([E[k][1] for k in keys], np.int32)
    np.savez_compressed(ED/'06-9_편집_선인장.npz', e=e, old=old, tag=np.zeros(len(e), np.uint8), keys=np.array(REG.keys, dtype=object), box=np.array([4000, 2600, 5920, 4120, 0, 0]))
    out['편집칸'] = int(len(e)); out['리전'] = sorted({f'r.{x//512}.{z//512}' for (x, y, z) in keys})
(QA/('06-9_선인장_후.json' if AFTER else '06-9_선인장_설계.json')).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print({k: v for k, v in out.items() if k != '목록'})
