"""16 넓게 돋운 길 바닥(언덕) 후보: 길 칸이 수직 14–24칸 양쪽 땅보다 2↑ 높은 곳이 길 따라 30칸↑ 이어진 덩어리.
덩어리마다 길 따라 5곳에서 ±40칸 단면 그림 + 위에서 본 그림. 출력 ana16h.json, 그림 길정리_16_언덕모음.png"""
import sys, json, warnings
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM, vis
warnings.simplefilter('ignore')
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = [str(n) for n in D['gnames']]
G = D['G'].astype(np.float32); GB = D['GB']; W = D['W']; ART = D['ART']
A = np.load(HERE/'ana16.npz'); ROADH = A['ROAD']; other = A['other']; bridge_z = A['bridge_z']
wet = W > G; Gw = np.where(wet, W, G)
dp = np.array([n in ('dirt_path', 'mud_brick_slab') for n in gn]+[False])[GB]
ROADM = dp | ROADH
m = nd.gaussian_filter(ROADM.astype(np.float32), 1.5); gz, gx = np.gradient(m)
Jxx = nd.gaussian_filter(gx*gx, 4); Jzz = nd.gaussian_filter(gz*gz, 4); Jxz = nd.gaussian_filter(gx*gz, 4)
th = 0.5*np.arctan2(2*Jxz, Jxx-Jzz); nx, nz = np.cos(th), np.sin(th)
Gx = np.where(nd.binary_dilation(ART, iterations=1) | (G < -900) | ROADM, np.nan, Gw).astype(np.float32)
zs, xs = np.nonzero(ROADM & ~ART & (G > -900)); h = Gw[zs, xs]; ux, uz = nx[zs, xs], nz[zs, xs]
def side(sg, ds):
    v = []
    for d in ds:
        zz = np.clip(np.round(zs+sg*uz*d).astype(int), 0, G.shape[0]-1); xx = np.clip(np.round(xs+sg*ux*d).astype(int), 0, G.shape[1]-1); v.append(Gx[zz, xx])
    return np.nanmedian(np.stack(v), 0)
e = np.minimum(h-side(1, (14, 18, 24)), h-side(-1, (14, 18, 24)))
e6 = np.minimum(h-side(1, (5, 6, 7)), h-side(-1, (5, 6, 7)))
EF = np.full(G.shape, np.nan, np.float32); EF[zs, xs] = e; E6 = np.full(G.shape, np.nan, np.float32); E6[zs, xs] = e6
BANK = np.nan_to_num(EF, nan=-9) >= 2
lab, n = nd.label(nd.binary_closing(BANK, np.ones((3, 3)), iterations=2) & ROADM, structure=np.ones((3, 3)))
rows = []
for k, s in enumerate(nd.find_objects(lab), 1):
    mm = (lab[s] == k) & BANK[s]
    if mm.sum() < 20: continue
    zz, xx = np.nonzero(mm); X = xx+s[1].start+OX; Z = zz+s[0].start+OZ
    P = np.stack([X, Z], 1).astype(float); c = P.mean(0); _, sv, vt = np.linalg.svd(P-c, full_matrices=False); t = (P-c)@vt[0]; ln = float(t.max()-t.min()+1)
    if ln < 30: continue
    cx, cz = int(np.median(X)), int(np.median(Z))
    picks = [P[np.argmin(np.abs(t-q))] for q in np.quantile(t, [0.1, 0.3, 0.5, 0.7, 0.9])]
    rows.append(dict(번호=k, 칸=int(mm.sum()), 길이=round(ln), 가운데=[cx, cz], x0=int(X.min()), x1=int(X.max()), z0=int(Z.min()), z1=int(Z.max()),
                     먼띠_평균=round(float(np.nanmean(EF[s][mm])), 2), 먼띠_최대=float(np.nanmax(EF[s][mm])), 육칸_평균=round(float(np.nanmean(E6[s][mm])), 2),
                     다른상자_마을=round(float(other[s][mm].mean()), 2), 다리둘레=round(float(bridge_z[s][mm].mean()), 2), 상자=CM.box_of(cx, cz), picks=[[int(a), int(b)] for a, b in picks]))
