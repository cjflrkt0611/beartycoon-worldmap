"""22-7 고원 외벽 다듬기 — 고칠 칸 목록 + 전후 그림(세계에는 15-1_고침으로 씀).
층마다 지금 단단한 칸까지의 거리(dl)에 '다듬기 값×세기(w)'를 더해 새 면을 정한다 → w=0 이면 지금과 똑같음(경계 이음 0).
다듬기 값: 돌출 기둥·홈(위로 넓어짐) + 비스듬한 지층 턱 + 발치 무너진 바위 + 들쭉날쭉한 마루. 면 재질 지층, 턱 위 풀·이끼.
보호: 건물·인공 칸 8칸 안, 물·용암 5칸 안 열은 손대지 않음. 나무·인공·물·떨어지는 블록을 받친 칸은 안 걷음. 새로 생긴 뜬 덩어리는 걷음.
python -X utf8 외벽적용.py <구간이름>  → QA/22-7/<구간>.json, Editing/22-7/<구간>_전후.png"""
import sys, json, math, importlib.util, collections, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import b94_lib as L, b31_io as io
CFG = {'바람가운데_북': dict(box=(4640, 5400, 1300, 1860), c=(5000, 1800), ang=-90, half=38, fade=22, Y=(-10, 205), seed=7,
                          cams=[((5000, 1360), (5000, 1640), 45), ((4900, 1440), (5060, 1600), 40), ((5250, 1420), (5100, 1620), 40)])}
name = sys.argv[1]; G = CFG[name]; x0, x1, z0, z1 = G['box']; Y0, Y1 = G['Y']; cx, cz = G['c']
SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(L.AR)      # 다시 만들 때는 쓰기 전 백업 리전
V = C.load_box(SRC, x0, x1, z0, z1, Y0, Y1); R = io.REG; T = C.tables(); K = R.keys; NM = R.names
NAT = np.array([n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'dirt', 'coarse_dirt', 'grass_block', 'cobblestone', 'mossy_cobblestone', 'calcite', 'deepslate', 'moss_block', 'podzol', 'rooted_dirt', 'cobbled_deepslate', 'smooth_basalt', 'dripstone_block', 'mud', 'clay') or n.endswith('_ore') for n in NM]+[False])
solid = ~(T['air'][V] | T['plant'][V] | T['fluid'][V] | T['tree'][V])
artc = T['art'][V].any(0); flc = T['fluid'][V].any(0); trc = T['tree'][V]
sc = solid.copy(); hg = np.where(sc.any(0), sc.shape[0]-1-np.argmax(sc[::-1], 0), 0) + Y0
# 고원: 가운데 점과 이어진 높은 땅
hi = hg > np.percentile(hg[max(cz-z0-40, 0):cz-z0+40, cx-x0-40:cx-x0+40], 50) - 60
# 고원끼리 다리로 이어져 한 덩어리로 잡히던 것(1판 잘못)을 막음: 가는 다리를 떼고 고원을 갈라 가운데 것만
hi = ndi.binary_opening(hi, iterations=12)
lab, nl = ndi.label(hi); me = lab[cz-z0, cx-x0]; Pm = lab == me; assert me
oth = hi & ~Pm; do = ndi.distance_transform_edt(~oth) if oth.any() else np.full(hi.shape, 999.); mine = np.clip((do-ndi.distance_transform_edt(~Pm)-6)/14, 0, 1)
top = float(np.percentile(hg[Pm], 50)); out_ = ndi.binary_dilation(Pm, iterations=60) & ~ndi.binary_dilation(Pm, iterations=8)
bot = float(np.percentile(hg[out_], 30)); h = top-bot; print('마루', top, '밑', bot)
d2 = np.where(Pm, ndi.distance_transform_edt(Pm), -ndi.distance_transform_edt(~Pm)).astype(np.float32)
Z, X = np.mgrid[z0:z1, x0:x1]
a = np.degrees(np.arctan2(Z-cz, X-cx)); da = np.abs((a-G['ang']+180) % 360-180)
w = np.clip((G['half']+G['fade']-da)/G['fade'], 0, 1)*np.clip((d2+26)/8, 0, 1)*np.clip((26-d2)/8, 0, 1)
prot = ndi.binary_dilation(artc, iterations=8) | ndi.binary_dilation(flc & (hg > bot+4), iterations=5)
w = w*mine; w = ndi.gaussian_filter(np.where(prot, 0, w), 3); w[mine == 0] = 0; w[prot] = 0; w = np.where(w < .03, 0, w)
rng = np.random.default_rng(G['seed'])
def nz2(s, amp): return ndi.gaussian_filter(rng.standard_normal(Z.shape), s)*s*1.9*amp
col = nz2(4, 5.0)+nz2(10, 5.0); warp = nz2(14, 1.0)*7; lmask = nz2(6, 1.0); gully = np.clip(-nz2(4, 1.0)-.8, 0, None)*5
STONE = [R.get(n) for n in ('stone', 'andesite', 'stone', 'tuff', 'stone', 'andesite', 'stone', 'cobblestone', 'stone', 'andesite', 'tuff', 'stone')]
GR, MOSS, AIR = R.get('grass_block', snowy=False), R.get('moss_block'), R.get('air')
T = C.tables(); NAT = np.concatenate([NAT[:-1], np.zeros(len(NM)+1-len(NAT), bool)]) if len(NAT) < len(NM)+1 else NAT
new = V.copy(); act = w > 0; zz, xx = np.nonzero(act); print('손대는 열', len(zz))
for y in range(int(bot)-2, min(int(top)+8, Y1-1)):
    iy = y-Y0; t = np.clip((y-bot)/h, 0, 1.05)
    lay = solid[iy]; dl = np.where(lay, ndi.distance_transform_edt(lay), -ndi.distance_transform_edt(~lay))
    ph = (y+.18*X+.11*Z+warp)/6.5; st = np.sin(ph+.6*np.sin(ph*.37))
    ledge = 6.0*np.clip(st-.6, 0, None)*(lmask > -.2) - 3.0*np.clip(-st-.7, 0, None)
    off = col*(.6+.6*t)+ledge-gully*(.3+1.2*t)+max(0, .22-t)*40-max(0, t-.93)*90*(.5+np.abs(col)/6)
    want = (dl + w*off) > 0
    cur = V[iy]; si = STONE[0]
    add = want & ~lay & act & T['air'][cur] & ~T['tree'][cur]
    up = V[iy+1]; upok = ~(T['tree'][up] | T['art'][up] | T['fluid'][up] | T['fall'][up])
    nbfl = ndi.binary_dilation(T['fluid'][cur]); rem = ~want & lay & act & NAT[cur] & upok & ~nbfl
    stid = np.array(STONE)[np.floor(ph).astype(int) % len(STONE)]
    new[iy][add] = stid[add]; new[iy][rem] = AIR
    pl = rem & T['plant'][up]; new[iy+1][pl] = AIR
