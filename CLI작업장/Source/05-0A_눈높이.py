"""05-0A 플레이어 눈높이 전후 그림(판독 열 기반 광선 투사, 03-2B1보정_그림 render_eye 를 넓힘): 지표 식물을 작은 세로 획으로 그린다.
풀·잎 색은 바이옴 풀색·잎색(26.2 바이옴 json, 없으면 기온·습도 근사)으로.
시험 구역마다 1–2지점, 위 = 전, 아래 = 후. 출력: Preview/05-0A_눈높이_*.png, QA/05-0A_눈높이좌표.json
실행: python -I Source/05-0A_눈높이.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from b50_공통 import *
from b50_그림 import MATC, PLANTC, FLOWERC, grass_tint, label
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
        elif n == 'sweet_berry_bush': ph[i] = 0.9; pc[i] = (60, 90, 40)
        elif n in FLOWERC: ph[i] = 1.6 if n in ('sunflower', 'lilac', 'peony', 'rose_bush') else 0.7; pc[i] = FLOWERC[n]
        elif n in ('wildflowers', 'pink_petals'): ph[i] = 0.15; pc[i] = PLANTC[n]
        elif n == 'leaf_litter': ph[i] = 0.05; pc[i] = PLANTC[n]
        elif n == 'moss_carpet': ph[i] = 0.08; pc[i] = PLANTC[n]
    return base, isg, leaf, spr, log_, gt, ft, ph, pc, tint
def render_eye(S, names, bnames, cam, look, Wd=900, Hd=480, fov=70, maxd=300, pitch=-0.12):
    base, isg, leaf, spr, log_, gt, ft, ph, pc, tint = tables(names, bnames)
    G = S['g']; TOP = S['top']; GID = S['gid']; COV = S['cov']; TID = S['tid']; BIO = S['bio']; FL = S['fl']
    cx, cz, cy = cam; dx, dz = look; n_ = np.hypot(dx, dz); dx, dz = dx/n_, dz/n_
    img = np.zeros((Hd, Wd, 3), np.float32); filled = np.zeros((Hd, Wd), bool)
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
        # 지표 식물(가까이만)
        if d < 60:
            h = ph[cov]; pm = (h > 0.3) & ~wat
            if pm.any():
                c = np.where(tint[cov][:, None], gt[bio]*0.85, pc[cov])
                t1 = scr(g+1+h); b1 = scr(g+1)
                # 줄기 획: 열마다 가는 띠(밀도감은 열 해상도에서 자연스럽게 생김)
                m1 = (rows >= t1[None, :]) & (rows < b1[None, :]) & pm[None, :] & ~filled
                img[m1] = np.broadcast_to((c*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))[m1]; filled |= m1
        gc = base[gid].copy(); gc[isg[gid]] = gt[bio[isg[gid]]]*0.9+base[gid][isg[gid]]*0.1
        flat = (ph[cov] > 0) & (ph[cov] <= 0.3)
        gc[flat] = gc[flat]*0.4 + pc[cov][flat]*0.6
        gc[cov == snowi] = (240, 245, 250); gc[wat] = (55, 90, 190)
        gtop = np.where(wat, FL[z, x].astype(np.float32)+1, g+1)
        x2 = np.clip(x+1, 0, 5999); z2 = np.clip(z+1, 0, 5999)
        shade = np.clip(1+0.08*(G[z, x2]-g)+0.10*(G[z2, x]-g), 0.6, 1.25); gc = gc*shade[:, None]
        t_s = scr(gtop)
        m = (rows >= t_s[None, :]) & ~filled
        img[m] = np.broadcast_to((gc*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))[m]
        lf = leaf[tid] & (top > g+1)
        if lf.any():
            fc = ft[bio].copy(); fc[spr[tid]] = (55, 90, 65)
            t2 = scr(top+1); b2 = scr(np.maximum(g+3, top-5))
            m2 = (rows >= t2[None, :]) & (rows < b2[None, :]) & lf[None, :] & ~filled
            tex = 0.85+0.3*((np.arange(Hd)[:, None]*7+np.arange(Wd)[None, :]*13+int(d*2)) % 5 == 0)
            img[m2] = (np.broadcast_to((fc*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))*tex[..., None])[m2]; filled |= m2
        tr = log_[cov]
        if tr.any():
            t3 = scr(np.maximum(top-4, g+3)); b3 = scr(g+1)
            m3 = (rows >= t3[None, :]) & (rows < b3[None, :]) & tr[None, :] & ~filled
            img[m3] = np.broadcast_to((base[cov]*(1-fog)+FOG*fog)[None], (Hd, Wd, 3))[m3]; filled |= m3
        filled |= m
        d += 0.25 if d < 20 else (0.5 if d < 60 else (1.0 if d < 150 else 2.0))
    img[~filled] = np.broadcast_to(skyc[:, None, :], (Hd, Wd, 3))[~filled]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
A, na, ba = load_read('05-0A_'); B, nb, bb = load_read('05-0A_적용후')
# 지점: (이름, x, z, 바라보는 방향 dx, dz) — 구역 안 열린 곳에서 구역 중심 쪽을 봄
VIEWS = [('①평지초원_반원흙자리', 1960-110, 2560+150, 1, -0.5), ('①평지초원_숲가장자리', 1700+150, 2540+200, -1, -0.8),
         ('②숲가장자리_빈터', 900+60, 2120+120, 1, 0.1), ('③추운사면_눈비', 4001, 1709, -0.6, -1),
         ('④건조_사바나', 4880+170, 2560+60, -1, 0.5)]
out = []
for nm, x, z, dx, dz in VIEWS:
    cy = float(A['g'][z, x]) + 2.6
    a = render_eye(A, na, ba, (x+0.5, z+0.5, cy), (dx, dz)); b = render_eye(B, nb, bb, (x+0.5, z+0.5, cy), (dx, dz))
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    label(a, f'{nm} 전'); label(b, f'{nm} 후  /tp @s {x} {int(A["g"][z, x])+1} {z} {yaw:.0f} 10', sz=16)
    c = Image.new('RGB', (a.width, a.height*2+6), (0, 0, 0)); c.paste(a, (0, 0)); c.paste(b, (0, a.height+6))
    c.save(PV/f'05-0A_눈높이_{nm}.png'); out.append(dict(그림=f'05-0A_눈높이_{nm}.png', x=x, y=int(A['g'][z, x])+1, z=z, yaw=round(float(yaw))))
(QA/'05-0A_눈높이좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', len(out))
