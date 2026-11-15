"""04-1E T11: S 고원 E4 서쪽 X4930–4980 Z2295–2340 사선 줄무늬 비탈(옛 진입 경사면 잔재)을 고원 절벽 산록과 같은 방식으로 다시 다듬는다. 월드 쓰기 없음.
- 경사면 열을 굽은 절벽선(고원 본체까지 거리 + 48·16·6칸 노이즈)으로 나눠 안쪽 = 고원 몸체 높이까지 메움, 바깥 = 둘레 저지 높이까지 걷음
- 절벽면 돌출·홈·비스듬한 층(b41_restore.roughen) → 발치 낙석 산록(talus) → 재질(paint, 위는 둘레 풀·흙)
- 길 노면·인공 블록(+4칸) 잠금, 바뀐 열 위 나무는 걷음(새로 심지 않음)
출력: Editing/04-1E_편집_T11.npz, QA/04-1E_설계_T11.json
실행: python -I Source/04-1E_설계_T11.py"""
import sys, json, time, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41e import *
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 43311
b = Box('T11', 4890, 2262, 5012, 2380, 64, 232, src=BKE)
P = props()
OUT = {}
g = ground(b)
X2, Z2 = np.meshgrid(b.X, b.Z)
rectz = (X2 >= 4920) & (X2 <= 4994) & (Z2 >= 2284) & (Z2 <= 2350)
prot = protect_mask(b)
protc = nd.binary_dilation(prot.any(0), iterations=4)
ramp = rectz & (g >= 84) & (g <= 204)
ramp = nd.binary_closing(ramp, iterations=2) & rectz
lab, n = nd.label(ramp)
if n > 1:
    sz = nd.sum(ramp, lab, range(1, n+1)); ramp = np.isin(lab, 1+np.nonzero(sz >= 40)[0])
zone = nd.binary_dilation(ramp, iterations=3) & rectz & ~protc
plat = (g >= 205) & ~zone
low = (g <= 82) & ~zone
OUT['경사면열'] = int(ramp.sum()); OUT['작업열'] = int(zone.sum())
# 경사 분포(전)
def slope_stats(gg, m):
    gx = np.abs(np.diff(gg, axis=1, prepend=gg[:, :1])); gz = np.abs(np.diff(gg, axis=0, prepend=gg[:1]))
    s = np.maximum(gx, gz)[m]
    return dict(평균=round(float(s.mean()), 2), 중앙=float(np.median(s)), 완만1이하비율=round(float((s <= 1).mean()), 3), 가파름4이상비율=round(float((s >= 4).mean()), 3))
OUT['경사_전'] = slope_stats(g, zone)
# 굽은 절벽선
dp = nd.distance_transform_edt(~plat)
dl = nd.distance_transform_edt(~low)
frac = dp/np.maximum(dp+dl, 1)                       # 0 고원 쪽 … 1 저지 쪽
nz = 0.16*noise2(b.X, b.Z, 48, SEED)+0.10*noise2(b.X, b.Z, 16, SEED+1)+0.05*noise2(b.X, b.Z, 6, SEED+2)
inside = zone & (frac+nz < 0.5)
outside = zone & ~inside
# 목표 높이: 안 = 둘레 고원 윗면(가까운 고원 열 높이를 번짐), 밖 = 둘레 저지 높이
def spread(val, mask):
    """mask 밖은 가장 가까운 mask 칸 값(그 뒤 9칸 평균으로 부드럽게)"""
    _, (iz, ix) = nd.distance_transform_edt(~mask, return_indices=True)
    v = val[iz, ix].astype(float)
    return nd.uniform_filter(v, 9)
top_t = spread(g, plat)
low_t = spread(g, low)
top_t = np.round(top_t-0.8*np.abs(noise2(b.X, b.Z, 9, SEED+3))).astype(int)
low_t = np.round(low_t+0.6*noise2(b.X, b.Z, 11, SEED+4)).astype(int)
donor = donor_top_blocks(b, zone)
Y = b.Y[:, None, None]
# 나무: 바뀌는 열 위의 줄기·잎은 걷음
treecells = (P['log'][b.V] | P['leaf'][b.V]) & nd.binary_dilation(zone, iterations=3)[None] & (Y > g[None]-1)
lab3, n3 = nd.label(treecells)
OUT['걷은나무_덩어리'] = int(n3)
trees = []
for sl in nd.find_objects(lab3):
    if sl is None: continue
    trees.append((int(sl[2].start+b.x0), int(sl[0].start+b.y0), int(sl[1].start+b.z0)))
