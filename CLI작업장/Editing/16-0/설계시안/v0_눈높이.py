"""16-0 설계시안: 판독 높이 지도 + 덧붙일 블록(복셀)을 눈높이 원근으로 그리는 간단한 그리개(읽기만, 그림용).
면을 모아 먼 것부터 칠한다(화가 방식). 방향: 동=0, 남=90(도). 게임 F3 yaw = 방향-90."""
import math
import numpy as np
from PIL import Image, ImageDraw

SKY = np.array([200, 218, 240], float)

def render(H, RGB, WT, origin, cam, yaw, pitch=-4.0, VOX=None, size=(1100, 620), fov=78, R=280, fog=420):
    """H[z,x] 맨 위 고체 블록 y, RGB[z,x] 윗면 색, WT[z,x] 물 맨 위 y(없으면 -999), origin=(X0,Z0) 배열 [0,0]의 세계 좌표.
    cam=(x,y,z) 눈 위치(세계), VOX={(x,y,z):(r,g,b)} 덧붙일 블록(세계 좌표)."""
    X0, Z0 = origin; W_, H_ = size
    cx, cy, cz = cam
    yr, pr = math.radians(yaw), math.radians(pitch)
    f = np.array([math.cos(yr)*math.cos(pr), math.sin(pr), math.sin(yr)*math.cos(pr)])
    r = np.array([-math.sin(yr), 0.0, math.cos(yr)])            # 오른쪽(x 동, z 남 기준)
    u = np.cross(r, f); u /= np.linalg.norm(u)
    foc = (W_/2)/math.tan(math.radians(fov/2))
    quads = []; cols = []
    # ---------- 땅·물 기둥
    i0 = max(0, int(cz-R-Z0)); i1 = min(H.shape[0], int(cz+R-Z0)); j0 = max(0, int(cx-R-X0)); j1 = min(H.shape[1], int(cx+R-X0))
    hh = H[i0:i1, j0:j1].astype(float); wt = WT[i0:i1, j0:j1].astype(float); rgb = RGB[i0:i1, j0:j1].astype(float)
    top = np.maximum(hh, wt)+1.0
    zz, xx = np.mgrid[i0:i1, j0:j1]; wx = xx+X0; wz = zz+Z0
    dx = wx+0.5-cx; dz = wz+0.5-cz; dist = np.hypot(dx, dz)
    front = (dx*f[0]+dz*f[2]) > -2
    ang = np.abs(np.degrees(np.arctan2(dx*r[0]+dz*r[2], dx*f[0]+dz*f[2]+1e-9)))
    vis = front & (dist <= R) & (ang < fov/2+12)
    water = wt >= hh
    colr = np.where(water[..., None], np.array([60, 100, 200], float), rgb)
    zi, xi = np.nonzero(vis)
    for a, b in zip(zi, xi):
        x, z, t = wx[a, b], wz[a, b], top[a, b]
        quads.append(((x, t, z), (x+1, t, z), (x+1, t, z+1), (x, t, z+1))); cols.append(colr[a, b]*1.0)
    # 옆면: 이웃이 낮으면
    for (da, db, sh) in ((0, 1, 0.82), (0, -1, 0.82), (1, 0, 0.68), (-1, 0, 0.68)):
        Pd = np.pad(top, 1, constant_values=-1e9); n_, m_ = top.shape
        nb = Pd[1+da:1+da+n_, 1+db:1+db+m_]
        m = vis & (nb < top-0.5) & (nb > -1e8)
        # 카메라 쪽을 보는 면만
        if db == 1: m &= (wx+1 < cx)
        if db == -1: m &= (wx > cx)
        if da == 1: m &= (wz+1 < cz)
        if da == -1: m &= (wz > cz)
        for a, b in zip(*np.nonzero(m)):
            x, z, t, n = wx[a, b], wz[a, b], top[a, b], nb[a, b]
            if db == 1: q = ((x+1, t, z), (x+1, t, z+1), (x+1, n, z+1), (x+1, n, z))
            elif db == -1: q = ((x, t, z), (x, t, z+1), (x, n, z+1), (x, n, z))
            elif da == 1: q = ((x, t, z+1), (x+1, t, z+1), (x+1, n, z+1), (x, n, z+1))
            else: q = ((x, t, z), (x+1, t, z), (x+1, n, z), (x, n, z))
            c = colr[a, b] if water[a, b] else np.array([120, 110, 100], float)*0.5+colr[a, b]*0.5
            quads.append(q); cols.append(c*sh)
    # ---------- 덧붙일 블록
    if VOX:
        S = set(VOX.keys())
        for (x, y, z), c in VOX.items():
            if math.hypot(x+0.5-cx, z+0.5-cz) > R: continue
            c = np.array(c, float)
            if (x, y+1, z) not in S and y+1 > cy-200: quads.append(((x, y+1, z), (x+1, y+1, z), (x+1, y+1, z+1), (x, y+1, z+1))); cols.append(c)
            if (x, y-1, z) not in S and y < cy: quads.append(((x, y, z), (x+1, y, z), (x+1, y, z+1), (x, y, z+1))); cols.append(c*0.5)
            if (x+1, y, z) not in S and x+1 < cx: quads.append(((x+1, y+1, z), (x+1, y+1, z+1), (x+1, y, z+1), (x+1, y, z))); cols.append(c*0.82)
            if (x-1, y, z) not in S and x > cx: quads.append(((x, y+1, z), (x, y+1, z+1), (x, y, z+1), (x, y, z))); cols.append(c*0.82)
            if (x, y, z+1) not in S and z+1 < cz: quads.append(((x, y+1, z+1), (x+1, y+1, z+1), (x+1, y, z+1), (x, y, z+1))); cols.append(c*0.68)
            if (x, y, z-1) not in S and z > cz: quads.append(((x, y+1, z), (x+1, y+1, z), (x+1, y, z), (x, y, z))); cols.append(c*0.68)
    Q = np.array(quads, float); C_ = np.array(cols, float)
    D = Q-np.array([cx, cy, cz])
    zc = D@f; xc = D@r; yc = D@u
    ok = (zc > 0.15).all(1)
    Q, C_, zc, xc, yc = Q[ok], C_[ok], zc[ok], xc[ok], yc[ok]
    sx = W_/2+xc/zc*foc; sy = H_/2-yc/zc*foc
    cen = np.linalg.norm(D[ok].mean(1), axis=1)
    fo = np.clip(cen/fog, 0, 1)[:, None]**1.5
    C_ = C_*(1-fo)+SKY*fo
    order = np.argsort(-cen)
    im = Image.new('RGB', size, tuple(int(v) for v in SKY)); dr = ImageDraw.Draw(im)
    for k in order:
        px = list(zip(sx[k], sy[k]))
        if max(abs(p[0]) for p in px) > 6000 or max(abs(p[1]) for p in px) > 6000: continue
        dr.polygon(px, fill=tuple(int(v) for v in np.clip(C_[k], 0, 255)))
    return im
