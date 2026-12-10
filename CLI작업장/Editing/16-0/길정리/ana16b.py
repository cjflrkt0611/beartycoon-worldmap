"""16 둑 판정 2단계: 길 칸마다 4방향 쌍(동서·남북·대각 둘)에서 4–8칸 떨어진 양쪽 땅 높이 중앙값을 재고,
둑 높이 EH = max_쌍 min(길−한쪽, 길−다른쪽). EH≥2 인 길 칸이 길 따라 12칸↑ 이어지면 '양쪽 둑', 기록 메움(FILL)이 2↑ 남은 곳은 '한쪽 메움'.
출력 ana16b.npz, ana16b.json, 그림 모음 Preview/16-0/길정리_16_후보모음.png"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM, vis
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = [str(n) for n in D['gnames']]
G = D['G'].astype(np.float32); GB = D['GB']; W = D['W']; ART = D['ART']; TR = D['TR']
A = np.load(HERE/'ana16.npz'); ROAD = A['ROAD']; other = A['other']; bridge_z = A['bridge_z']; REC_FILL = A['REC_FILL']; REC = A['REC']
wet = W > G
Gx = np.where(nd.binary_dilation(ART, iterations=1) | (G < -900), np.nan, np.where(wet, W, G)).astype(np.float32)
# 길 칸 높이 = 그 칸 땅(물 아님)
DIRS = [((0, 1), (0, -1)), ((1, 0), (-1, 0)), ((1, 1), (-1, -1)), ((1, -1), (-1, 1))]
zs, xs = np.nonzero(ROAD & ~wet & ~ART & (G > -900))
h = G[zs, xs]
def side(dz, dx):
    vals = []
    for d in (4, 5, 6, 7, 8):
        zz = np.clip(zs+dz*d, 0, G.shape[0]-1); xx = np.clip(xs+dx*d, 0, G.shape[1]-1)
        v = Gx[zz, xx]; v = np.where(ROAD[zz, xx], np.nan, v); vals.append(v)
    return np.nanmedian(np.stack(vals), 0)
EH = np.full(len(zs), -99.0); ONE = np.full(len(zs), -99.0)
import warnings; warnings.simplefilter('ignore')
for (a, b) in DIRS:
    sa = side(*a); sb = side(*b)
    da = h-sa; db = h-sb
    m = np.fmin(da, db); EH = np.fmax(EH, np.nan_to_num(m, nan=-99))
    ONE = np.fmax(ONE, np.nan_to_num(np.fmax(da, db), nan=-99))
EHm = np.zeros(G.shape, np.float32); EHm[zs, xs] = EH
BANK = np.zeros(G.shape, bool); BANK[zs, xs] = EH >= 2
# 이어짐: 길 따라 덩어리
lab, n = nd.label(nd.binary_closing(BANK, iterations=2) & ROAD, structure=np.ones((3, 3)))
sizes = nd.sum(np.ones_like(lab), lab, index=np.arange(1, n+1))
keep = np.zeros(n+1, bool); keep[1:] = sizes >= 20
BANKC = keep[lab] & BANK
objs = nd.find_objects(lab)
rows = []
for k in np.nonzero(keep)[0]:
    s = objs[k-1]; m = (lab[s] == k) & BANK[s]
    if m.sum() < 12: continue
    zz, xx = np.nonzero(m); X = xx+s[1].start+OX; Z = zz+s[0].start+OZ
    eh = EHm[s][m]
    cx, cz = int(np.median(X)), int(np.median(Z))
    rows.append(dict(번호=int(k), 칸=int(m.sum()), x0=int(X.min()), x1=int(X.max()), z0=int(Z.min()), z1=int(Z.max()), 가운데=[cx, cz],
                     둑높이_평균=round(float(eh.mean()), 2), 둑높이_최대=float(eh.max()), 기록올림=int((REC[s] & m).sum()),
                     다른상자_마을=round(float(other[s][m].mean()), 2), 다리둘레=round(float(bridge_z[s][m].mean()), 2), 상자=CM.box_of(cx, cz)))
rows.sort(key=lambda r: -r['칸']*min(r['둑높이_평균'], 6))
mine = [r for r in rows if r['다른상자_마을'] < 0.5 and r['다리둘레'] < 0.5 and r['둑높이_최대'] <= 14]
print('양쪽 둑 덩어리', len(rows), '내 몫', len(mine), '칸', sum(r['칸'] for r in mine))
for r in mine: print(r['번호'], r['칸'], f"x{r['x0']}-{r['x1']} z{r['z0']}-{r['z1']}", '평균', r['둑높이_평균'], '최대', r['둑높이_최대'], '기록', r['기록올림'])
print('뺀 것(상자·마을·다리·탑)')
for r in rows:
    if r not in mine: print(' ', r['번호'], r['칸'], f"x{r['x0']}-{r['x1']} z{r['z0']}-{r['z1']}", r['둑높이_평균'], r['상자'], r['다른상자_마을'], r['다리둘레'])
json.dump(dict(내몫=mine, 전체=rows), open(HERE/'ana16b.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
np.savez_compressed(HERE/'ana16b.npz', EH=EHm.astype(np.float16), BANK=BANK, BANKC=BANKC, origin=np.array([OX, OZ]))
# 그림 모음: 내 몫 위 24개
tiles = []
for r in mine[:24]:
    cx, cz = r['가운데']; R_ = max(40, (max(r['x1']-r['x0'], r['z1']-r['z0'])//2)+20); R_ = min(R_, 110)
    x0, z0 = cx-R_, cz-R_
    sl = (slice(z0-OZ, z0-OZ+2*R_), slice(x0-OX, x0-OX+2*R_))
    g = G[sl]; lo, hi = np.percentile(g, 2), np.percentile(g, 99.5); t = np.clip((g-lo)/(hi-lo+1e-6), 0, 1)
    img = np.stack([60+170*t, 110+120*t, 60+150*t], -1)*vis.shade(g)[..., None]
    cont = (np.floor(g) != np.floor(np.roll(g, 1, 0))) | (np.floor(g) != np.floor(np.roll(g, 1, 1))); img[cont] *= 0.8
    img[wet[sl]] = (63, 118, 228); img[ROAD[sl]] = img[ROAD[sl]]*0.5+np.array([255, 200, 80])*0.5
    img[BANKC[sl]] = (230, 30, 30); img[ART[sl]] = (180, 60, 180)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((260, 260), Image.NEAREST)
    c = Image.new('RGB', (260, 300), 'white'); c.paste(im, (0, 40)); d = ImageDraw.Draw(c)
    d.text((3, 2), f"#{r['번호']} ({cx},{cz}) {r['칸']}칸", fill='black', font=vis.FT); d.text((3, 18), f"둑 평균 {r['둑높이_평균']} 최대 {r['둑높이_최대']:.0f}, 폭 {2*R_}칸", fill='black', font=vis.FT)
    tiles.append(c)
cols = 6; out = Image.new('RGB', (cols*265, ((len(tiles)+cols-1)//cols)*305+30), 'white')
for i, t in enumerate(tiles): out.paste(t, ((i % cols)*265, 30+(i//cols)*305))
ImageDraw.Draw(out).text((6, 6), '16 둑 후보(내 몫): 빨강 = 양옆보다 2칸↑ 높은 길 칸, 노랑 = 길, 보라 = 인공, 등고선 1칸', fill='black', font=vis.FS)
out.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_16_후보모음.png'); print('그림 끝')