rows.sort(key=lambda r: -r['칸']*min(r['먼띠_평균'], 8))
mine = [r for r in rows if r['다른상자_마을'] < 0.5 and r['다리둘레'] < 0.5]
print('덩어리', len(rows), '내 몫', len(mine), '칸', sum(r['칸'] for r in mine))
for r in rows: print(r['번호'], r['칸'], '길이', r['길이'], r['가운데'], '먼띠', r['먼띠_평균'], r['먼띠_최대'], '6칸', r['육칸_평균'], r['상자'], r['다른상자_마을'], r['다리둘레'])
json.dump(dict(내몫=mine, 전체=rows), open(HERE/'ana16h.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
np.savez_compressed(HERE/'ana16h.npz', EF=EF.astype(np.float16), E6=E6.astype(np.float16), BANK=BANK, lab=lab.astype(np.int32), origin=np.array([OX, OZ]))
tiles = []
for r in mine[:24]:
    im = Image.new('RGB', (600, 260), 'white'); d_ = ImageDraw.Draw(im)
    cx, cz = r['가운데']; R_ = 70; x0, z0 = cx-R_, cz-R_
    sl = (slice(z0-OZ, z0+R_-OZ+R_), slice(x0-OX, x0-OX+2*R_))
    g = G[sl]; lo, hi = np.percentile(g, 2), np.percentile(g, 99.5); tt = np.clip((g-lo)/(hi-lo+1e-6), 0, 1)
    img = np.stack([60+170*tt, 110+120*tt, 60+150*tt], -1)*vis.shade(g)[..., None]
    cont = (np.floor(g/2) != np.floor(np.roll(g, 1, 0)/2)) | (np.floor(g/2) != np.floor(np.roll(g, 1, 1)/2)); img[cont] *= 0.8
    img[wet[sl]] = (63, 118, 228); img[ROADM[sl]] = (255, 200, 80); img[((lab[sl] == r['번호']) & BANK[sl])] = (230, 30, 30); img[ART[sl]] = (180, 60, 180)
    im.paste(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((220, 220), Image.NEAREST), (0, 38))
    d_.text((3, 2), f"#{r['번호']} ({cx},{cz}) 길이{r['길이']} 먼띠 {r['먼띠_평균']} 6칸 {r['육칸_평균']}", fill='black', font=vis.FT); d_.text((3, 18), '위: 140칸 창, 등고 2칸 / 오른쪽: 길에 수직 단면 ±40칸', fill='black', font=vis.FT)
    profs = []
    for (px, pz) in r['picks']:
        u, w_ = nx[pz-OZ, px-OX], nz[pz-OZ, px-OX]; offs = np.arange(-40, 41)
        xi = np.clip(np.round(px+u*offs).astype(int)-OX, 0, G.shape[1]-1); zi = np.clip(np.round(pz+w_*offs).astype(int)-OZ, 0, G.shape[0]-1)
        profs.append((offs, Gw[zi, xi], ROADM[zi, xi]))
    allh = np.concatenate([p[1] for p in profs]); lo, hi = allh.min()-1, allh.max()+1; sc = min(190/(hi-lo), 8)
    for i, (offs, hh, rd) in enumerate(profs):
        col = [(200, 30, 30), (30, 120, 30), (30, 30, 200), (180, 120, 0), (120, 0, 160)][i]
        d_.line([(230+(o+40)*4.4, 245-(v-lo)*sc) for o, v in zip(offs, hh)], fill=col, width=2)
        for o, v, q in zip(offs, hh, rd):
            if q: d_.rectangle([230+(o+40)*4.4-1, 245-(v-lo)*sc-1, 230+(o+40)*4.4+1, 245-(v-lo)*sc+1], fill=(255, 150, 0))
    d_.text((232, 40), f'{hi:.0f}', fill='gray', font=vis.FT); d_.text((232, 230), f'{lo:.0f}', fill='gray', font=vis.FT)
    tiles.append(im)
cols = 3; out = Image.new('RGB', (cols*605, ((len(tiles)+cols-1)//cols)*265+30), 'white')
for i, t_ in enumerate(tiles): out.paste(t_, ((i % cols)*605, 30+(i//cols)*265))
ImageDraw.Draw(out).text((6, 6), '16 넓게 돋운 길 바닥 후보: 빨강 = 수직 14–24칸 양쪽보다 2↑ 높은 길 칸, 노랑 = 길(지금·옛 기록)', fill='black', font=vis.FS)
out.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_16_언덕모음.png'); print('그림 끝')
