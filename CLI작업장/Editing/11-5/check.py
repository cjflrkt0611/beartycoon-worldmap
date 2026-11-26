r"""11-5 적용 뒤 검사·그림(읽기만): python -I -X utf8 -B check.py [nopic]
 1 리전 해시(백업 ↔ 지금): 바뀐 리전 = 적용 기록, 동굴 리전 r.8.3·r.10.4 그대로
 2 다리 5곳 상자 블록 변경 0, 동굴② 잠금 상자 변경 0
 3 물: 새 물(원천) 칸 옆·아래 빈칸 0(폭포 기둥 제외)
 4 뜬 잎(통나무 6칸 안 없음) 새로 생긴 것, 공중에 뜬 흙·돌 덩어리
 5 돌기둥 단면 원형도(0.85 미만이어야), 꼭대기 높이
 6 그림: 위에서 본 전/후, 눈높이 4자리 전/후 → Preview/11-5/"""
import sys, json, hashlib, importlib.util, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
spec = importlib.util.spec_from_file_location('gg', WS / 'Source/09-2_그림.py'); gg = importlib.util.module_from_spec(spec); spec.loader.exec_module(gg)
io = gg.io
gg.OUT = WS / 'Preview/11-5'
BK = WS / '백업/11-5'; RG = WS / '월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
R = {}
# 1 해시
R['리전'] = {}
for f in sorted(BK.glob('r.*.mca')):
    a = hashlib.sha256(f.read_bytes()).hexdigest(); b = hashlib.sha256((RG / f.name).read_bytes()).hexdigest()
    R['리전'][f.name] = '바뀜' if a != b else '그대로'
print(R['리전'])
N = io.REG.names
def lut(fn): return np.array([fn(n) for n in io.REG.names], bool)
# 2 다리·동굴 상자
BOX = {'다리 북서': (4769, 1556, 4781, 1684), '다리 남': (5049, 2002, 5061, 2102), '다리 동': (5348, 1636, 5360, 1733), '다리 남동': (5270, 1918, 5286, 2099), '다리 서': (4697, 1888, 4733, 1900),
       '동굴② 잠금': (5300, 2100, 5620, 2300)}
R['상자변경'] = {}
for k, (x1, z1, x2, z2) in BOX.items():
    a, X0, Z0 = gg.load(BK, x1, z1, x2 - x1 + 1, z2 - z1 + 1, 40, 320); b, _, _ = gg.load(RG, x1, z1, x2 - x1 + 1, z2 - z1 + 1, 40, 320)
    R['상자변경'][k] = int((a != b).sum()); del a, b
print(R['상자변경'])
# 3·4 호수 둘레 상자
x1, z1, x2, z2 = 4780, 1580, 5300, 1990
a, X0, Z0 = gg.load(BK, x1, z1, x2 - x1, z2 - z1, 160, 320); b, _, _ = gg.load(RG, x1, z1, x2 - x1, z2 - z1, 160, 320)
isw = lut(lambda n: n == 'water'); isair = lut(lambda n: n.endswith('air')); islog = lut(lambda n: n.endswith('_log') or n.endswith('_wood')); islf = lut(lambda n: 'leaves' in n)
SRC = io.REG.get('water', level='0')
neww = (b == SRC) & ~isw[a]
leak = np.zeros(b.shape, bool)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1), (0, 1)):          # (0, 1) = 아래 칸
    leak |= neww & isair[np.roll(b, sh, axis=ax)]
leak[:, [0, -1], :] = False; leak[:, :, [0, -1]] = False; leak[0] = False
R['새물칸'] = int(neww.sum()); R['새물 옆·아래 빈칸(새는 곳)'] = int(leak.sum())
def floating_leaves(V):
    lg = islog[V]; lf = islf[V]
    if not lf.any(): return 0
    d = nd.distance_transform_edt(~lg) if lg.any() else np.full(V.shape, 99.0)
    return int((lf & (d > 6)).sum())
R['통나무 6칸 밖 잎(전→후)'] = [floating_leaves(a), floating_leaves(b)]
solid = ~isair[b] & ~isw[b]
lab, n = nd.label(solid, structure=np.ones((3, 3, 3), bool)); sz = np.bincount(lab.ravel()); sz[0] = 0
big = np.argmax(sz)
fl = (sz > 0) & (sz <= 200); fl[big] = False
solid0 = ~isair[a] & ~isw[a]; lab0, n0 = nd.label(solid0, structure=np.ones((3, 3, 3), bool)); sz0 = np.bincount(lab0.ravel()); sz0[0] = 0
R['뜬 덩어리 2–200칸(전→후)'] = [int(((sz0 >= 2) & (sz0 <= 200)).sum()), int(((sz >= 2) & (sz <= 200)).sum())]
lz_ = []
for i in np.nonzero((sz >= 2) & (sz <= 200))[0][:40]:
    yy, zz, xx = np.nonzero(lab == i)
    lz_.append(dict(자리=[int(xx.mean() + X0), int(yy.mean() + 160), int(zz.mean() + Z0)], 칸=int(sz[i]), 재질=sorted({io.REG.names[int(v)] for v in b[yy, zz, xx]})[:3]))
