"""05-0A2 그림: (1) 위에서 본 세 상태(05-0A 전 / 05-0A / 05-0A2), 수관 걷음, 지표 식물 색 표시  (2) 눈높이 세 상태 나란히(같은 자리·방향).
눈높이는 05-0A_눈높이.py 의 판독 열 광선 투사를 복사해 식물 그리는 거리를 80블록으로 늘림(근사 그림, 실제 게임 화면 아님).
출력: Preview/05-0A2_위_<구역>.png, Preview/05-0A2_눈높이_<이름>.png, QA/05-0A2_그림좌표.json. 실행: python -I Source/05-0A2_그림.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from b50_공통 import *
from b50_그림 import MATC, PLANTC, FLOWERC, grass_tint, label, render
def foliage(bn):
    b = BINFO.get(bn, {}); c = b.get('잎색')
    if c: return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
    g_ = grass_tint(bn); return (int(g_[0]*0.75), int(g_[1]*0.85), int(g_[2]*0.7))
def tables(names, bnames):
    base = np.array([MATC.get(n, (152, 94, 67) if 'terracotta' in n else (120, 120, 110)) for n in names], np.float32)
    isg = np.array([n == 'grass_block' for n in names]); leaf = np.array(['leaves' in n for n in names]); spr = np.array(['spruce' in n and 'leaves' in n for n in names])
    log_ = np.array([n.endswith('_log') or n.endswith('_wood') for n in names])
    gt = np.array([grass_tint(b) for b in bnames], np.float32); ft = np.array([foliage(b) for b in bnames], np.float32)
    ph = np.zeros(len(names), np.float32); pc = np.zeros((len(names), 3), np.float32); tint = np.zeros(len(names), bool)
    for i, n in enumerate(names):
        if n in ('short_grass', 'fern', 'bush', 'firefly_bush'): ph[i] = 0.8; tint[i] = True
        elif n in ('tall_grass', 'large_fern'): ph[i] = 1.7; tint[i] = True
        elif n in ('short_dry_grass', 'dead_bush'): ph[i] = 0.7; pc[i] = PLANTC.get(n, (190, 170, 90))
        elif n == 'tall_dry_grass': ph[i] = 1.0; pc[i] = PLANTC[n]
        elif n == 'sweet_berry_bush': ph[i] = 0.9; pc[i] = (120, 40, 50)
        elif n in FLOWERC: ph[i] = 1.6 if n in ('sunflower', 'lilac', 'peony', 'rose_bush') else 0.75; pc[i] = FLOWERC[n]
        elif n in ('wildflowers', 'pink_petals'): ph[i] = 0.15; pc[i] = PLANTC[n]
        elif n == 'leaf_litter': ph[i] = 0.05; pc[i] = PLANTC[n]
        elif n == 'moss_carpet': ph[i] = 0.08; pc[i] = PLANTC[n]
    return base, isg, leaf, spr, log_, gt, ft, ph, pc, tint
def render_eye(S, names, bnames, cam, look, Wd=760, Hd=430, fov=70, maxd=300, pitch=-0.14, pd=80):
    base, isg, leaf, spr, log_, gt, ft, ph, pc, tint = tables(names, bnames)
    G = S['g']; TOP = S['top']; GID = S['gid']; COV = S['cov']; TID = S['tid']; BIO = S['bio']; FL = S['fl']
    cx, cz, cy = cam; dx, dz = look; n_ = np.hypot(dx, dz); dx, dz = dx/n_, dz/n_
    img = np.zeros((Hd, Wd, 3), np.float32); filled = np.zeros((Hd, Wd), bool); acc = np.zeros((Hd, Wd), np.float32)
    def put(mask, val, a=1.0):
        w = (1-acc[mask])*a; img[mask] += w[:, None]*val[mask]; acc[mask] += w
    skyv = np.linspace(0, 1, Hd)[:, None]; skyc = np.array([140, 185, 235])*(1-skyv)+np.array([205, 220, 235])*skyv
    ang = np.radians(np.linspace(-fov/2, fov/2, Wd)); ca, sa = np.cos(ang), np.sin(ang)
    rx = dx*ca - dz*sa; rz = dz*ca + dx*sa
    focal = (Wd/2)/np.tan(np.radians(fov/2)); horizon = Hd/2 - pitch*focal
    rows = np.arange(Hd)[:, None]; FOG = np.array([200, 215, 230], np.float32)
    snowi = names.index('snow') if 'snow' in names else -1
    d = 0.6
    while d < maxd:
        x = np.clip((cx+rx*d).astype(np.int32), 0, 5999); z = np.clip((cz+rz*d).astype(np.int32), 0, 5999)
        g = G[z, x].astype(np.float32); top = TOP[z, x].astype(np.float32)
        gid = GID[z, x].astype(np.int32); cov = COV[z, x].astype(np.int32); tid = TID[z, x].astype(np.int32); bio = BIO[z, x].astype(np.int32)
        wat = FL[z, x] > G[z, x]; dist = d*np.cos(ang)
        def scr(yv): return horizon - (yv-cy)/dist*focal
        fog = min(1.0, d/maxd)**1.3
        if 2.0 <= d < pd:      # 발밑 2블록 안 식물은 그리지 않음(화면 전체를 가림)
            fx = (cx+rx*d) % 1.0; fz = (cz+rz*d) % 1.0
            sub = (np.abs(fx-0.5) < 0.30) & (np.abs(fz-0.5) < 0.30)      # 칸 가운데만(포기마다 떨어져 보이게)
            h = ph[cov]; pm = (h > 0.3) & ~wat & sub
            if pm.any():
                isfl = np.isin(np.array(names, dtype=object)[cov], list(FLOWERC))
                c = np.where(tint[cov][:, None], gt[bio]*np.where(h > 1.0, 0.72, 0.9)[:, None], pc[cov])
                stem = gt[bio]*0.7
                t1 = scr(g+1+h); b1 = scr(g+1); tm = scr(g+1+h*0.55)
                m1 = (rows >= t1[None, :]) & (rows < b1[None, :]) & pm[None, :] & ~filled
                head = (rows < tm[None, :]) | ~isfl[None, :]
                colr = np.where(head[..., None], np.broadcast_to((c*(1-fog)+FOG*fog)[None], (Hd, Wd, 3)), np.broadcast_to((stem*(1-fog)+FOG*fog)[None], (Hd, Wd, 3)))
                put(m1, colr, 0.45); filled |= acc > 0.97          # 식물은 반투명으로 겹침(풀 사이로 뒤가 비침)
        gc = base[gid].copy(); gc[isg[gid]] = gt[bio[isg[gid]]]*0.9+base[gid][isg[gid]]*0.1
        flat = (ph[cov] > 0) & (ph[cov] <= 0.3)
        gc[flat] = gc[flat]*0.35 + pc[cov][flat]*0.65
        gc[cov == snowi] = (240, 245, 250); gc[wat] = (55, 90, 190)
        gtop = np.where(wat, FL[z, x].astype(np.float32)+1, g+1)
        x2 = np.clip(x+1, 0, 5999); z2 = np.clip(z+1, 0, 5999)
        shade = np.clip(1+0.08*(G[z, x2]-g)+0.10*(G[z2, x]-g), 0.6, 1.25); gc = gc*shade[:, None]
        t_s = scr(gtop)
        m = (rows >= t_s[None, :]) & ~filled
        gval = np.broadcast_to((gc*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))
        lf = leaf[tid] & (top > g+1)
        if lf.any():
            fc = ft[bio].copy(); fc[spr[tid]] = (55, 90, 65)
            t2 = scr(top+1); b2 = scr(np.maximum(g+3, top-5))
            m2 = (rows >= t2[None, :]) & (rows < b2[None, :]) & lf[None, :] & ~filled
            tex = 0.85+0.3*((np.arange(Hd)[:, None]*7+np.arange(Wd)[None, :]*13+int(d*2)) % 5 == 0)
            m2 &= ~m
            put(m2, np.broadcast_to((fc*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))*tex[..., None]); filled |= m2
        tr = log_[cov]
        if tr.any():
            t3 = scr(np.maximum(top-4, g+3)); b3 = scr(g+1)
            m3 = (rows >= t3[None, :]) & (rows < b3[None, :]) & tr[None, :] & ~filled
            m3 &= ~m & ~filled
            put(m3, np.broadcast_to((base[cov]*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))); filled |= m3
        put(m & ~filled, gval); filled |= m
        d += 0.25 if d < 20 else (0.5 if d < 60 else (1.0 if d < 150 else 2.0))
    put(~filled, np.broadcast_to(skyc[:, None, :], (Hd, Wd, 3)).astype(np.float32))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
ST = [('05-0A 전', load_read('05-0A_')), ('05-0A', load_read('05-0A_적용후')), ('05-0A2', load_read('05-0A2_적용후'))]
D = json.loads((ED/'05-0A2_지면설계.json').read_text(encoding='utf8'))
out = dict(위=[], 눈높이=[])
# (1) 위에서 본 세 상태(수관 걷음)
for zn, zi in D['구역'].items():
    x, z, s = zi['상자']; M = 24; sl = (slice(z-M, z+s+M), slice(x-M, x+s+M))
    ims = []
    for nm, (S, n_, b_) in ST:
        im = render(S['g'][sl], S['gid'][sl], S['cov'][sl], S['top'][sl], S['tid'][sl], S['fl'][sl], S['bio'][sl], n_, b_, scale=2, canopy=0.0, plants=True)
        label(im, f'{zn} {nm} (수관 걷음)', sz=16); ims.append(im)
    c = Image.new('RGB', (sum(i.width for i in ims)+12, ims[0].height), (0, 0, 0)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+6
    fn = f'05-0A2_위_{zn}.png'; c.save(PV/fn); out['위'].append(fn)
# (2) 눈높이: 구역마다 2자리 이상 + 새 꽃밭 2곳
pt = {zn: v['꽃밭']['목록'] for zn, v in D['수치'].items()}
fl1 = max(pt['①평지초원'], key=lambda p: p['지름']); fl2 = max(pt['②숲가장자리'], key=lambda p: p['지름'])
VIEWS = [('①반원흙자리', 1850, 2710, 1, -0.5), ('①열린초지', 1700+150, 2540+200, -1, -0.8),
         ('②빈터', 960, 2240, 1, 0.1), ('②숲안', 1100, 2250, -0.3, 1),
         ('③눈비경계', 4040, 1580, 0, 1), ('③높은곳', 4001, 1709, -0.6, -1),
         ('④사바나', 5050, 2620, -1, 0.5), ('④외벽앞', 4960, 2640, 1, 0.4),
         ('꽃밭①', fl1['x']-28, fl1['z']-10, 1, 0.35), ('꽃밭②', fl2['x']-24, fl2['z']+12, 1, -0.5)]
B = ST[2][1][0]
for nm, x, z, dx, dz in VIEWS:
    cy = float(B['g'][z, x]) + 2.6
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    ims = []
    for snm, (S, n_, b_) in ST:
        im = render_eye(S, n_, b_, (x+0.5, z+0.5, cy), (dx, dz)); label(im, f'{nm}  {snm}', sz=17); ims.append(im)
    label(ims[2], f'/tp @s {x} {int(B["g"][z, x])+1} {z} {yaw:.0f} 10', xy=(6, 400), sz=15)
    c = Image.new('RGB', (sum(i.width for i in ims)+12, ims[0].height), (0, 0, 0)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+6
    fn = f'05-0A2_눈높이_{nm}.png'; c.save(PV/fn)
    out['눈높이'].append(dict(그림=fn, 이름=nm, x=x, y=int(B['g'][z, x])+1, z=z, yaw=round(float(yaw))))
(QA/'05-0A2_그림좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', len(out['위']), len(out['눈높이']))
