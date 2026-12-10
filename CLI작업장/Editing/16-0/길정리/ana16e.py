"""16 길 기록과 상관없이 맵 전체 '좁고 길게 솟은 띠' 찾기(옛 설계 둑·길 언덕 후보).
 TH = 땅 − 오프닝(15칸), TH2 = 땅 − 오프닝(31칸). 띠 = TH≥2, 길쭉함(주축/부축 ≥4), 길이 ≥30, 윗면 평평(띠 안 높이 표준편차/길이 작음 아님 — 윗면 가로 기울기 작음).
 다른 작업자 상자·로비 마을 안·인공 둘레·물가 뺌. 출력 ana16e.json, 그림 길정리_16_띠모음.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM, vis
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
G = D['G'].astype(np.float32); W = D['W']; ART = D['ART']; TR = D['TR']
A = np.load(HERE/'ana16.npz'); ROAD = A['ROAD']; other = A['other']; TH = A['TH'].astype(np.float32)
wet = W > G
artd = nd.binary_dilation(ART, iterations=3)
Gm = np.where(wet, W, G).astype(np.float32); Gm[G < -900] = -64
lowfill = nd.minimum_filter(Gm, size=9); G2 = np.where(artd, lowfill, Gm)
TH31 = G2 - nd.grey_opening(G2, size=(31, 31))
M = (TH >= 2) & ~artd & ~wet & ~other & (G > 62)
M = nd.binary_opening(M, np.ones((2, 2)))
lab, n = nd.label(M, structure=np.ones((3, 3)))
objs = nd.find_objects(lab)
gy, gx = np.gradient(G2)
rows = []
for k, s in enumerate(objs, 1):
    mm = lab[s] == k; c = int(mm.sum())
    if c < 60: continue
    zz, xx = np.nonzero(mm); X = xx+s[1].start+OX; Z = zz+s[0].start+OZ
    P = np.stack([X, Z], 1).astype(float); cc = P.mean(0); _, sv, vt = np.linalg.svd(P-cc, full_matrices=False)
    el = sv[0]/max(sv[1], 1e-3)
    t = (P-cc)@vt[0]; ln = t.max()-t.min()+1; wd = c/ln
    if el < 3.5 or ln < 30: continue
    th = TH[s][mm]
    # 윗면 가로 기울기(주축에 수직 방향 기울기)
    nrm = np.array([-vt[0][1], vt[0][0]])
    cross = np.abs(gx[s][mm]*nrm[0]+gy[s][mm]*nrm[1])
    road = float(nd.binary_dilation(ROAD, iterations=3)[s][mm].mean())
    cx, cz = int(np.median(X)), int(np.median(Z))
    rows.append(dict(번호=k, 칸=c, 길이=round(float(ln)), 폭=round(float(wd), 1), 길쭉=round(float(el), 1), 가운데=[cx, cz], x0=int(X.min()), x1=int(X.max()), z0=int(Z.min()), z1=int(Z.max()),
                     솟음_평균=round(float(th.mean()), 2), 솟음_최대=float(th.max()), 솟음31_평균=round(float(TH31[s][mm].mean()), 2), 윗면가로기울기=round(float(np.median(cross)), 2),
                     길겹침=round(road, 2), 나무=round(float(TR[s][mm].mean()), 2)))
rows.sort(key=lambda r: -r['칸']*min(r['솟음_평균'], 6))
print('띠', len(rows))
for r in rows[:50]: print(r['번호'], r['칸'], '길이', r['길이'], '폭', r['폭'], '길쭉', r['길쭉'], r['가운데'], '솟음', r['솟음_평균'], r['솟음_최대'], '31', r['솟음31_평균'], '가로기울기', r['윗면가로기울기'], '길', r['길겹침'], '나무', r['나무'])
json.dump(rows, open(HERE/'ana16e.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
tiles = []
for r in rows[:30]:
    cx, cz = r['가운데']; R_ = int(min(max(45, r['길이']*0.6+15), 130)); x0, z0 = cx-R_, cz-R_
    sl = (slice(z0-OZ, z0-OZ+2*R_), slice(x0-OX, x0-OX+2*R_))
    g = G[sl]; lo, hi = np.percentile(g, 2), np.percentile(g, 99.5); t_ = np.clip((g-lo)/(hi-lo+1e-6), 0, 1)
    img = np.stack([60+170*t_, 110+120*t_, 60+150*t_], -1)*vis.shade(g)[..., None]
    cont = (np.floor(g) != np.floor(np.roll(g, 1, 0))) | (np.floor(g) != np.floor(np.roll(g, 1, 1))); img[cont] *= 0.8
    img[wet[sl]] = (63, 118, 228); img[ROAD[sl]] = img[ROAD[sl]]*0.5+np.array([255, 200, 80])*0.5
    mm = (lab[sl] == r['번호']); img[mm] = img[mm]*0.4+np.array([230, 30, 30])*0.6; img[ART[sl]] = (180, 60, 180)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((260, 260), Image.NEAREST)
    cv = Image.new('RGB', (260, 300), 'white'); cv.paste(im, (0, 40)); d = ImageDraw.Draw(cv)
    d.text((3, 2), f"#{r['번호']} ({cx},{cz}) 길이{r['길이']} 폭{r['폭']}", fill='black', font=vis.FT); d.text((3, 18), f"솟음 {r['솟음_평균']}/{r['솟음_최대']:.0f} 길{r['길겹침']} 나무{r['나무']} 창{2*R_}", fill='black', font=vis.FT)
    tiles.append(cv)
cols = 6; out = Image.new('RGB', (cols*265, ((len(tiles)+cols-1)//cols)*305+30), 'white')
for i, t_ in enumerate(tiles): out.paste(t_, ((i % cols)*265, 30+(i//cols)*305))
ImageDraw.Draw(out).text((6, 6), '16 맵 전체 좁고 길게 솟은 띠(빨강), 노랑 = 옛·지금 길, 보라 = 인공, 등고선 1칸', fill='black', font=vis.FS)
out.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_16_띠모음.png'); print('그림 끝')
