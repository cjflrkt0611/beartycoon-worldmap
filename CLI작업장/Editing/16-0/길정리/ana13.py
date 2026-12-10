"""13 흙길 전수 조사(판독 자료로 개관): 지역 상자·둘레 재질별 칸 수, 잔디 아닌 지면 위 후보. 출력 ana13.json, 그림 길정리_13_흙길지도.png"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM, vis
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = [str(n) for n in D['gnames']]; bn = [str(n) for n in D['bnames']]
G = D['G']; GB = D['GB']; W = D['W']; ART = D['ART']; BI = D['BI']
P = np.load(HERE/'흙길.npz')['P']
surf = P[:, 1] == P[:, 5]
snowb = np.array([n.split(':')[-1].startswith(CM.SNOWY_B) for n in bn] + [False])
gcls = np.array([CM.cls_of(n, False) for n in gn] + [7]); gcls_s = np.array([CM.cls_of(n, True) for n in gn] + [7])
ROADN = {'dirt_path', 'mud_brick_slab', 'mud_bricks'}
isroad = np.array([n in ROADN for n in gn] + [False])
LOB = CM.lobby_inside(G, OX, OZ)
R = 5
rows = []
for k in range(len(P)):
    x, y, z = int(P[k, 0]), int(P[k, 1]), int(P[k, 2])
    i, j = z-OZ, x-OX
    box = CM.box_of(x, z)
    if box is None and LOB[i, j]: box = '로비 마을 안'
    if box is None:
        if CM.ENTRY_W[0] <= x <= CM.ENTRY_W[2] and CM.ENTRY_W[1] <= z <= CM.ENTRY_W[3]: box = '로비 서쪽 진입로(내 몫)'
        elif CM.ENTRY_NE[0] <= x <= CM.ENTRY_NE[2] and CM.ENTRY_NE[1] <= z <= CM.ENTRY_NE[3]: box = '로비 북동 진입로(내 몫)'
        else: box = '밖'
    gb = GB[i-R:i+R+1, j-R:j+R+1]; g = G[i-R:i+R+1, j-R:j+R+1]; w = W[i-R:i+R+1, j-R:j+R+1]; a = ART[i-R:i+R+1, j-R:j+R+1]; b = BI[i-R:i+R+1, j-R:j+R+1]
    ok = (gb >= 0) & ~isroad[gb] & ~a & ~(w > g)
    sn = snowb[np.where(b >= 0, b, -1)]
    c = np.where(sn, gcls_s[gb], gcls[gb])[ok]
    cnt = np.bincount(c, minlength=8) if c.size else np.zeros(8, int)
    sb = snowb[BI[i, j]] if BI[i, j] >= 0 else False
    rows.append((x, y, z, box, int(surf[k]), *cnt.tolist(), int(ok.sum()), int(sb)))
A = np.array([r[4:] for r in rows]); boxes = np.array([r[3] for r in rows])
cnt = A[:, 1:9].astype(float); tot = np.maximum(cnt.sum(1), 1)
fr = cnt/tot[:, None]
green = fr[:, 0]+fr[:, 1]
dom = np.argmax(cnt, 1)
nongrass = (green < 0.5) & (cnt.sum(1) >= 5)
nodata = cnt.sum(1) < 5
st = collections.OrderedDict()
for bx in ['밖', '로비 서쪽 진입로(내 몫)', '로비 북동 진입로(내 몫)', '로비 마을 안'] + [b[0] for b in CM.BOXES]:
    m = boxes == bx
    st[bx] = dict(칸=int(m.sum()), 잔디_숲흙_위=int((m & ~nongrass & ~nodata).sum()), 둘레자료부족=int((m & nodata).sum()),
                  잔디아닌_지면위=int((m & nongrass).sum()), 잔디아닌_주재질={CM.CLS[c]: int((m & nongrass & (dom == c)).sum()) for c in range(8) if (m & nongrass & (dom == c)).any()})
print(json.dumps(st, ensure_ascii=False, indent=1))
json.dump(dict(상자별=st), open(HERE/'ana13.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'ana13.npz', xyz=np.array([r[:3] for r in rows]), box=boxes, cnt=cnt.astype(np.int32), nongrass=nongrass, nodata=nodata, dom=dom)
# 밖 후보 덩어리
m = (boxes == '밖') & nongrass
xs, zs = A[:, 0], A[:, 0]
pts = np.array([r[:3] for r in rows])[m]
grid = np.zeros((6000//8+1, 6000//8+1), bool)
for x, y, z in pts: grid[z//8, x//8] = True
lab, n = nd.label(nd.binary_dilation(grid, iterations=2))
cl = collections.defaultdict(list)
for (x, y, z), d in zip(pts, dom[m]): cl[lab[z//8, x//8]].append((x, z, d))
print('밖 후보 덩어리', n)
for k, v in sorted(cl.items(), key=lambda t: -len(t[1])):
    v = np.array(v); print(k, len(v), 'x', v[:, 0].min(), v[:, 0].max(), 'z', v[:, 1].min(), v[:, 1].max(), collections.Counter(CM.CLS[d] for d in v[:, 2]).most_common(3))
# 그림: 전체 맵 1/4 축척, 흙길 색 = 상자/재질
k = 4
Gs = G[OZ*-1:OZ*-1+6000:k, -OX:-OX+6000:k]
GBs = GB[-OZ:-OZ+6000:k, -OX:-OX+6000:k]; Ws = W[-OZ:-OZ+6000:k, -OX:-OX+6000:k]
img = vis.table(gn)[GBs]*vis.shade(Gs/2)[..., None]*0.55+255*0.45*0.6
img[Ws > Gs] = (150, 180, 230)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
COL = {'잔디': (255, 150, 0), '다른': (90, 90, 90)}
for (x, y, z), bx, ng, nd_ in zip(pts_all := np.array([r[:3] for r in rows]), boxes, nongrass, nodata):
    if bx != '밖' and not bx.startswith('로비 서') and not bx.startswith('로비 북'): c = (120, 60, 160)
    elif ng: c = (230, 0, 0)
    else: c = (255, 150, 0)
    im.putpixel((int(x)//k, int(z)//k), c)
for nm, a, b, c, d in CM.BOXES + [('로비 고원(마을 안 = 벼랑 안 Y150↑)', *CM.LOBBY_BOX)]:
    dr.rectangle([a//k, b//k, c//k, d//k], outline=(120, 60, 160), width=2); dr.text((a//k+4, b//k+2), nm, fill=(80, 20, 120), font=vis.FS)
dr.text((10, 10), '흙길 전수(16-0 13): 주황 = 상자 밖 잔디·숲흙 위(그대로), 빨강 = 상자 밖 잔디 아닌 지면 위(바꿀 후보), 보라 = 다른 작업자 상자 안(목록만)', fill='black', font=vis.FS)
im.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_13_흙길지도.png'); print('그림 끝')
