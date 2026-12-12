# 위에서 본 그림 + 눈높이(광선 걷기, 블록 정확) 그림
from walk import *
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(E16/'나무섬흙')); import vox
vox.BASE.update({'lava': (1, .45, .05), 'magma_block': (.75, .28, .08), 'obsidian': (.10, .07, .16), 'amethyst_block': (.55, .40, .75), 'amethyst_cluster': (.70, .55, .9), 'iron_bars': (.7, .7, .72), 'polished_basalt': (.36, .36, .38),
 'acacia_leaves': (.45, .55, .18), 'jungle_leaves': (.22, .52, .12), 'flowering_azalea_leaves': (.60, .50, .45), 'acacia_wood': (.45, .40, .36), 'acacia_log': (.45, .40, .36), 'moss_carpet': (.35, .47, .2), 'mossy_cobblestone_slab': (.40, .48, .36), 'leaf_litter': (.55, .38, .2), 'snow': (.95, .96, .98), 'jungle_wood': (.36, .28, .12), 'bush': (.36, .56, .25)})
FT = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
def cols(): return np.array([vox.color_of(n) for n in N])
def skip0(): return lut(lambda n: n in ('air', 'cave_air', 'void_air'))
def top(V, drop=None, ylo=None):    # 위에서 본 색(높이 음영). drop: 무시할 블록
    s = skip0()[V]; 
    if drop is not None: s = s | drop[V]
    h = V.shape[0]-1-np.argmax(~s[::-1], 0); zz, xx = np.indices(h.shape); C = cols()[V[h, zz, xx]]
    gz, gx = np.gradient(h.astype(float)); C = np.clip(C*np.clip(1-(gx+gz)*.07, .55, 1.35)[..., None], 0, 1); return (C*255).astype(np.uint8), h
def eye(V, org, cam, yaw, pitch, W=640, Hh=400, fov=75, far=260, light=None, ylo=-64):
    # 마인크래프트 방향. V[y+64-?]: V 첫 축은 y-ylo
    a, p = np.radians(yaw), np.radians(pitch); f = np.array([-np.sin(a)*np.cos(p), -np.sin(p), np.cos(a)*np.cos(p)]); r = np.array([-np.cos(a), 0, -np.sin(a)]); u = np.cross(r, f)
    k = np.tan(np.radians(fov/2)); U_, V_ = np.meshgrid(np.linspace(-k*W/Hh, k*W/Hh, W), np.linspace(k, -k, Hh)); D = f+U_[..., None]*r+V_[..., None]*u; D /= np.linalg.norm(D, axis=-1, keepdims=True); D = D.reshape(-1, 3); D[np.abs(D) < 1e-9] = 1e-9
    P = np.array([cam[0]-org[0], cam[1]-ylo, cam[2]-org[1]], float); I = np.tile(np.floor(P).astype(int), (len(D), 1)); S = np.sign(D).astype(int); dt = np.abs(1/D); T = np.where(D > 0, (np.floor(P)+1-P)*dt, (P-np.floor(P))*dt)
    air = lut(lambda n: n in ('air', 'cave_air', 'void_air') or (n in PLANT and n not in ('bush',)) or n.endswith('carpet')); C = cols(); sky = np.array([.70, .82, .95]) if light is None else np.array([.02, .02, .02])
    out = np.tile(sky, (len(D), 1)); act = np.arange(len(D)); sh = np.array([.82, 1., .68]); noise = np.random.default_rng(1).uniform(.92, 1.06, (32, 32, 32))
    for _ in range(int(far*1.9)):
        if not len(act): break
        ax = np.argmin(T[act], 1); t = T[act, ax]; I[act, ax] += S[act, ax]; T[act, ax] += dt[act, ax]; ii = I[act]
        ok = (t < far) & (ii[:, 0] >= 0) & (ii[:, 0] < V.shape[2]) & (ii[:, 2] >= 0) & (ii[:, 2] < V.shape[1]) & (ii[:, 1] >= 0) & (ii[:, 1] < V.shape[0]); act, ax, t, ii = act[ok], ax[ok], t[ok], ii[ok]
        b = V[ii[:, 1], ii[:, 2], ii[:, 0]]; hit = ~air[b]
        if hit.any():
            q = act[hit]; c = C[b[hit]]*sh[ax[hit]][:, None]*noise[ii[hit, 0] % 32, ii[hit, 1] % 32, ii[hit, 2] % 32][:, None]
            c = np.where(((ax[hit] == 1) & (S[q, 1] > 0))[:, None], c*.6, c)
            if light is not None:
                jj = ii[hit].copy(); jj[np.arange(len(q)), ax[hit]] -= S[q, ax[hit]]; lv = light[jj[:, 1], jj[:, 2], jj[:, 0]]; em = np.isin(b[hit], [i for i, n in enumerate(N) if n in ('lava', 'magma_block')]); c = np.where(em[:, None], C[b[hit]], c*(.28+.72*(lv/15.)**1.2)[:, None])
            g = np.clip(t[hit]/far, 0, 1)[:, None]**1.5*(.6 if light is None else .2); out[q] = c*(1-g)+sky*g; act = act[~hit]
    return Image.fromarray((np.clip(out.reshape(Hh, W, 3), 0, 1)*255).astype(np.uint8))
def label(im, s): d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 20], fill=(0, 0, 0)); d.text((4, 1), s, fill=(255, 255, 255), font=FT(13)); return im
def grid(ims, nc, gap=6):
    w, h = max(i.width for i in ims), max(i.height for i in ims); R = -(-len(ims)//nc); o = Image.new('RGB', (nc*w+(nc-1)*gap, R*h+(R-1)*gap), (40, 40, 40))
    for i, m in enumerate(ims): o.paste(m, (i % nc*(w+gap), i//nc*(h+gap)))
    return o
