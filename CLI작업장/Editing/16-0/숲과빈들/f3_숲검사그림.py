"""19-5 고원 밑 숲: 칸 목록을 정본 위에 얹어 검사 + 그림(읽기만).
검사: 전 대조, 새 잎 persistent, 줄기 없는 잎·뜬 잎(새로), 밑동 받침, 지킬 곳(A–D+8·설치상자+8·흙길·인공·물·폭포 입구·Y175↑) 닿은 칸, 자작.
그림: Preview/16-0/숲과빈들_고원밑숲_위.png(전/후), _눈높이.png(같은 자리 전/후 3쌍)"""
import sys, json, math, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\숲과빈들')
sys.path.append(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
import v0_눈높이 as Vr
io, L = C.io, C.L
def pstate(s):
    s = s.strip()
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(s)
cells = json.load(open(C.HERE/'고원밑숲_칸.json', encoding='utf8'))['칸']
ks = sorted({c['전'] for c in cells} | {c['후'] for c in cells}); kid = {k: pstate(k) for k in ks}
X = np.array([c['x'] for c in cells]); Y = np.array([c['y'] for c in cells]); Z = np.array([c['z'] for c in cells])
A0 = np.array([kid[c['전']] for c in cells]); A1 = np.array([kid[c['후']] for c in cells])
m = np.load(C.HERE/'무리.npz'); MX0, MZ0 = [int(v) for v in m['origin']]; ABCD8 = m['ABCD8']; PLAT = m['PLAT']
d = C.load('바람'); SZ, SX = d['G'].shape
BOX8, _ = C.box_mask(MX0, MZ0, SZ, SX, 8)
ZZ, XX = np.mgrid[MZ0:MZ0+SZ, MX0:MX0+SX]
FALL30 = np.hypot(XX-C.M2[0], ZZ-C.M2[2]) < 30
li, lj = Z-MZ0, X-MX0
st = collections.OrderedDict()
st['칸'] = len(cells); st['리전'] = sorted({f'r.{a}.{b}.mca' for a, b in zip(X >> 9, Z >> 9)})
st['자작'] = int(sum('birch' in c['후'] for c in cells))
st['닿음_고원밑ABCD+8'] = int(ABCD8[li, lj].sum()); st['닿음_설치상자+8'] = int(BOX8[li, lj].sum())
st['닿음_흙길열'] = int(d['PATH'][li, lj].sum()); st['닿음_인공열'] = int(d['ART'][li, lj].sum()); st['닿음_물열'] = int(d['WAT'][li, lj].sum())
st['닿음_폭포입구30'] = int(FALL30[li, lj].sum()); st['Y175이상'] = int((Y >= 175).sum()); st['닿음_고원윗면열'] = int(PLAT[li, lj].sum())
names = io.REG.names
leafnew = np.array([names[a].endswith('_leaves') for a in A1])
st['새잎'] = int(leafnew.sum()); st['새잎_persistent아님'] = int(sum(1 for a, l in zip(A1, leafnew) if l and io.REG.props[a].get('persistent') != 'true'))
st['전_물'] = int(sum(names[a] in ('water', 'lava') for a in A0)); st['전_땅막음'] = int(sum(names[a] not in ('air', 'cave_air') and not names[a].endswith('_leaves') and names[a] not in C.__dict__.get('X', ()) and names[a] in ('grass_block', 'dirt', 'stone', 'andesite', 'gravel', 'snow_block', 'podzol', 'coarse_dirt') for a in A0))
st['전블록'] = collections.Counter(names[a] for a in A0).most_common(8); st['후블록'] = collections.Counter(names[a] for a in A1).most_common(8)
# 정본 위에 얹어 검사(128 창)
WIN, MG = 128, 12
tiles = sorted({(int(x)//WIN*WIN, int(z)//WIN*WIN) for x, z in zip(X, Z)})
mism = 0; orph = 0; flo = 0; nobase = 0; TOPC = {}
import importlib.util
spec = importlib.util.spec_from_file_location('s3', C.WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
grp = collections.defaultdict(list)
for i in range(len(X)): grp[(int(X[i])//WIN*WIN, int(Z[i])//WIN*WIN)].append(i)
pl = json.load(open(C.HERE/'고원밑숲_심기수치.json', encoding='utf8'))['그루']
NEWTOP = np.full((SZ, SX), -1, np.int32); NEWTOPY = np.full((SZ, SX), -999, np.int32)
for (wx, wz) in tiles:
    V0, (X0, Z0) = L.read_box(wx-MG, wz-MG, wx+WIN+MG-1, wz+WIN+MG-1); HY, HZ, HX = V0.shape
    V1 = V0.copy()
    sel = [i for x0_ in (wx-WIN, wx, wx+WIN) for z0_ in (wz-WIN, wz, wz+WIN) for i in grp.get((x0_, z0_), [])]
    sel = np.array(sel); lx, lz, ly = X[sel]-X0, Z[sel]-Z0, Y[sel]+64
    ok = (lx >= 0) & (lx < HX) & (lz >= 0) & (lz < HZ)
    core = ok & (X[sel] >= wx) & (X[sel] < wx+WIN) & (Z[sel] >= wz) & (Z[sel] < wz+WIN)
    mism += int((V0[ly[core], lz[core], lx[core]] != A0[sel][core]).sum())
    V1[ly[ok], lz[ok], lx[ok]] = A1[sel][ok]
    K = s3.luts()
    newm = np.zeros(V1.shape, bool); newm[ly[ok], lz[ok], lx[ok]] = True
    cm = np.zeros(V1.shape, bool); cm[:, MG:MG+WIN, MG:MG+WIN] = True
    o1 = s3.orphan_leaves(V1, K); f1_ = s3.floating_leaves(V1, K)
    orph += int((o1 & newm & cm).sum()); flo += int((f1_ & newm & cm).sum())
    # 위에서 본 색용: 새 칸 맨 위
    for i in sel[core]:
        a, b = int(Z[i])-MZ0, int(X[i])-MX0
        if Y[i] > NEWTOPY[a, b] and names[A1[i]] != 'air': NEWTOPY[a, b] = Y[i]; NEWTOP[a, b] = A1[i]
    print('검사창', wx, wz, mism, orph, flo, flush=True)
for p in pl:
    pass
CAN = nd.binary_closing(NEWTOP >= 0, np.ones((3, 3), bool)); CE = CAN & ~nd.binary_erosion(CAN)
st['전대조_다름'] = mism; st['새_줄기없는잎'] = orph; st['새_뜬잎'] = flo
inf = json.load(open(C.HERE/'고원밑숲_심기수치.json', encoding='utf8'))
st['그루'] = inf['심은그루']; st['계열'] = inf['계열']; st['크기'] = inf['크기']; st['구역'] = inf['구역']
mi = json.load(open(C.HERE/'무리_수치.json', encoding='utf8'))
st['무리'] = {k: dict(낮은땅=mi[k]['낮은땅'], 숲무리칸=mi[k]['숲무리칸'], 비율=mi[k]['비율'], 무리수=len(mi[k]['무리']), 원형도최대=max(x['원형도'] for x in mi[k]['무리'])) for k in ('가', '라', '다')}
st['밑동배치'] = mi['밑동']
# 무리 테두리 곧은 줄(16칸 곧은 경계, 4방향)
CL = m['CL'] > 0
edge = CL & ~nd.binary_erosion(CL)
def straight(M): return {nm_: int(nd.binary_erosion(M, k).sum()) for nm_, k in (('가로', np.ones((1, 16), bool)), ('세로', np.ones((16, 1), bool)), ('대각', np.eye(16, dtype=bool)), ('반대각', np.eye(16, dtype=bool)[::-1]))}
st['무리테두리_곧은16칸'] = straight(edge)
st['수관테두리_곧은16칸'] = straight(CE)
json.dump(st, open(C.HERE/'고원밑숲_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(st, ensure_ascii=False))
# ---------------- 그림: 위
spec2 = importlib.util.spec_from_file_location('c2', C.WS/'Editing/16-0/설계시안/c0_공통.py'); C2 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(C2)
pal = C2.palette()
dn = d['names']; topcol = np.array([C2.color(n) for n in dn], np.float32)[d['TOPN']]
RGB0 = C2.shade_rgb(topcol, d['G']).astype(np.float32)
RGB0[d['WAT']] = (55, 95, 200)
H1 = np.where(NEWTOPY > -999, NEWTOPY, d['G']).astype(np.float32)
RGB1 = RGB0.copy(); nt = NEWTOP >= 0
RGB1[nt] = pal[NEWTOP[nt]]
RGB1 = C2.shade_rgb(RGB1, H1).astype(np.float32); RGB1[d['WAT'] & ~nt] = (55, 95, 200)
k = 0.5
A = Image.fromarray(RGB0.astype(np.uint8)).resize((int(SX*k), int(SZ*k))); B = Image.fromarray(RGB1.astype(np.uint8)).resize((int(SX*k), int(SZ*k)))
top = Image.new('RGB', (A.size[0]*2+30, A.size[1]+90), 'white'); top.paste(A, (10, 40)); top.paste(B, (A.size[0]+20, 40)); dr = ImageDraw.Draw(top)
dr.text((10, 8), '지금(정본 12/11 14시 판독)', fill='black', font=C.FB); dr.text((A.size[0]+20, 8), f'시안: 숲 무리 {sum(st["무리"][z]["무리수"] for z in st["무리"])}곳, {st["그루"]:,}그루', fill='darkred', font=C.FB)
VIEWS = [('가: 고원 사이 골 남서쪽 들에서 북동쪽 고원 밑 숲을 봄', 4560, 2390, 340),
         ('다: 동쪽 해안 띠 들에서 북쪽 해안 숲을 봄', 5660, 1760, 280),
         ('라: 툰드라 가 눈 들에서 남쪽 중앙 고원 벼랑 밑 숲을 봄', 5000, 1330, 95)]
for off in (10, A.size[0]+20):
    for x in range((MX0//100+1)*100, MX0+SX, 100):
        if x % 200 == 0: dr.text((off+(x-MX0)*k-12, 40), str(x), fill='black', font=C.FS)
    for z in range((MZ0//100+1)*100, MZ0+SZ, 100):
        if z % 200 == 0: dr.text((off+2, 40+(z-MZ0)*k-8), str(z), fill='black', font=C.FS)
    for i_, (t, ex, ez, yaw) in enumerate(VIEWS):
        px, pz = off+(ex-MX0)*k, 40+(ez-MZ0)*k; a = math.radians(yaw)
        dr.ellipse([px-5, pz-5, px+5, pz+5], outline='magenta', width=3); dr.line([px, pz, px+math.cos(a)*35, pz+math.sin(a)*35], fill='magenta', width=3); dr.text((px+6, pz-20), str(i_+1), fill='magenta', font=C.FB)
dr.text((10, A.size[1]+48), '분홍 = 눈높이 그림 자리·방향. 시안은 새 잎·줄기 맨 위 색. 무리는 벼랑 발치(가·라)와 해안 띠(다)에만, 열린 들은 남김(구역 낮은 땅의 20–24%만 숲)', fill='black', font=C.FS)
top.save(C.PV/'숲과빈들_고원밑숲_위.png')
# ---------------- 눈높이
LEAFC = {}
VOXALL = collections.defaultdict(dict)
for i in range(len(X)):
    nmx = names[A1[i]]
    if nmx in ('air', 'cave_air'): continue
    VOXALL[(int(X[i]), int(Y[i]), int(Z[i]))] = tuple(pal[A1[i]])
rows = []
WT = np.where(d['WAT'], d['WTOP'], -999).astype(np.int16)
for i_, (t, ex, ez, yaw) in enumerate(VIEWS):
    gy = int(d['G'][ez-MZ0, ex-MX0]); cam = (ex+0.5, gy+1+1.62, ez+0.5)
    vox = {kk: v for kk, v in VOXALL.items() if math.hypot(kk[0]-ex, kk[2]-ez) < 260}
    a = Vr.render(d['G'], RGB0, WT, (MX0, MZ0), cam, yaw, pitch=-2, VOX=None, size=(900, 480), R=260)
    b = Vr.render(d['G'], RGB0, WT, (MX0, MZ0), cam, yaw, pitch=-2, VOX=vox, size=(900, 480), R=260)
    im = Image.new('RGB', (1820, 530), 'white'); im.paste(a, (0, 45)); im.paste(b, (920, 45)); dd = ImageDraw.Draw(im)
    dd.text((5, 8), f'{i_+1}. 지금 — {t}  (/tp @s {ex} {gy+1} {ez}, 방향 {yaw}°: 동=0 남=90)', fill='black', font=C.FS)
    dd.text((925, 8), f'{i_+1}. 시안(새 나무 {len(vox):,}칸 보임 범위)', fill='darkred', font=C.FB); rows.append(im)
    print('눈높이', i_+1, flush=True)
eye = Image.new('RGB', (1820, 530*len(rows)), 'white')
for i, im in enumerate(rows): eye.paste(im, (0, 530*i))
eye.save(C.PV/'숲과빈들_고원밑숲_눈높이.png'); print('그림 끝')