OUT['걷은나무_자리'] = trees[:20]
b.V[treecells] = AIR; b.tag[treecells] = 9
plant = P['plant'][b.V] & zone[None] & (Y > g[None]-1)
b.V[plant] = AIR
# 메움·걷음
fill = inside[None] & (Y <= top_t[None]) & ~P['solid'][b.V] & ~P['water'][b.V]
b.V[fill] = S('stone'); b.tag[fill] = 9
cut = outside[None] & (Y > low_t[None]) & P['solid'][b.V]
b.V[cut] = AIR; b.tag[cut] = 9
OUT['메움칸'] = int(fill.sum()); OUT['걷은칸'] = int(cut.sum())
# 절벽면 돌출·홈·비스듬한 층
g2 = ground(b)
face_cols = inside & nd.binary_dilation(outside | low, iterations=2)
zone3 = nd.binary_dilation(face_cols, iterations=6)[None] & (Y >= low_t[None]+3) & (Y <= top_t[None]-2) & zone[None]
n_add, n_cut = roughen(b, zone3, SEED+5, amp=1.0, add_ok=zone, cut_ok=zone)
OUT['거칠게'] = [n_add, n_cut]
g3 = ground(b)
face2d = zone & (g3 >= 150)
n_tal = talus(b, face2d | (plat & nd.binary_dilation(zone, iterations=3)), zone & ~face2d & (g3 < 120), SEED+6)
OUT['산록칸'] = n_tal
chg = (b.V != b.V0) & P['solid'][b.V]
paint(b, chg, SEED+7, donor_top=donor, grass_min=np.where(inside, top_t-3, low_t+0))
# 떠 있는 조각 지우기(작업열 안 고체 덩어리 중 땅과 안 붙은 것)
sol = P['solid'][b.V] & ~P['plant'][b.V]
lab4, n4 = nd.label(sol)
big = np.zeros(n4+1, bool); big[np.unique(lab4[0])] = True
fl = (lab4 > 0) & ~big[lab4] & zone[None]
b.V[fl] = AIR
OUT['뜬조각제거'] = int(fl.sum())
gA = ground(b)
OUT['경사_후'] = slope_stats(gA, zone)
OUT['경사_둘레자연'] = slope_stats(g, nd.binary_dilation(zone, iterations=14) & ~nd.binary_dilation(zone, iterations=4) & rectz | (nd.binary_dilation(plat, iterations=3) & ~plat & ~zone))
# 수평 단면 가장 긴 직선 경계·같은 높이 띠(전/후)
def straight(V_, ys):
    r = {}
    for y in ys:
        m = (props()['solid'][V_[y-b.y0]]) & nd.binary_dilation(zone, iterations=6)
        lab5, n5 = nd.label(m)
        if n5 == 0: continue
        k = 1+int(np.argmax(nd.sum(m, lab5, range(1, n5+1))))
        sm = shape_metrics(lab5 == k)
        if sm: r[str(y)] = sm['직선경계']
    return r
OUT['직선경계_전'] = straight(b.V0, [100, 120, 140, 160, 180])
OUT['직선경계_후'] = straight(b.V, [100, 120, 140, 160, 180])
def band(gg, m):
    v = gg[m]; vals, cnt = np.unique(v, return_counts=True)
    return round(float(cnt.max()/max(1, v.size)), 3)
OUT['같은높이최대비율_전'] = band(g, ramp); OUT['같은높이최대비율_후'] = band(gA, ramp)
# 잠금 확인
OUT['길인공칸_바뀜'] = int(((b.V != b.V0) & prot).sum())
n = save_edits(b, ED/'04-1E_편집_T11.npz')
OUT['바뀐칸'] = n
(QA/'04-1E_설계_T11.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log(OUT)
