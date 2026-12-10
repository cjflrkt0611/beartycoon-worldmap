"""16 둑 후보 단면 모음 + 모양 판정. 후보마다 길 따라 5곳에서 길에 수직 단면(±24칸).
 판정: 둑 = 길 노면이 양쪽 4–6칸 거리 땅보다 2↑ 높고, 그 바깥(8–20칸)은 다시 오르지 않음(=능선 아님: 바깥 기울기가 완만), 옆 비탈이 가파름(1–5칸 안에 대부분 내려감).
 출력 ana16c.json(후보별 판정), 그림 길정리_16_단면모음.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import vis
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
G = D['G'].astype(np.float32); W = D['W']; ART = D['ART']
A = np.load(HERE/'ana16.npz'); ROAD = A['ROAD']
B = np.load(HERE/'ana16b.npz'); BANK = B['BANK']; EH = B['EH'].astype(np.float32)
J = json.load(open(HERE/'ana16b.json', encoding='utf8'))['내몫']
wet = W > G
Gw = np.where(wet, W, G)
def at(x, z):
    xi = np.clip(np.round(x).astype(int)-OX, 0, G.shape[1]-1); zi = np.clip(np.round(z).astype(int)-OZ, 0, G.shape[0]-1); return Gw[zi, xi], ROAD[zi, xi], ART[zi, xi]
out = []; tiles = []
for r in J:
    k = r['번호']
    x0, x1, z0, z1 = r['x0'], r['x1'], r['z0'], r['z1']
    sl = (slice(z0-OZ-2, z1-OZ+3), slice(x0-OX-2, x1-OX+3))
    m = BANK[sl]; zz, xx = np.nonzero(m); X = xx+x0-2; Z = zz+z0-2
    order = np.argsort(X*0.0+np.arange(len(X)))
    # 단면 자리: 덩어리 칸 중 PCA 축 따라 5곳
    P = np.stack([X, Z], 1).astype(float); c = P.mean(0); u, s, vt = np.linalg.svd(P-c, full_matrices=False); ax = vt[0]
    t = (P-c)@ax; picks = [P[np.argmin(np.abs(t-q))] for q in np.quantile(t, [0.1, 0.3, 0.5, 0.7, 0.9])]
    profs = []; verdict = []
    for (px, pz) in picks:
        # 지역 길 방향: 반지름 8 안 길 칸 PCA
        s2 = (slice(int(pz)-OZ-8, int(pz)-OZ+9), slice(int(px)-OX-8, int(px)-OX+9))
        rz, rx = np.nonzero(ROAD[s2])
        if len(rz) < 5: continue
        Q = np.stack([rx, rz], 1).astype(float); Q -= Q.mean(0); _, _, v2 = np.linalg.svd(Q, full_matrices=False); d = v2[0]; nrm = np.array([-d[1], d[0]])
        offs = np.arange(-24, 25)
        h, rd, ar = at(px+nrm[0]*offs, pz+nrm[1]*offs)
        h0 = Gw[int(pz)-OZ, int(px)-OX]
        L = h[(offs >= -6) & (offs <= -4)].mean(); R = h[(offs >= 4) & (offs <= 6)].mean()
        Lf = h[(offs >= -20) & (offs <= -9)]; Rf = h[(offs >= 9) & (offs <= 20)]
        dropL, dropR = h0-L, h0-R
        # 능선이면 바깥으로 계속 내려감, 둑이면 바깥이 거의 평평(또는 오름)
        farL = L-Lf.mean(); farR = R-Rf.mean()
        bank = (min(dropL, dropR) >= 2) and (farL <= 0.6*dropL+1) and (farR <= 0.6*dropR+1)
        one = (max(dropL, dropR) >= 3) and (min(dropL, dropR) < 2)
        verdict.append('둑' if bank else ('능선' if min(dropL, dropR) >= 2 else ('한쪽' if one else '아님')))
        profs.append((offs, h, rd, ar, h0))
    vc = {v: verdict.count(v) for v in set(verdict)}
    r2 = dict(r); r2['단면판정'] = vc; r2['둑'] = vc.get('둑', 0) >= 2; out.append(r2)
    # 그림 칸
    if len(tiles) < 36:
        im = Image.new('RGB', (300, 210), 'white'); d_ = ImageDraw.Draw(im)
        d_.text((3, 2), f"#{k} ({r['가운데'][0]},{r['가운데'][1]}) {r['칸']}칸 {vc}", fill='black', font=vis.FT)
        allh = np.concatenate([p[1] for p in profs]) if profs else np.array([0, 1])
        lo, hi = allh.min()-1, allh.max()+1; sc = min(150/(hi-lo), 6)
        cols = [(200, 30, 30), (30, 120, 30), (30, 30, 200), (180, 120, 0), (120, 0, 160)]
        for i, (offs, h, rd, ar, h0) in enumerate(profs):
            pts = [(30+(o+24)*5, 195-(v-lo)*sc) for o, v in zip(offs, h)]
            d_.line(pts, fill=cols[i], width=2)
            for o, v, q in zip(offs, h, rd):
                if q: d_.rectangle([30+(o+24)*5-1, 195-(v-lo)*sc-1, 30+(o+24)*5+1, 195-(v-lo)*sc+1], fill=(255, 170, 0))
        d_.text((3, 180), f'{lo:.0f}', fill='gray', font=vis.FT); d_.text((3, 25), f'{hi:.0f}', fill='gray', font=vis.FT)
        tiles.append(im)
json.dump(out, open(HERE/'ana16c.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
nb = [r for r in out if r['둑']]
print('둑 판정', len(nb), '/', len(out), '칸', sum(r['칸'] for r in nb))
for r in nb: print(r['번호'], r['칸'], r['가운데'], r['둑높이_평균'], r['단면판정'])
cols = 6; img = Image.new('RGB', (cols*305, ((len(tiles)+cols-1)//cols)*215+30), 'white')
for i, t in enumerate(tiles): img.paste(t, ((i % cols)*305, 30+(i//cols)*215))
ImageDraw.Draw(img).text((6, 6), '16 둑 후보 단면(길에 수직 ±24칸, 가로 1칸=5px, 주황 점 = 길 칸). 색 = 길 따라 다섯 곳', fill='black', font=vis.FS)
img.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_16_단면모음.png'); print('그림 끝')
