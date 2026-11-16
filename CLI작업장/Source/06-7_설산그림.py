"""06-7 설산 그림(읽기만): 위에서 높이 음영 전후(+중심선·띠), 눈높이 전후(아래에서 올려다보기, 위에서 내려다보기) 두 자리씩.
실행: python -I Source/06-7_설산그림.py [world]   (world 없으면 설계 편집 얹음)"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
from b41_render import render, label, grid
from b65_img import panel, grid_of, shade, patch_colors
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; BK = WS/'백업/06-7'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
WORLD = 'world' in sys.argv; suf = '' if WORLD else '_설계'
J = json.loads((QA/'06-7_설산_설계.json').read_text(encoding='utf8'))
E, old, Z = load_edits(ED/'06-7_편집_설산.npz')
patch_colors()
P = props()
pans = []; eyes = []
for key in ('A', 'B'):
    D = np.load(ED/f'06-7_설산_설계_{key}.npz')
    x0, z0, x1, z1, y0, y1 = [int(v) for v in D['창']]
    V0 = load_box(x0-60, z0-60, x1+60, z1+60, 80, 262, src=BK, fallback=REGION)
    if WORLD:
        clear_cache(); V1 = load_box(x0-60, z0-60, x1+60, z1+60, 80, 262, src=REGION, fallback=None)
    else:
        V1 = V0.copy(); m = (E[:, 0] >= x0-60) & (E[:, 0] < x1+60) & (E[:, 2] >= z0-60) & (E[:, 2] < z1+60)
        V1[E[m, 1]-80, E[m, 2]-(z0-60), E[m, 0]-(x0-60)] = E[m, 3]
    def gnd(V):
        P = props()
        T_ = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
        return V.shape[0]-1-np.argmax(T_[::-1], 0)+80
    h0 = gnd(V0)[60:-60, 60:-60]; h1 = gnd(V1)[60:-60, 60:-60]
    bandv = np.r_[h0[D['dd'] <= 14], h1[D['dd'] <= 14]]; lo, hi = int(np.percentile(bandv, 1))-4, int(np.percentile(bandv, 99))+4
    Qx, Qz = D['Qx'], D['Qz']
    mk = [(int(a), int(b_), '', (255, 0, 0)) for a, b_ in zip(Qx[::24], Qz[::24])]
    mk += [(int(Qx[0]), int(Qz[0]), '아래', (255, 0, 0)), (int(Qx[-1]), int(Qz[-1]), '위', (255, 0, 0))]
    im1 = shade(h1, lo, hi)
    core = D['core']; im1[core] = (im1[core]*0.85+np.array([255, 230, 120])*0.15).astype(np.uint8)
    R = J[key]
    pans.append(panel(shade(h0, lo, hi), f'{key} 전: 위에서 높이 음영 Y{lo}–{hi}', 3, (x0, z0), [(int(Qx[0]), int(Qz[0]), '아래', (255, 0, 0)), (int(Qx[-1]), int(Qz[-1]), '위', (255, 0, 0))], 20))
    dif = (h1-h0).astype(float); im3 = np.full(h0.shape+(3,), 235, np.uint8)
    im3[dif > 0] = np.stack([235-np.clip(dif[dif > 0], 0, 6)*30, 235-np.clip(dif[dif > 0], 0, 6)*30, np.full((dif > 0).sum(), 235)], -1).astype(np.uint8)
    im3[dif < 0] = np.stack([np.full((dif < 0).sum(), 235), 235+np.clip(dif[dif < 0], -6, 0)*30, 235+np.clip(dif[dif < 0], -6, 0)*30], -1).astype(np.uint8)
    pans.append(panel(im1, f'{key} 후: 턱 계단 띠(옅은 노랑) · 빨강 = 오르는 선, 턱 {R["턱수"]}개 · 경사 {R["평균경사"]}', 3, (x0, z0), mk, 20))
    pans.append(panel(im3, f'{key} 높이 변화: 파랑 = 올림, 빨강 = 내림(진할수록 큼, 최대 6)', 3, (x0, z0), [], 20))
    pans.append(panel(np.full((8, 8, 3), 255, np.uint8), '', 1))
    # 단 높이 지도(띠 둘레) 전후 + 중심선 높이 단면
    def stepmap(hh):
        upm = np.max(np.stack([np.roll(hh, sh, ax)-hh for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]), 0)
        im_ = shade(hh, lo, hi); im_ = (im_*0.55+255*0.45).astype(np.uint8)
        near = D['dd'] <= 16
        im_[near & (upm == 1)] = (240, 200, 60); im_[near & (upm == 2)] = (240, 110, 30); im_[near & (upm >= 3)] = (200, 0, 0)
        core_ = D['core']; edge_ = core_ & ~np.roll(core_, 1, 0) | core_ & ~np.roll(core_, 1, 1)
        im_[edge_] = (60, 60, 200)
        return im_
    pans.append(panel(stepmap(h0), f'{key} 전: 단 높이(노랑 1 · 주황 2 · 빨강 3↑), 파랑 = 띠 가장자리', 3, (x0, z0), [], 20))
    pans.append(panel(stepmap(h1), f'{key} 후: 단 높이 — 띠 안 2칸↑ 단 0', 3, (x0, z0), [], 20))
    from PIL import Image, ImageDraw
    Wd, Hd = 760, 260
    imc = Image.new('RGB', (Wd, Hd+30), (255, 255, 255)); dr = ImageDraw.Draw(imc)
    sx_ = np.r_[0, np.cumsum(np.hypot(np.diff(Qx), np.diff(Qz)))]
    p0 = h0[np.round(Qz-z0).astype(int), np.round(Qx-x0).astype(int)]; p1 = h1[np.round(Qz-z0).astype(int), np.round(Qx-x0).astype(int)]
    ylo, yhi = min(p0.min(), p1.min())-2, max(p0.max(), p1.max())+2
    def pt(sv, yv): return (30+sv/sx_[-1]*(Wd-40), 20+(yhi-yv)/(yhi-ylo)*(Hd-20))
    for arr, col in ((p0, (200, 60, 60)), (p1, (40, 90, 200))):
        pts_ = [pt(a, b_) for a, b_ in zip(sx_, arr)]
        for q1, q2 in zip(pts_[:-1], pts_[1:]): dr.line([q1, (q2[0], q1[1]), q2], fill=col, width=2)
    from b65_img import F as FNT
    dr.text((6, 2), f'{key} 오르는 선 높이 단면: 빨강 = 전, 파랑 = 후 (가로 {sx_[-1]:.0f}칸, Y{ylo}–{yhi})', fill=(0, 0, 0), font=FNT)
    pans.append(panel(np.array(imc), '', 1)); pans.append(panel(np.full((8, 8, 3), 255, np.uint8), '', 1))
    # 눈높이: 아래에서 올려다보기 / 위에서 내려다보기
    n = len(Qx)
    def at(i): return float(Qx[i]), float(Qz[i])
    def gy(V, x, z):
        return int(gnd(V[:, int(z)-(z0-60):int(z)-(z0-60)+1, int(x)-(x0-60):int(x)-(x0-60)+1])[0, 0])
    ax_, az_ = at(0); bx_, bz_ = at(min(n-1, int(n*0.55)))
    tx_, tz_ = at(n-1); mx_, mz_ = at(int(n*0.45))
    USER = {'A': (4715, 196, 982), 'B': (4723, 201, 1212)}[key]
    i3 = max(1, int(n*0.04)); c0 = at(i3); l0 = at(int(n*0.45))
    c1 = at(n-1); l1 = at(int(n*0.5)); lm = at(int(n*0.5))
    views = [(f'{key} 사용자 자리 {USER} → 띠 가운데', (USER[0], USER[2]), lm, USER[1]+0.0, None),
             (f'{key} 아래(띠 시작)에서 올려다보기', c0, l0, None, 3.0),
             (f'{key} 위(띠 끝)에서 내려다보기', c1, l1, None, 0.0)]
    for t, cam_xz, look_xz, fixy, lift in views:
        for nm_, V in (('전', V0), ('후', V1)):
            cy = fixy if fixy is not None else gy(V, *cam_xz)+2.62+(1.0 if '위' in t else 0.0)
            ly = gy(V, *look_xz)+1.0+(lift or 0.0)
            eyes.append(label(render(V, (x0-60, 80, z0-60), (cam_xz[0]+0.5, cy, cam_xz[1]+0.5), (look_xz[0]+0.5, ly, look_xz[1]+0.5), W=540, H=330, fov=78, maxd=200, step=0.3), f'{nm_}: {t}'))
grid_of(pans, 2).save(PV/f'06-7_설산_위{suf}.png')
grid(eyes, 2).save(PV/f'06-7_설산_눈높이{suf}.png')
print('ok')
