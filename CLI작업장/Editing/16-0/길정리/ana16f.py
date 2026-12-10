"""16 윗면이 평평한 좁은 띠(옛 길 바닥 후보)만 골라 확대 그림 + 단면. ana16e.json 에서 윗면가로기울기 ≤0.35, 솟음31 ≤ 8(산 능선 뺌)."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import vis
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
G = D['G'].astype(np.float32); W = D['W']; ART = D['ART']; GB = D['GB']; gn = D['gnames']
A = np.load(HERE/'ana16.npz'); ROAD = A['ROAD']
R = [r for r in json.load(open(HERE/'ana16e.json', encoding='utf8')) if r['윗면가로기울기'] <= 0.35 and r['솟음31_평균'] <= 8]
print(len(R))
for r in R: print(r['번호'], r['칸'], r['가운데'], '길이', r['길이'], '폭', r['폭'], '솟음', r['솟음_평균'], r['솟음_최대'], '가로', r['윗면가로기울기'], '길', r['길겹침'])
tb = vis.table(gn)
tiles = []
for r in R[:24]:
    cx, cz = r['가운데']; R_ = int(min(max(50, r['길이']*0.6+20), 140)); x0, z0 = cx-R_, cz-R_
    sl = (slice(z0-OZ, z0-OZ+2*R_), slice(x0-OX, x0-OX+2*R_))
    g = G[sl]; img = tb[GB[sl]]*vis.shade(g)[..., None]
    cont = (np.floor(g) != np.floor(np.roll(g, 1, 0))) | (np.floor(g) != np.floor(np.roll(g, 1, 1))); img[cont] *= 0.75
    img[(W > G)[sl]] = (63, 118, 228); img[ART[sl]] = (180, 60, 180)
    rr = ROAD[sl]; img[rr & ~nd.binary_erosion(rr)] = (255, 200, 0)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((300, 300), Image.NEAREST)
    cv = Image.new('RGB', (300, 340), 'white'); cv.paste(im, (0, 40)); d = ImageDraw.Draw(cv)
    d.text((3, 2), f"#{r['번호']} ({cx},{cz}) 길이{r['길이']} 폭{r['폭']} 창{2*R_}", fill='black', font=vis.FT); d.text((3, 18), f"솟음 {r['솟음_평균']}/{r['솟음_최대']:.0f} 길겹침{r['길겹침']}", fill='black', font=vis.FT)
    tiles.append(cv)
cols = 6; out = Image.new('RGB', (cols*305, ((len(tiles)+cols-1)//cols)*345+30), 'white')
for i, t_ in enumerate(tiles): out.paste(t_, ((i % cols)*305, 30+(i//cols)*345))
ImageDraw.Draw(out).text((6, 6), '16 윗면 평평한 좁은 띠(옛 길 바닥 후보): 재질 색, 등고선 1칸, 노란 테 = 길 기록', fill='black', font=vis.FS)
out.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_16_평띠모음.png'); print('그림 끝')