R['뜬 덩어리 목록(후)'] = lz_
lk = np.nonzero(leak)
R['새는 곳 예'] = [[int(lk[2][k] + X0), int(lk[0][k] + 160), int(lk[1][k] + Z0)] for k in range(0, len(lk[0]), max(1, len(lk[0]) // 10))][:10]
# 수면 확인
ys = np.nonzero(neww.any((1, 2)))[0]
R['새물 높이'] = [int(ys.min() + 160), int(ys.max() + 160)] if len(ys) else None
del a, b, lab, lab0, solid, solid0
# 5 돌기둥
x1, z1 = 5420, 1420
b, X0, Z0 = gg.load(RG, x1, z1, 90, 90, 200, 320)
isw = lut(lambda n: n == 'water'); isair = lut(lambda n: n.endswith('air'))
st = ~isair[b] & ~isw[b]
SEC = {}
for y in (240, 255, 270, 285, 295):
    m = st[y - 200]; m = nd.binary_fill_holes(m)
    lab_, _ = nd.label(m); s_ = np.bincount(lab_.ravel()); s_[0] = 0; m = lab_ == np.argmax(s_)
    A_ = m.sum(); P_ = (m & ~nd.binary_erosion(m)).sum()
    SEC[y] = dict(넓이=int(A_), 원형도=round(float(4 * math.pi * A_ / max(P_, 1) ** 2 * (math.pi / 4) ** -2 / 4), 2) if A_ else None)
    # 원형도(격자 둘레 보정 대신): 넓이 / (최대 반지름 원 넓이)
    zz, xx = np.nonzero(m)
    if A_:
        cz, cx = zz.mean(), xx.mean(); rmax = np.hypot(zz - cz, xx - cx).max()
        SEC[y]['넓이/외접원'] = round(float(A_ / (math.pi * rmax * rmax)), 2)
ytop = int(np.nonzero(st.any((1, 2)))[0].max() + 200)
R['돌기둥'] = dict(단면=SEC, 꼭대기=ytop)
del b, st
(WS / 'QA/11-5/검사.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(R, ensure_ascii=False, default=str))
if 'nopic' in sys.argv: sys.exit()
# 6 그림
gg.pair_title = None
def pair(a_, b_, title, fn):
    from PIL import Image, ImageDraw, ImageFont
    W = a_.width + b_.width + 30; H = max(a_.height, b_.height) + 50
    c = Image.new('RGB', (W, H), (250, 250, 250)); d = ImageDraw.Draw(c)
    try: ft = ImageFont.truetype('malgun.ttf', 18)
    except Exception: ft = None
    d.text((10, 8), title + '   (왼쪽: 전 / 오른쪽: 후)', fill=(0, 0, 0), font=ft)
    c.paste(a_, (10, 40)); c.paste(b_, (a_.width + 20, 40)); c.save(gg.OUT / fn); print('그림', fn)
ims = []
for base in (BK, RG):
    V, X0, Z0 = gg.load(base, 4650, 1380, 960, 960, 150, 320)
    ims.append(gg.top_img(V, 2)); del V
pair(ims[0], ims[1], '바람 고원 위에서 본 지도 X4650–5610 Z1380–2340 (1px=2칸)', '바람고원_위_전후.png')
CAMS = [('호수_남쪽다리끝에서북쪽', (4860, 1580, 400, 440), (5055, 246, 1985, 180, 8)),
        ('호수_서쪽물가에서동쪽', (4760, 1600, 440, 400), (4800, 248, 1800, 270, 10)),
        ('돌기둥_남서에서', (5300, 1360, 300, 320), (5360, 244, 1600, 220, -6)),
        ('돌기둥_가까이', (5380, 1380, 180, 200), (5410, 238, 1540, 215, -18)),
        ('북쪽폭포_아래서', (5060, 1440, 180, 160), (5143, 128, 1492, 0, -28)),
        ('남서폭포_아래서', (4660, 1920, 180, 170), (4742, 96, 2052, 180, -30)),
        ('계단밭_남쪽고원', (4920, 2120, 200, 200), (5013, 236, 2150, 0, 22))]
for nm_, (x0, z0, w, h), (cx, cy, cz, yw, pt) in CAMS:
    pics = []
    for base in (BK, RG):
        V, X0, Z0 = gg.load(base, x0, z0, w, h, 60, 320)
        pics.append(gg.eye_img(V, X0, 60, Z0, (cx, cy, cz), yw, pt, far=260)); del V
    pair(pics[0], pics[1], f'{nm_} /tp {cx} {cy} {cz} 방향 {yw} {pt}', f'눈높이_{nm_}.png')
