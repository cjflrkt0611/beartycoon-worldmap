"""07-0A 읽기만: 후보 안별 상세 수치 + 맵 위 그림(높이 음영 + 건물 윤곽 + 메울/깎을 칸) + 300블록 실루엣.
출력 QA/07-0A_후보평가.json, Preview/07-0A_후보_<안>_평면.png, Preview/07-0A_후보_<안>_실루엣.png
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from b70_place import *
from b70_map import load, base_map, rect
from b70_render import raycast, label, font, color
from b70_save import short, cat

MAGIC_SITE = (1751, 1850, 4372, 4471)
STONE_BRIDGE = (1882, 1949, 4424, 4436)
WIND_SITES = {'사원': ((5039, 1749), 96), '광장': ((5039, 1864), 64), '서쪽 주거': ((4919, 1784), 40), '동쪽 주거': ((5154, 1809), 40),
              'W 위성': ((4489, 1944), 48), 'SE 위성': ((5429, 2129), 48)}
C_BRIDGE = (4687, 4725, 1932, 1938)

def wind_dy(S, M, k, cxs, czs, cx, cz):
    P = np.load(WS/'Editing/07-0A_바람_부분.npz'); labr = P['labr']; s = np.bincount(labr.ravel()); s[0] = 0; isl = labr == np.argmax(s)
    mx, mz, sx, sz = place_cols(S, k, cxs, czs, cx, cz); c = isl[sz, sx]
    g = float(np.median(M['ground'][mz[c]-M['Z0'], mx[c]-M['X0']])); return int(min(120, round(g-129))), isl

CANDS = [
    # 이름, 대상, k(시계 90° 횟수), 맵 중심, dy(None=자동), 설명
    ('M1', '마술학원', 1, (1783, 4440), 1, '확정 부지 언덕(늪 중앙), 시계 90° — 수도교 광장 쪽 정문이 북(쌍둥이산 길), 북쪽 고리길이 동(석교)'),
    ('M1L', '마술학원', 1, (1783, 4440), -10, 'M1과 같은 자리·방향, 받침을 11칸 낮춤(바위 밑동이 늪 물가 Y70에서 바로 솟음)'),
    ('M2', '마술학원', 2, (1960, 4000), 1, '늪 북쪽 끝(쌍둥이산 남쪽 기슭), 180°'),
    ('M3', '마술학원', 3, (2200, 4720), 1, '늪 남동쪽 숲가, 반시계 90°'),
    ('W1', '바람', 0, (5039, 1749), None, '중앙 고원 사원 부지 중심, 회전 없음 — 남쪽 쌍정자 길이 광장(남) 쪽'),
    ('W1B', '바람', 2, (5080, 1710), None, '중앙 고원 북쪽(사원 부지 북동 40칸), 180° — 지형 맞춤 최적'),
    ('W2', '바람', 3, (5400, 1450), None, 'NE 고원, 반시계 90°'),
]

def draw_outline(dr, mx, mz, x0, z0, sc, col):
    H = mz.max()-mz.min()+3; W = mx.max()-mx.min()+3
    m = np.zeros((H, W), bool); m[mz-mz.min()+1, mx-mx.min()+1] = True
    e = m & ~ndi.binary_erosion(m)
    for z, x in zip(*np.nonzero(e)):
        X = x+mx.min()-1-x0; Z = z+mz.min()-1-z0
        dr.rectangle([X*sc, Z*sc, X*sc+sc-1, Z*sc+sc-1], fill=col)

def compose(M, S, k, cxs, czs, cx, cz, dy, R=330, ylo=None):
    """지형(높이 열) + 건물 칸을 합친 3D 배열(그림용)."""
    X0, Z0 = M['X0'], M['Z0']; H, W = M['ground'].shape
    xa, xb = max(cx-R, X0), min(cx+R, X0+W-1); za, zb = max(cz-R, Z0), min(cz+R, Z0+H-1)
    g = M['ground'][za-Z0:zb-Z0+1, xa-X0:xb-X0+1].astype(np.int32); fl = M['fluid'][za-Z0:zb-Z0+1, xa-X0:xb-X0+1].astype(np.int32)
    tp = M['top'][za-Z0:zb-Z0+1, xa-X0:xb-X0+1].astype(np.int32); lg = M['logc'][za-Z0:zb-Z0+1, xa-X0:xb-X0+1] > 0
    sf = M['surf'][za-Z0:zb-Z0+1, xa-X0:xb-X0+1]; art = M['artc'][za-Z0:zb-Z0+1, xa-X0:xb-X0+1] > 0
    Y0 = int(np.percentile(g, 1))-15 if ylo is None else ylo; Y1 = 319
    keys = ['minecraft:air', 'minecraft:water', 'minecraft:oak_leaves', 'minecraft:stone', 'minecraft:dirt_path']+list(M['keys'])
    vol = np.zeros((Y1-Y0+1, zb-za+1, xb-xa+1), np.int16)
    yy = np.arange(Y1-Y0+1)[:, None, None]+Y0
    vol[(yy <= g[None]) & (yy >= g[None]-6)] = 3
    top_id = (sf+5).astype(np.int16)
    vol[yy == g[None]] = np.broadcast_to(top_id[None], vol.shape)[yy == g[None]]
    vol[(yy > g[None]) & (yy <= fl[None])] = 1
    vol[(yy > g[None]+2) & (yy <= tp[None]) & lg[None]] = 2
    vol[(yy == g[None]+1) & art[None] & ~lg[None]] = 4
    # 건물
    m = S['mask']; ys, zz, xx = np.nonzero(m); ids = S['vol'][m]
    dx = xx+S['X0']-cxs; dz = zz+S['Z0']-czs; rx, rz = rot_xz(dx, dz, k)
    wx = rx+cx-xa; wz = rz+cz-za; wy = ys+S['Y0']+dy-Y0
    ok = (wx >= 0) & (wx < vol.shape[2]) & (wz >= 0) & (wz < vol.shape[1]) & (wy >= 0) & (wy < vol.shape[0])
    off = len(keys); keys = keys+list(S['keys'])
    vol[wy[ok], wz[ok], wx[ok]] = ids[ok]+off
    # 밑면 아래 메울 칸은 흙색으로(지형 맞춤 후 모습 근사)
    return vol, keys, (xa, Y0, za)

def main(only=None):
    out = {}
    Ms = {'마술학원': load('늪'), '바람': load('바람')}
    Ss = {'마술학원': set_magic('A'), '바람': set_wind(False)}
    centers = {}
    for t, S in Ss.items():
        if t == '마술학원':
            zz, xx = np.nonzero(S['fp'])
        else:
            P = np.load(WS/'Editing/07-0A_바람_부분.npz'); labr = P['labr']; s = np.bincount(labr.ravel()); s[0] = 0
            zz, xx = np.nonzero(labr == np.argmax(s))
        centers[t] = (int(round(xx.mean()))+S['X0'], int(round(zz.mean()))+S['Z0'])
    for nm, t, k, (cx, cz), dy, desc in CANDS:
        if only and nm not in only: continue
        S, M = Ss[t], Ms[t]; cxs, czs = centers[t]
        if dy is None: dy, _ = wind_dy(S, M, k, cxs, czs, cx, cz)
        r = evaluate(S, M, k, cxs, czs, cx, cz, dy)
        mx, mz = r['mx'], r['mz']
        rec = dict(설명=desc, 대상=t, 회전_시계90횟수=k, 세이브중심=[cxs, czs], 맵중심=[cx, cz], dy=dy,
                   덮는상자=dict(X=r['bbox'][:2], Z=r['bbox'][2:], Y=[int(S['Y0']+np.nonzero(S['mask'].any((1, 2)))[0].min()+dy), int(S['Y0']+np.nonzero(S['mask'].any((1, 2)))[0].max()+dy)]),
                   발자국열=r['cols'], 메울칸=r['fill'], 메울열=r['fill_cols'], 메울최대깊이=r['gap_max'], 깎을칸=r['cut'], 깎을열=r['cut_cols'], 깎을최대=r['cut_max'],
                   물열=r['water_cols'], 길다리인공열=r['art_cols'], 나무열=r['tree_cols'], 나무수_발자국=count_trees(M, mx, mz), 나무수_둘레8=count_trees(M, mx, mz, 8))
        base_med = int(np.median(r['b']))-1
        rec['둘레24칸'] = ring_stats(M, mx, mz, base_med, 24); rec['밑면Y_중앙값'] = base_med
        if t == '마술학원':
            a, b, c_, d_ = MAGIC_SITE
            rec['부지넘침'] = dict(서=int(a-mx.min()), 동=int(mx.max()-b), 북=int(c_-mz.min()), 남=int(mz.max()-d_))
            inside = (mx >= a) & (mx <= b) & (mz >= c_) & (mz <= d_)
            rec['부지100x100덮음'] = int(inside.sum())
            a, b, c_, d_ = STONE_BRIDGE
            rec['석교겹침열'] = int(((mx >= a) & (mx <= b) & (mz >= c_) & (mz <= d_)).sum())
            dd = np.hypot(np.clip(mx, a, b)-mx, np.clip(mz, c_, d_)-mz); rec['석교서끝까지_최소거리'] = float(dd.min())
        else:
            sites = {}
            for sn, ((sx_, sz_), s) in WIND_SITES.items():
                a, b, c_, d_ = sx_-s//2, sx_+s//2-1, sz_-s//2, sz_+s//2-1
                ov = int(((mx >= a) & (mx <= b) & (mz >= c_) & (mz <= d_)).sum())
                dd = float(np.hypot(np.clip(mx, a, b)-mx, np.clip(mz, c_, d_)-mz).min())
                sites[sn] = dict(겹침열=ov, 최소거리=round(dd, 1))
            rec['정상부지'] = sites
            a, b, c_, d_ = C_BRIDGE
            rec['C다리_최소거리'] = round(float(np.hypot(np.clip(mx, a, b)-mx, np.clip(mz, c_, d_)-mz).min()), 1)
            # 다리(인공 윗면이 지면보다 8칸↑) 머리까지 거리, 고원 흙길 열 겹침
            art = M['artc'] > 0; br = art & (M['arttop'] > M['ground']+8)
            path = art & ~br
            fpm = np.zeros(M['ground'].shape, bool); fpm[mz-M['Z0'], mx-M['X0']] = True
            rec['고원흙길_겹침열'] = int((path & fpm).sum())
            bz, bx = np.nonzero(br); bx = bx+M['X0']; bz = bz+M['Z0']
            from scipy.spatial import cKDTree
            tr = cKDTree(np.c_[mx, mz]); dist, _ = tr.query(np.c_[bx, bz]); rec['다리칸까지_최소거리'] = round(float(dist.min()), 1)
            # 고원 윗면 넓이(지면 200↑ 연결 성분 중 중심이 속한 것)
            hi = M['ground'] >= 200; lb, n = ndi.label(hi); li = lb[cz-M['Z0'], cx-M['X0']]
            rec['그고원_윗면넓이'] = int((lb == li).sum()) if li else 0
            rec['고원밖_발자국열'] = int((fpm & (lb != li)).sum()) if li else None
        out[nm] = rec
        print(nm, {k_: v for k_, v in rec.items() if k_ not in ('설명',)})
        # ---- 평면 그림 ----
        pad = 140
        x0, x1 = max(int(mx.min())-pad, M['X0']), min(int(mx.max())+pad, M['X0']+M['ground'].shape[1]-1)
        z0, z1 = max(int(mz.min())-pad, M['Z0']), min(int(mz.max())+pad, M['Z0']+M['ground'].shape[0]-1)
        sc = 2
        im, dr = base_map(M, x0, x1, z0, z1, sc, grid=50)
        # 메울 칸(파랑 계열 진하기)·깎을 칸(빨강)
        for X, Z, gp, ct in zip(mx, mz, r['gap_a'], r['cut_a']):
            if gp > 0 or ct > 0:
                c = (60, 60, min(255, 120+gp*10)) if gp > 0 else (min(255, 150+ct*20), 40, 40)
                dr.rectangle([(X-x0)*sc, (Z-z0)*sc, (X-x0)*sc+sc-1, (Z-z0)*sc+sc-1], fill=c)
        # 건물 실제 칸 윤곽(인공 블록 열)
        draw_outline(dr, mx, mz, x0, z0, sc, (255, 0, 255))
        if t == '마술학원':
            rect(dr, x0, z0, *MAGIC_SITE, sc, (255, 255, 255), 2); rect(dr, x0, z0, *STONE_BRIDGE, sc, (0, 255, 255), 2)
        else:
            for sn, ((sx_, sz_), s) in WIND_SITES.items():
                rect(dr, x0, z0, sx_-s//2, sx_+s//2-1, sz_-s//2, sz_+s//2-1, sc, (255, 255, 255), 2)
            rect(dr, x0, z0, *C_BRIDGE, sc, (0, 255, 255), 2)
        label(im, f'{nm} {desc}', (6, 18), 15)
        label(im, f'분홍=건물 발자국 윤곽, 파랑=메울 칸(진할수록 깊음), 빨강=깎을 칸, 흰 상자=부지, 하늘=석교/C다리, 주황=길·다리', (6, im.height-24), 14)
        im.save(WS/f'Preview/07-0A_후보_{nm}_평면.png')
    fp_ = WS/'QA/07-0A_후보평가.json'
    if only and fp_.exists():
        old = json.loads(fp_.read_text(encoding='utf8')); old.update(out); out = old
    (WS/'QA/07-0A_후보평가.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    return out, Ss, Ms, centers

def silhouettes(names, Ss, Ms, centers, out):
    for nm, t, k, (cx, cz), dy, desc in CANDS:
        if nm not in names: continue
        S, M = Ss[t], Ms[t]; cxs, czs = centers[t]; dy = out[nm]['dy']
        vol, keys, org = compose(M, S, k, cxs, czs, cx, cz, dy)
        ims = []
        bx = out[nm]['덮는상자']; ymid = (bx['Y'][0]+bx['Y'][1])//2
        for ang in (0, 1):
            # 300블록 떨어진 두 방향(남서·남동 또는 지정)
            yaw = [225, 135][ang] if t == '마술학원' else [200, 120][ang]
            th = np.radians(yaw); dx, dz = -np.sin(th), np.cos(th)   # 보는 방향
            camx, camz = cx-dx*300, cz-dz*300
            # 카메라에서 건물까지 앞 250칸 지면 최고 + 12 (지형에 가리지 않게)
            ts = np.arange(0, 250, 2); lx = np.clip((camx+dx*ts).astype(int)-M['X0'], 0, M['ground'].shape[1]-1); lz = np.clip((camz+dz*ts).astype(int)-M['Z0'], 0, M['ground'].shape[0]-1)
            gi = int(M['ground'][lz, lx].max())
            camy = max(gi+12, ymid-40)
            pitch = float(np.degrees(np.arctan2(camy-ymid, 300)))
            im, _ = raycast(vol, keys, (camx, camy, camz), yaw, pitch, 800, 450, 72, 800, 0.5, org)
            label(im, f'{nm} 300블록 거리 /tp @s {camx:.0f} {camy} {camz:.0f} {yaw} {pitch:.0f}', (6, 4), 15)
            ims.append(im)
        c = Image.new('RGB', (800, 906), (0, 0, 0)); c.paste(ims[0], (0, 0)); c.paste(ims[1], (0, 456))
        c.save(WS/f'Preview/07-0A_후보_{nm}_실루엣.png'); print('실루엣', nm)

if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    out, Ss, Ms, centers = main(only)
    silhouettes(only or [c[0] for c in CANDS], Ss, Ms, centers, out)
