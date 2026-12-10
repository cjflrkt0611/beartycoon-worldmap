"""15-2 엘프 가지 정본 검토 6 (읽기만): 위 그림.
- 전체: 바뀐 양(빨강 = 올림, 진할수록 많이) + 지킬 곳(PROT) 테두리 파랑, 후 지면 음영(햇빛 두 방향 평균) 전/후.
- 가지마다 확대: 후 지면 음영(나무 뺀 자연 지면) 전/후 + 바뀐 양.
- 곧은 테두리 재기: 바뀐 곳 가장자리가 x·z 축으로 16칸 넘게 곧게 이어진 길이, 대각선 곧은 줄."""
import sys, json, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
HERE = Path(__file__).parent
D = np.load(WS/'Editing/15-2/지형2/가지/설계.npz'); G, NEW, PROT = D['G'], D['NEW'], D['PROT']; BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = G.shape
C1 = np.load(HERE/'k1_열.npz'); TA, TB = C1['TA'], C1['TB']; RX0, RZ0 = [int(v) for v in C1['origin']]
ox, oz = BX0-RX0, BZ0-RZ0; wx = min(SX, TA.shape[1]-ox)
GA = G.astype(float).copy(); GB = G.astype(float).copy()
GA[:, :wx] = TA[oz:oz+SZ, ox:ox+wx]; GB[:, :wx] = TB[oz:oz+SZ, ox:ox+wx]
bad = GA < -500; GA[bad] = G[bad]; GB[bad] = G[bad]
def shade(Hm):
    gx = np.gradient(Hm, axis=1); gz = np.gradient(Hm, axis=0)
    n = np.dstack([-gx, np.ones_like(gx), -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    out = 0
    for s in (np.array([-0.5, 0.75, -0.45]), np.array([0.5, 0.75, 0.3])):
        s = s/np.linalg.norm(s); out = out+np.clip((n*s).sum(2), 0, 1)
    return np.clip(out/2*1.25, 0, 1)
def gray(Hm, band=True):
    v = shade(Hm)*215+30
    if band: v = v-((Hm.astype(int) % 10) == 0)*25
    return np.clip(v, 0, 255).astype(np.uint8)
dl = GA-GB
def delta_img(sl):
    base = gray(GA[sl], False).astype(float)
    pos = np.clip(dl[sl]/60, 0, 1)
    img = np.dstack([base, base, base])
    img[..., 0] = np.clip(base*(1-pos)+255*pos, 0, 255); img[..., 1] = base*(1-0.7*pos); img[..., 2] = base*(1-0.7*pos)
    edge = PROT[sl] & ~nd.binary_erosion(PROT[sl])
    img[edge] = (40, 90, 255)
    return Image.fromarray(img.astype(np.uint8))
full = (slice(0, SZ), slice(0, SX))
delta_img(full).save(HERE/'위_바뀐양_지킬곳.png')
Image.fromarray(gray(GB)).save(HERE/'위_지면_전.png'); Image.fromarray(gray(GA)).save(HERE/'위_지면_후.png')
WIN = {'가지50': (1060, 3040, 1340, 3330), '가지215': (470, 2410, 780, 2760), '가지310': (1060, 2400, 1340, 2700)}
for nm, (a, b, c, d) in WIN.items():
    sl = (slice(b-BZ0, d-BZ0), slice(a-BX0, c-BX0)); s = 2
    ims = [Image.fromarray(gray(GB[sl])), Image.fromarray(gray(GA[sl])), delta_img(sl)]
    ims = [im.resize((im.width*s, im.height*s), Image.NEAREST) for im in ims]
    o = Image.new('RGB', (ims[0].width*3+24, ims[0].height+20), (255, 255, 255))
    dr = ImageDraw.Draw(o)
    for i, im in enumerate(ims): o.paste(im.convert('RGB'), (i*(im.width+12), 20))
    dr.text((4, 2), f'{nm}  x{a}-{c} z{b}-{d}  (left: before / mid: after / right: raised amount red, PROT blue)  N=up', fill=(0, 0, 0))
    o.save(HERE/f'위_{nm}_전후.png')
# 곧은 테두리(바뀐 곳 가장자리)
CH = np.abs(dl) > 0
edge = CH & ~nd.binary_erosion(CH, np.ones((3, 3), bool))
st = {}
def runs(m):
    tot = 0; longest = 0
    for ax in (0, 1):
        stc = np.zeros((3, 3), int)
        if ax == 0: stc[:, 1] = 1
        else: stc[1, :] = 1
        lab, k = nd.label(m, stc)
        if k: sz = np.bincount(lab.ravel())[1:]; tot += int(sz[sz >= 16].sum()); longest = max(longest, int(sz.max()))
    # 대각선
    for flip in (False, True):
        mm = m[:, ::-1] if flip else m
        lab, k = nd.label(mm, np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]))
        if k: sz = np.bincount(lab.ravel())[1:]; tot += int(sz[sz >= 16].sum()); longest = max(longest, int(sz.max()))
    return tot, longest
st['바뀐곳_가장자리칸'] = int(edge.sum()); st['가장자리_곧은16이상칸, 가장긴줄'] = runs(edge)
# 높이 차 1칸 이상인 바뀐 곳 둘레 3칸↑ 턱이 축 방향으로 곧게(지난 검토와 같은 재기)
def straight(Hm, zone):
    n = 0
    for ax in (0, 1):
        dd = np.abs(np.diff(Hm, axis=ax)) >= 3
        z_ = zone[1:] if ax == 0 else zone[:, 1:]
        dd &= z_
        lab, k = nd.label(dd, np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]) if ax == 0 else np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))
        if k: sz = np.bincount(lab.ravel())[1:]; n += int(sz[sz >= 16].sum())
    return n
Z9 = nd.binary_dilation(CH, np.ones((9, 9), bool))
st['곧은턱16_전'] = straight(GB, Z9); st['곧은턱16_후'] = straight(GA, Z9)
def contours(Hm, zone, L=24):
    n = 0
    for ax in (0, 1):
        e = (np.diff(Hm, axis=ax) != 0) & (zone[1:] if ax == 0 else zone[:, 1:])
        stc = np.zeros((3, 3), int)
        if ax == 0: stc[1, :] = 1
        else: stc[:, 1] = 1
        lab, k = nd.label(e, stc)
        if k: sz = np.bincount(lab.ravel())[1:]; n += int(sz[sz >= L].sum())
    return n
st['곧은등고선24_전'] = contours(GB, CH); st['곧은등고선24_후'] = contours(GA, CH)
# 곧은 가장자리 무리 위치(16칸↑ 곧은 줄)
pos = []
for ax in (0, 1):
    stc = np.zeros((3, 3), int)
    if ax == 0: stc[:, 1] = 1
    else: stc[1, :] = 1
    lab, k = nd.label(edge, stc)
    for i, sl_ in enumerate(nd.find_objects(lab), 1):
        zz, xx = np.nonzero(lab[sl_] == i)
        if len(zz) >= 16: pos.append(dict(축='z방향' if ax == 0 else 'x방향', 길이=len(zz), x=int(xx.mean()+sl_[1].start+BX0), z=int(zz.mean()+sl_[0].start+BZ0),
                                          올림_평균=round(float(dl[zz+sl_[0].start, xx+sl_[1].start].mean()), 1)))
pos.sort(key=lambda p: -p['길이']); st['곧은가장자리_자리'] = pos[:20]
json.dump(st, open(HERE/'k6_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(st, ensure_ascii=False, indent=1))
