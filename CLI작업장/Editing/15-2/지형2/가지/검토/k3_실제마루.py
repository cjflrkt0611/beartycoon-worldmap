"""3판 독립 검토 3: 설계 등줄기는 자리 비틀기(±32칸) 때문에 실제 마루와 어긋남 → 새 지면에서 실제 마루를 찾아 세로·가로 단면을 다시 잰다."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\가지\검토')
s = np.load(OUT/'사본_설계.npz'); BX0, BZ0 = map(int, s['origin']); G = s['G'].astype(float); NEW = s['NEW'].astype(float)
lines = json.load(open(OUT/'사본_디버그_줄.json')); SZ, SX = G.shape; D = NEW-G; CHG = D != 0
near_sp = np.load(OUT/'k1_표.npz')['near_sp']
FONT = ImageFont.truetype('malgun.ttf', 14)
def samp(H, x, z):
    xi = np.clip(np.round(x).astype(int)-BX0, 0, SX-1); zi = np.clip(np.round(z).astype(int)-BZ0, 0, SZ-1); return H[zi, xi]
res = {}; ims = []
for ln in lines:
    a0 = ln['a0']; sp = np.array(ln['b'][0])
    OWN = CHG & (near_sp == a0); zz, xx = np.nonzero(OWN); xx = xx+BX0; zz = zz+BZ0
    # 축: 등줄기 시작→끝 방향, 단 시작을 마루 쪽으로 40칸 당김
    u = sp[-1, :2]-sp[0, :2]; u = u/np.hypot(*u); nv = np.array([-u[1], u[0]])
    o = sp[0, :2]-40*u
    al = (xx-o[0])*u[0]+(zz-o[1])*u[1]; Lmax = int(al.max())+20
    ridge = []; xs_ = []
    for t in range(0, Lmax, 2):
        off = np.arange(-110, 111); px, pz = o[0]+t*u[0]+off*nv[0], o[1]+t*u[1]+off*nv[1]
        hn, hg = samp(NEW, px, pz), samp(G, px, pz); dd = hn-hg; own = samp(OWN.astype(float), px, pz) > 0
        if not own.any():
            ridge.append((t, None)); continue
        cand = np.where(own, hn, -1); i = int(np.argmax(cand))
        # 이 단면의 올린 덩어리: 가장 높은 칸 둘레
        top = hn[i]; rel = dd[i]
        # 마루 둘레 3칸 안 높이인 칸의 연속 폭(윗판)
        m = hn >= top-3; l = r = i
        while l > 0 and m[l-1]: l -= 1
        while r < len(m)-1 and m[r+1]: r += 1
        flat = r-l+1
        # 옆 비탈: 마루에서 양쪽으로 원래 지면+2까지 내려가는 거리
        def side(step):
            j = i
            while 0 <= j+step < len(hn) and dd[j+step] > 2 and hn[j+step] <= hn[j]+1: j += step
            return abs(j-i), hn[i]-hn[j]
        wl, hl = side(-1); wr, hr = side(1)
        # 봉우리 수: 올린 높이 40% 넘는 띠가 몇 조각인가(11자·갈래 확인)
        band = (dd >= 0.4*max(dd.max(), 1)) & own; nseg = nd.label(band)[1]
        ridge.append((t, dict(마루Y=int(top), 올림=int(rel), 자리=[int(px[i]), int(pz[i])], 윗판폭=int(flat), 좌폭=wl, 좌높=int(hl), 우폭=wr, 우높=int(hr), 띠조각=int(nseg))))
    good = [(t, r) for t, r in ridge if r]
    Y = np.array([r['마루Y'] for t, r in good]); T = np.array([t for t, r in good])
    rise = np.diff(Y)
    # 식빵: 올림 25칸↑인 단면 중 윗판폭 ≥15 이면서 옆비탈(높이/폭) ≥2 인 단면 비율
    big = [r for t, r in good if r['올림'] >= 25]
    loaf = [r for r in big if r['윗판폭'] >= 15 and min(r['좌높']/max(r['좌폭'], 1), r['우높']/max(r['우폭'], 1)) >= 1.5]
    res[str(a0)] = dict(단면수=len(good), 마루Y_처음끝=[int(Y[0]), int(Y[-1])], 마루_오르막2칸이상=int((rise >= 2).sum()), 마루_최대오르막=int(rise.max()),
                        마루_오르막합_원래보다높아지는곳=int(rise[rise > 0].sum()),
                        끝단면=good[-1][1], 올림25이상_단면=len(big), 식빵꼴_단면=len(loaf), 식빵자리=[r['자리'] for r in loaf][:6],
                        윗판폭_중앙값=int(np.median([r['윗판폭'] for r in big])) if big else 0,
                        두갈래이상_단면=int(sum(r['띠조각'] >= 2 for t, r in good if r['올림'] >= 25)),
                        마루_10점=[int(v) for v in Y[::max(len(Y)//10, 1)]])
    # 세로 그림: 실제 마루 Y와 그 자리 원래 Y, 설계 등줄기 Y
    W_, H_ = 700, 300; im = Image.new('RGB', (W_, H_), 'white'); dr = ImageDraw.Draw(im)
    lo, hi = 60, 220
    def P(t, y): return 40+t/max(T.max(), 1)*(W_-60), H_-20-(y-lo)/(hi-lo)*(H_-50)
    for yv in range(60, 221, 20): dr.line([P(0, yv), P(T.max(), yv)], fill=(230, 230, 230)); dr.text((4, P(0, yv)[1]-8), str(yv), fill=(120, 120, 120), font=FONT)
    gg = [samp(G, r['자리'][0], r['자리'][1]) for t, r in good]
    dr.line([P(t, y) for t, y in zip(T, gg)], fill=(150, 150, 150), width=2)
    dr.line([P(t, y) for t, y in zip(T, Y)], fill=(200, 0, 0), width=2)
    # 테 마루 높이(축 시작 둘레) 표시
    dr.text((44, 4), f'{a0}° 실제 마루 세로 단면(빨강=새 마루, 회색=그 자리 원래 땅), 가로=축 거리 {int(T.max())}칸', fill=(0, 0, 0), font=FONT)
    ims.append(im)
cv = Image.new('RGB', (700, 300*len(ims)), 'white')
for i, im in enumerate(ims): cv.paste(im, (0, 300*i))
cv.save(OUT/'k3_실제마루_세로.png')
json.dump(res, open(OUT/'k3_실제마루.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
