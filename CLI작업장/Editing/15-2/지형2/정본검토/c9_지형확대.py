"""15-2 엘프 고리 정본 검토 9 (읽기만): 나무 뺀 지면 음영 확대 전/후 + 계단 줄 세기(같은 높이 경계가 곧게 이어진 길이)."""
import sys, math, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
H = Path(__file__).parent
D = np.load(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\엘프\설계.npz')); G = D['G']; BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = G.shape
C1 = np.load(H/'c1_열.npz'); TA, TB = C1['TA'], C1['TB']; RX0, RZ0 = [int(v) for v in C1['origin']]
GA = G.copy(); GB = G.copy(); ox = RX0-BX0
GA[:, ox:ox+1024] = TA[BZ0-RZ0:BZ0-RZ0+SZ]; GB[:, ox:ox+1024] = TB[BZ0-RZ0:BZ0-RZ0+SZ]
def sh(Hm):
    gx = np.gradient(Hm.astype(float), axis=1); gz = np.gradient(Hm.astype(float), axis=0)
    n = np.dstack([-gx, np.ones_like(gx), -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True); s = np.array([-0.5, 0.75, -0.45]); s /= np.linalg.norm(s)
    v = np.clip((n*s).sum(2), 0, 1); band = (Hm % 2 == 0)*0.06
    return np.clip(v*230+20-band*255, 0, 255).astype(np.uint8)
for nm, (x0, z0, x1, z1) in {'안부318': (1100, 2580, 1300, 2760), '봉우리235': (680, 2520, 900, 2740), '안부110': (780, 3060, 960, 3240), '봉우리290': (980, 2460, 1180, 2640), '봉우리60': (1040, 3020, 1260, 3240)}.items():
    a = sh(GB[z0-BZ0:z1-BZ0, x0-BX0:x1-BX0]); b = sh(GA[z0-BZ0:z1-BZ0, x0-BX0:x1-BX0]); s = 3
    A, B = Image.fromarray(a).resize((a.shape[1]*s, a.shape[0]*s), Image.NEAREST), Image.fromarray(b).resize((b.shape[1]*s, b.shape[0]*s), Image.NEAREST)
    out = Image.new('L', (A.width*2+12, A.height), 255); out.paste(A, (0, 0)); out.paste(B, (A.width+12, 0)); out.save(H/f'확대_지면_{nm}.png')
# 계단 줄: 바뀐 곳에서 1칸 높이 경계(등고선)가 곧은 줄(8방향 중 한 방향으로 24칸 이상 곧게)인 길이
def straight_contours(Hm, zone, L=24):
    n = 0
    for ax in (0, 1):
        e = (np.diff(Hm, axis=ax) != 0)
        e = e & (zone[1:] if ax == 0 else zone[:, 1:])
        st = np.zeros((3, 3), int); 
        if ax == 0: st[1, :] = 1
        else: st[:, 1] = 1
        lab, k = nd.label(e, st)
        if k: sz = np.bincount(lab.ravel())[1:]; n += int(sz[sz >= L].sum())
    return n
CH = GA != GB
print(json.dumps(dict(곧은등고선24_전=straight_contours(GB, CH), 곧은등고선24_후=straight_contours(GA, CH), 바뀐열=int(CH.sum())), ensure_ascii=False))
