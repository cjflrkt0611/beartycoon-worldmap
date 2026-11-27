import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import Image, ImageDraw, ImageFont
FN = lambda s: ImageFont.truetype('malgun.ttf', s)
def top_img(G, GN, F, LV, lut, x0, z0, scale=1, ticks=64, title=None, marks=()):
    rgb = topcolor_l(G, GN, F, LV, lut)
    im = Image.fromarray(rgb)
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.NEAREST)
    d = ImageDraw.Draw(im); fn = FN(12)
    H, W = G.shape
    for v in range(((x0+ticks-1)//ticks)*ticks, x0+W, ticks):
        X = (v-x0)*scale; d.line([(X, 0), (X, 6)], fill=(255, 255, 0)); d.text((X+2, 0), str(v), fill=(255, 255, 0), font=fn)
    for v in range(((z0+ticks-1)//ticks)*ticks, z0+H, ticks):
        Z = (v-z0)*scale; d.line([(0, Z), (6, Z)], fill=(255, 255, 0)); d.text((2, Z+2), str(v), fill=(255, 255, 0), font=fn)
    for (mx, mz, lab) in marks:
        X, Z = (mx-x0)*scale, (mz-z0)*scale; d.ellipse([X-5, Z-5, X+5, Z+5], outline=(255, 0, 0), width=2); d.text((X+7, Z-7), lab, fill=(255, 40, 40), font=FN(14))
    if title: d.rectangle([0, im.height-22, im.width, im.height], fill=(0, 0, 0)); d.text((4, im.height-20), title, fill=(255, 255, 255), font=FN(14))
    return im
def topcolor_l(gr, gname, fluid, lava, lut):
    g = gname.copy(); g[g < 0] = len(lut)-1
    rgb = lut[g].astype(np.float32)
    s = shade(gr)[..., None]
    rgb = rgb*(0.45+0.75*s)
    w = (fluid > gr)
    wc = np.where(lava[..., None], np.array([230, 100, 20], np.float32), np.array([50, 90, 200], np.float32))
    rgb = np.where(w[..., None], wc, rgb)
    return np.clip(rgb, 0, 255).astype(np.uint8)
def eye(G, GN, F, lut, x0, z0, cam, yaw, pitch=-8, W=900, H=420, fov=75, maxd=600):
    """높이 지도 광선 투사(나무·건물 위 덮개 없음). cam=(x,y,z) 월드, yaw 0=남(+z) 90=서(-x) (마인크래프트)."""
    Hm, Wm = G.shape
    yawr = np.radians(yaw); pr = np.radians(pitch)
    fwd = np.array([-np.sin(yawr)*np.cos(pr), np.sin(pr), np.cos(yawr)*np.cos(pr)])
    right = np.array([-np.cos(yawr), 0, -np.sin(yawr)]); up = np.cross(right, fwd)
    f = (W/2)/np.tan(np.radians(fov/2))
    u = (np.arange(W)-W/2+.5)/f; v = -(np.arange(H)-H/2+.5)/f
    D = fwd[None, None]+u[None, :, None]*right[None, None]+v[:, None, None]*up[None, None]
    D /= np.linalg.norm(D, axis=2, keepdims=True); D = D.reshape(-1, 3)
    n = len(D); col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool)
    Gt = np.maximum(G, F).astype(np.float32); wet = F > G
    lc = lut[np.where(GN < 0, len(lut)-1, GN)].astype(np.float32)
    lc[wet] = (50, 90, 200)
    sh = shade(G.astype(np.float32))
    t = 1.0
    while t < maxd and not done.all():
        idx = np.nonzero(~done)[0]
        P = np.array(cam)[None]+D[idx]*t
        xi = np.floor(P[:, 0]).astype(int)-x0; zi = np.floor(P[:, 2]).astype(int)-z0
        ok = (xi >= 0) & (xi < Wm) & (zi >= 0) & (zi < Hm)
        hit = np.zeros(len(idx), bool)
        hit[ok] = P[ok, 1] <= Gt[zi[ok], xi[ok]]+1
        if hit.any():
            hi = idx[hit]; zz, xx = zi[hit], xi[hit]
            c = lc[zz, xx]*(0.5+0.65*sh[zz, xx])[:, None]
            # 옆면 어둡게: 맞은 높이가 칸 윗면보다 1 이상 아래면 옆면
            side = P[hit, 1] < Gt[zz, xx]+0.6
            c[side] *= 0.72
            fog = min(1, (t/maxd))**1.3
            col[hi] = c*(1-fog)+np.array([200, 214, 230])*fog; done[hi] = True
        t += 0.4 if t < 80 else (0.9 if t < 250 else 1.8)
    img = col.reshape(H, W, 3); m = ~done.reshape(H, W)
    sk = np.linspace(0, 1, H)[:, None, None]; skc = np.array([120, 170, 230])*(1-sk)+np.array([210, 225, 240])*sk
    img[m] = np.broadcast_to(skc, (H, W, 3))[m]
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))
