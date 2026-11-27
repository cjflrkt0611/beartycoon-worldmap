# -*- coding: utf-8 -*-
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
BX = (4500, 1100, 5600, 1800)
d = read_box('M1', *BX); x0, z0 = BX[0], BX[1]
D = np.load(ED/'M1_설계.npz'); D2 = np.load(ED/'M1_설계_비탈포함.npz'); D3 = np.load(ED/'M1_설계_들판전부.npz'); M = np.load(ED/'M1_중간.npz')
R = json.load(open(ED/'M1_수치.json', encoding='utf8')); R2 = json.load(open(ED/'M1_수치_비탈포함.json', encoding='utf8')); R3 = json.load(open(ED/'M1_수치_들판전부.json', encoding='utf8'))
G = D['h_before'].astype(np.int32); H = D['h_after'].astype(np.int32); chg = D['changed']
rgb = surf_rgb(d['names'], d['gname'], d['above'], d['biomes'], d['biome'])
C = (slice(1180-z0, 1720-z0), slice(4580-x0, 5520-x0)); cx0, cz0 = 4580, 1180
# 눈높이 시점: 바뀐 칸이 가장 몰린 두 곳
den = nd.uniform_filter(chg.astype(np.float32), 61)
views = []
dd = den.copy()
for i in range(3):
    zi, xi = np.unravel_index(np.argmax(dd), dd.shape); dd[max(0, zi-130):zi+130, max(0, xi-130):xi+130] = 0
    views.append((xi+x0, zi+z0))
print('시점 후보', views)
land = d['fluid'] <= d['ground']
VW = [pick_view(chg, G, land, int(vx), int(vz), x0, z0) for vx, vz in views[:3]]
def tv(Hh, title, extra=None):
    a = top_rgb(Hh, rgb, d['fluid'], d['lava'])
    if extra is not None: a = extra(a)
    im = Image.fromarray(a[C]); ticks(im, cx0, cz0, 1)
    mark(im, cx0, cz0, 1, [(x, z, '①②③'[i], yaw) for i, (x, z, yaw) in enumerate(VW)])
    return label(im, title, 17)
st0 = (M['dm0'] >= 1.5) & M['fieldA']; st1 = (M['dm1'] >= 1.5) & M['fieldA']
def ov(st):
    def f(a):
        a = a.copy(); a[st] = (255, 120, 0); return a
    return f
p1 = tv(G, f'① 지금 — 위에서 본 모습(주황 = 들판 2칸 이상 턱 {R["미리보기정의_2칸이상_전후"][0]}%)  북쪽이 위, 1점 = 1칸', ov(st0))
p2 = tv(H, f'① 안 A(평평한 들판만) — 주황 {R["미리보기정의_2칸이상_전후"][1]}%, 바뀐 칸 {R["바뀐칸"]:,}, 최대 {R["최대낮춤"]}칸 낮춤', ov(st1))
# 바뀐 칸
base = np.uint8(np.dstack([shade(G)*150+70]*3))
c1 = base.copy()
for k, col in ((1, (255, 220, 0)), (2, (255, 130, 0)), (3, (230, 0, 0))): c1[(G-H) == k] = col
c1[M['lockm']] = c1[M['lockm']]//2+np.array([0, 0, 110], np.uint8)
im3 = Image.fromarray(c1[C]); ticks(im3, cx0, cz0, 1)
p3 = label(im3, '③ 바뀌는 칸 — 노랑 1칸 · 주황 2칸 · 빨강 3칸 낮춤(올리는 칸 0). 파랑 = 승인된 계단 턱 잠금(4723,1212)', 17)
c2 = base.copy(); c2[D3['changed']] = (170, 60, 200); c2[D2['changed']] = (60, 140, 255); c2[chg] = (255, 200, 0)
im4 = Image.fromarray(c2[C]); ticks(im4, cx0, cz0, 1)
p4 = label(im4, f'③ 범위 비교 — 노랑 안 A({R["바뀐칸"]:,}칸) · 파랑 완만한 비탈까지(+{R2["바뀐칸"]-R["바뀐칸"]:,}) · 보라 오르막까지(+{R3["바뀐칸"]-R2["바뀐칸"]:,})', 17)
rows = [hstack([p1, p2]), hstack([p3, p4])]
for i, (px, pz, yaw) in enumerate(VW):
    e0 = eye_render(G, rgb, x0, z0, (px+.5, G[pz-z0, px-x0]+2.62, pz+.5), yaw, pitch=-14, W=940, H=430, maxd=220, fluid=d['fluid'])
    e1 = eye_render(H, rgb, x0, z0, (px+.5, G[pz-z0, px-x0]+2.62, pz+.5), yaw, pitch=-14, W=940, H=430, maxd=220, fluid=d['fluid'])
    dirn = DIRN[yaw]
    rows.append(hstack([label(e0, f'② 눈높이 {"①②③"[i]} 지금 — /tp @s {px} {int(G[pz-z0, px-x0])+1} {pz} 에서 {dirn}쪽을 봄', 17), label(e1, f'② 눈높이 {"①②③"[i]} 안 A — 같은 자리·같은 눈높이·같은 방향', 17)]))
out = vstack(rows, 10)
out = label(out, 'M1-A 바람 북쪽 설원 들판 2칸 턱 시안 (x 4600–5500, z 1200–1700) — 세계에는 쓰지 않은 설계 그림. 지면만 그림(나무·풀 없음)', 24)
out.save(OUT/'M1_시안.png'); print(out.size, VW)
json.dump([dict(x=int(px), y=int(G[pz-z0, px-x0])+1, z=int(pz), yaw=yaw, 발밑=str(d['names'][d['gname'][pz-z0, px-x0]])) for px, pz, yaw in VW], open(ED/'M1_시점.json', 'w', encoding='utf8'), ensure_ascii=False)
