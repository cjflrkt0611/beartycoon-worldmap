# 16-0 섬과높이 공통: 판독 자료 읽기, 섬 마스크 꺼내기, 회전·평행이동 변환(바이옴 4칸 맞춤), 배치 평가.
import json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
_D = None
def data():
    global _D
    if _D is None:
        D = np.load(HERE/'판독_전체.npz'); _D = {k: D[k] for k in D.files}
        _D['X0'], _D['Z0'] = int(D['box'][0]), int(D['box'][1])
    return _D
def isl_masks():
    S = np.load(HERE/'섬마스크.npz'); ox, oz = [int(v) for v in S['origin']]
    out = {}
    for k in S.files:
        if k == 'origin': continue
        m = S[k]; zz, xx = np.nonzero(m)
        x0, z0 = xx.min(), zz.min()
        out[k] = dict(mask=m[z0:zz.max()+1, x0:xx.max()+1].copy(), x0=int(x0+ox), z0=int(z0+oz))
    return out
ISL_NAMES = ['버려진', '아칼라', '포니', '멜레멜레', '부유기지']
# ---------- 변환: 세계 (x,z) → (x',z'). k = 시계 방향 90° 횟수(위에서 볼 때, 북→동→남→서)
# k=0: x'=x+tx, z'=z+tz / k=1: x'=-z+tx, z'=x+tz / k=2: x'=-x+tx, z'=-z+tz / k=3: x'=z+tx, z'=-x+tz
ALIGN = {0: (0, 0), 1: (3, 0), 2: (3, 3), 3: (0, 3)}   # 바이옴 4×4 칸이 칸으로 옮겨지게 하는 tx, tz 의 4 나머지
def fwd(k, tx, tz, x, z):
    x = np.asarray(x); z = np.asarray(z)
    if k == 0: return x+tx, z+tz
    if k == 1: return -z+tx, x+tz
    if k == 2: return -x+tx, -z+tz
    return z+tx, -x+tz
def inv(k, tx, tz, x2, z2):
    x2 = np.asarray(x2); z2 = np.asarray(z2)
    if k == 0: return x2-tx, z2-tz
    if k == 1: return z2-tz, -(x2-tx)
    if k == 2: return -(x2-tx), -(z2-tz)
    return -(z2-tz), x2-tx
def solve_t(k, cx, cz, dx, dz):
    """섬 중심 (cx,cz)이 (cx+dx, cz+dz)로 가도록 tx,tz 를 구하고 4칸 맞춤으로 반올림"""
    ax, az = ALIGN[k]
    if k == 0: tx, tz = dx, dz
    elif k == 1: tx, tz = cx+dx+cz, cz+dz-cx
    elif k == 2: tx, tz = 2*cx+dx, 2*cz+dz
    else: tx, tz = cx+dx-cz, cz+dz+cx
    def snap(v, a): return int(round((v-a)/4.0))*4+a
    return snap(tx, ax), snap(tz, az)
def placed_mask(isl, k, tx, tz):
    """섬 마스크를 변환한 결과(세계 좌표 원점 x0,z0 과 마스크)"""
    m = isl['mask']; zz, xx = np.nonzero(m)
    X, Z = fwd(k, tx, tz, xx+isl['x0'], zz+isl['z0'])
    x0, z0 = int(X.min()), int(Z.min())
    out = np.zeros((int(Z.max())-z0+1, int(X.max())-x0+1), bool); out[Z-z0, X-x0] = True
    return out, x0, z0
def center(isl):
    zz, xx = np.nonzero(isl['mask']); return float(xx.mean()+isl['x0']), float(zz.mean()+isl['z0'])
ROT_KO = {0: '그대로', 1: '시계 90°', 2: '180°', 3: '반시계 90°'}