# 뜬 덩어리: 새로 놓은 칸이 든 작은 덩어리 걷기
S2 = ~(T['air'][new] | T['plant'][new] | T['fluid'][new])
lb, n = ndi.label(S2); sz = np.bincount(lb.ravel()); ground = set(np.unique(lb[0])) | set(np.unique(lb[:, 0])) | set(np.unique(lb[:, -1])) | set(np.unique(lb[:, :, 0])) | set(np.unique(lb[:, :, -1]))
newc = (new != V) & S2; bad = np.zeros_like(newc)
for l in np.unique(lb[newc]):
    if l and l not in ground and sz[l] < 5000: bad |= (lb == l) & newc
new[bad] = V[bad]; print('뜬 덩어리 걷음', int(bad.sum()))
# 면 재질·턱 풀
S2 = ~(T['air'][new] | T['plant'][new] | T['fluid'][new] | T['tree'][new])
for y in range(int(bot)-2, min(int(top)+6, Y1-1)):
    iy = y-Y0; cur = new[iy]; s = S2[iy]; ph = (y+.18*X+.11*Z+warp)/6.5
    exp_up = s & ~S2[iy+1]; exp_side = s & ~(np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1))
    ok = (w > .25) & NAT[cur] & ~T['art'][cur]
    stid = np.array(STONE)[np.floor(ph).astype(int) % len(STONE)]
    g = ok & exp_up & (y < top-2) & (lmask > -.5) & ~T['fluid'][new[iy+1]]
    face = ok & exp_side & ~exp_up & np.isin(cur, [R.get(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'diorite', 'granite', 'calcite', 'deepslate', 'dirt', 'coarse_dirt')])
    new[iy][face] = stid[face]; new[iy][g] = np.where(((X+Z*3+y) % 5 == 0)[g], MOSS, GR)
    dt = (w > 0) & exp_up & np.isin(cur, [R.get('dirt'), R.get('coarse_dirt')]) & ~T['fluid'][new[iy+1]]; new[iy][dt] = GR      # 마루를 깎아 드러난 흙 → 잔디
ch = np.argwhere(new != V); out = [dict(x=int(x0+c[2]), y=int(Y0+c[0]), z=int(z0+c[1]), 전=K[V[tuple(c)]], 후=K[new[tuple(c)]]) for c in ch]
(WS/'QA/22-7').mkdir(parents=True, exist_ok=True); json.dump(out, open(WS/f'QA/22-7/{name}.json', 'w', encoding='utf8'), ensure_ascii=False)
cnt = collections.Counter((NM[V[tuple(c)]], NM[new[tuple(c)]]) for c in ch); print('바뀐 칸', len(out), cnt.most_common(8))
print('인공 칸 바뀜', int((T['art'][V] & (new != V)).sum()), '물 칸 바뀜', int((T['fluid'][V] & (new != V)).sum()), '나무 칸 바뀜', int((T['tree'][V] & (new != V)).sum()))
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s); rows = []
for (ex, ez), (tx, tz), up in G['cams']:
    gy = int(hg[ez-z0, ex-x0]); eye = (ex+.5, gy+1.7+up, ez+.5); look = (tx, (top+bot)/2, tz); ims = []
    for lab_, VV in (('지금', V), ('다듬은 뒤', new)):
        im = C.eye_img(VV, (x0, Y0, z0), eye, look, size=(640, 380), fov=80, maxd=320)
        ImageDraw.Draw(im).text((8, 6), f'{lab_}  눈 /tp @s {ex} {gy+up} {ez}', font=F(18), fill='black', stroke_width=3, stroke_fill='white'); ims.append(im)
    r = Image.new('RGB', (1288, 384), 'white'); r.paste(ims[0], (0, 0)); r.paste(ims[1], (648, 0)); rows.append(r)
im = Image.new('RGB', (1288, 384*len(rows)), 'white')
for i, r in enumerate(rows): im.paste(r, (0, 384*i))
im.save(WS/f'Editing/22-7/{name}_전후.png')
mm = Image.fromarray((np.clip(w, 0, 1)*255).astype(np.uint8)); mm.save(WS/f'Editing/22-7/{name}_세기.png')
