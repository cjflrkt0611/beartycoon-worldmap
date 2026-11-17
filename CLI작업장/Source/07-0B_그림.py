"""07-0B 그림·/tp 판독(읽기만): 저장된 작업장 월드(후)와 백업/07-0B(전).
 위에서 전후: Preview/07-0B_학원_위_전후.png, Preview/07-0B_바람_위_전후.png
 300블록 실루엣(2방향씩): Preview/07-0B_학원_실루엣.png, Preview/07-0B_바람_실루엣.png
 눈높이: Preview/07-0B_학원_눈높이.png(정문 광장·수도교 위·안뜰), Preview/07-0B_바람_눈높이.png(남쪽 쌍정자 앞·서쪽 정자 섬)
 /tp 12곳(발밑 블록·바이옴 판독) + 다음 단계 넘길 자리: QA/07-0B_tp.json
실행: python -I Source/07-0B_그림.py"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, BIO, payload, parse, chunk_biomes
from b41_vol import load_box
from b70_render import top_view, raycast, font
from b7b_terrain import tables
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; BK = WS/'백업/07-0B'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
keys = lambda: list(REG.keys)
def lab(im, txt):
    d = ImageDraw.Draw(im); f = font(16)
    d.rectangle([0, 0, 8+9*len(txt), 24], fill=(0, 0, 0)); d.text((4, 3), txt, font=f, fill=(255, 255, 255)); return im
def grid(im, x0, z0, sc, step=50):
    d = ImageDraw.Draw(im); f = font(12)
    for gx in range((x0//step+1)*step, x0+im.width//sc, step):
        d.line([((gx-x0)*sc, 0), ((gx-x0)*sc, im.height)], fill=(255, 255, 0)); d.text(((gx-x0)*sc+2, 28), str(gx), font=f, fill=(255, 255, 0))
    for gz in range((z0//step+1)*step, z0+im.height//sc, step):
        d.line([(0, (gz-z0)*sc), (im.width, (gz-z0)*sc)], fill=(255, 255, 0)); d.text((2, (gz-z0)*sc+2), str(gz), font=f, fill=(255, 255, 0))
    return im
def pair(a, b):
    im = Image.new('RGB', (a.width+b.width+10, max(a.height, b.height)), (0, 0, 0)); im.paste(a, (0, 0)); im.paste(b, (a.width+10, 0)); return im
def stack(ims):
    W_ = max(i.width for i in ims); im = Image.new('RGB', (W_, sum(i.height for i in ims)+6*len(ims)), (0, 0, 0)); y = 0
    for i in ims: im.paste(i, (0, y)); y += i.height+6
    return im
# ---------------- 위에서 전후
for tag, (x0, z0, x1, z1, y0, y1) in (('학원', (1600, 4160, 1961, 4601, 40, 320)), ('바람', (4820, 1600, 5170, 1900, 200, 320))):
    ims = []
    for nm_, src in (('전', BK), ('후', REGION)):
        V = load_box(x0, z0, x1, z1, y0, y1, src=src, fallback=None)
        im = top_view(V, keys(), scale=2)[0]; grid(im, x0, z0, 2); lab(im, f'07-0B {tag} 위에서 {nm_} (X{x0}–{x1-1} Z{z0}–{z1-1})'); ims.append(im)
    pair(*ims).save(PV/f'07-0B_{tag}_위_전후.png')
    print('위', tag)
# ---------------- 큰 상자(실루엣·눈높이용)
def big(cx, cz, R, y0, y1):
    V = load_box(cx-R, cz-R, cx+R, cz+R, y0, y1, src=REGION, fallback=None).astype(np.int16)
    return V, (cx-R, y0, cz-R)
T = None
def stand(V, org, x, z, ylo, yhi, r=6):
    """(x,z) 둘레 r칸에서 발 칸(공기·풀 2칸 + 밑 고체) 중 ylo..yhi 에서 가장 높은 것, 가까운 열 먼저"""
    global T
    T = tables()
    X0, Y0, Z0 = org
    best = None
    for d in range(0, r+1):
        for dz in range(-d, d+1):
            for dx in range(-d, d+1):
                if max(abs(dx), abs(dz)) != d: continue
                xi, zi = x+dx-X0, z+dz-Z0
                for y in range(yhi, ylo-1, -1):
                    yi = y-Y0
                    a, b_, c = V[yi-1, zi, xi], V[yi, zi, xi], V[yi+1, zi, xi]
                    if REG.names[a] in ('campfire', 'soul_campfire', 'magma_block', 'cactus', 'sweet_berry_bush', 'powder_snow') or REG.names[a].endswith(('_fence', '_wall', '_pane', 'bars')): continue
                    if (T['air'][b_] or T['plant'][b_]) and (T['air'][c] or T['plant'][c]) and not (T['air'][a] or T['plant'][a] or T['water'][a] or T['lava'][a]):
                        return (x+dx, y, z+dz)
        if best: return best
    return None
def biome_at(x, y, z):
    rn = f'r.{x//512}.{z//512}.mca'; raw = (REGION/rn).read_bytes()
    _, root = parse(payload(raw, 32*((z//16) % 32)+(x//16) % 32))
    b = chunk_biomes(root); s = (y+64)//16
    return BIO.names[b[s, ((y % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]]
TP = []
def tp(name, V, org, x, z, ylo, yhi, note='', r=6):
    p = stand(V, org, x, z, ylo, yhi, r)
    if p is None: TP.append(dict(이름=name, 찾음=False, 근처=[x, z, ylo, yhi])); return None
    X0, Y0, Z0 = org; x_, y_, z_ = p
    TP.append(dict(이름=name, tp=f'/tp @s {x_} {y_} {z_}', 발밑=REG.names[V[y_-1-Y0, z_-Z0, x_-X0]], 발칸=REG.names[V[y_-Y0, z_-Z0, x_-X0]], 바이옴=biome_at(x_, y_, z_), 메모=note))
    return p
# ---------------- 학원
VA, oA = big(1783, 4400, 330, 50, 320)
D = np.load(ED/'07-0B_칸_학원.npz', allow_pickle=True)
wat = np.array(['water' in k.split('[')[0] for k in D['keys']])[D['st']] & (D['part'] == 1)
wx, wy, wz = int(np.median(D['mx'][wat])), int(np.median(D['my'][wat])), int(np.median(D['mz'][wat]))
p_gate = tp('학원 정문 광장(수도교 끝 둥근 광장)', VA, oA, 1718, 4375, 110, 135, '세이브 정문(600,127,1239) 앞 광장 → 맵 북쪽')
p_court = tp('학원 안뜰(연못 북서쪽)', VA, oA, 1785, 4445, 90, 112, f'안뜰 연못·폭포(물 칸 가운데 {wx},{wy},{wz})', r=10)
p_ring = tp('학원 동쪽 고리길 끝(석교 쪽)', VA, oA, 1876, 4430, 75, 200, '석교 서끝(1882,82,4424–4436)과 이을 자리')
p_foot = tp('학원 남서 절벽 밑 물가 산록', VA, oA, 1700, 4505, 66, 100, '둘레 마감(낙석 산록·물가 진흙)')
p_deck = tp('수도교 상판(정문 광장 북쪽)', VA, oA, 1719, 4345, 110, 135, '상판 끊긴 자리(Z4288–4291, 세이브 그대로) 남쪽')
p_deckN = tp('수도교 북쪽 끝', VA, oA, 1719, 4212, 110, 135, '쌍둥이산 길과 이을 자리')
p_arm = tp('학원 갑옷 거치대 앞', VA, oA, 1831, 4409, 150, 156, '갑옷 거치대 2개(1831.5,153,4404.5 / 4414.5)')
ims = []
for (nm_, cam, yaw, pit) in (('정문 광장에서 정문·첨탑(남쪽, 올려 봄)', p_gate, 0, -22), ('수도교 위에서 정문 광장(남쪽)', p_deck, 0, 5), ('안뜰 연못·폭포(남동쪽)', p_court, -45, 4)):
    if cam is None: continue
    im, _ = raycast(VA, keys(), (cam[0]+0.5, cam[1]+1.62, cam[2]+0.5), yaw, pit, W=960, H=540, fov=75, maxd=500, origin=oA)
    ims.append(lab(im, f'07-0B 학원 눈높이: {nm_} /tp {cam[0]} {cam[1]} {cam[2]}, 방향 {yaw}'))
stack(ims).save(PV/'07-0B_학원_눈높이.png')
ims = []
for (nm_, cam, yaw) in (('북북동(쌍둥이산 길 쪽)에서', (1898, 125, 4163), 22.5), ('남서쪽에서', (1571, 110, 4652), 225)):
    im, _ = raycast(VA, keys(), cam, yaw, 3, W=1100, H=560, fov=70, maxd=700, origin=oA)
    ims.append(lab(im, f'07-0B 학원 300블록 실루엣: {nm_} /tp {cam[0]} {cam[1]} {cam[2]}, 방향 {yaw}'))
stack(ims).save(PV/'07-0B_학원_실루엣.png')
# 넘길 자리: 석교 서끝과 고리길, 수도교 북끝과 길
T = tables()
nm = np.array(REG.names, dtype=object)
X0, Y0, Z0 = oA
road = (nm[VA] == 'dirt_path')
rz, ry, rx = None, None, None
yy, zz, xx = np.nonzero(road)
NEXT = {}
if p_deckN:
    d2 = (xx+X0-p_deckN[0])**2+(zz+Z0-p_deckN[2])**2; i = int(np.argmin(d2))
    NEXT['수도교 북쪽 끝 ↔ 가장 가까운 흙길'] = dict(수도교끝=list(p_deckN), 흙길=[int(xx[i]+X0), int(yy[i]+Y0), int(zz[i]+Z0)], 수평거리=round(float(np.sqrt(d2[i])), 1), 높이차=int(p_deckN[1]-(yy[i]+Y0+1)))
if p_ring:
    NEXT['학원 동쪽 고리길 끝 ↔ 석교 서끝'] = dict(고리길=list(p_ring), 석교서끝=[1882, 83, 4430], 수평거리=round(float(np.hypot(p_ring[0]-1882, p_ring[2]-4430)), 1), 높이차=int(p_ring[1]-83))
# 맵 북쪽 흙길 끝이 학원 발자국과 겹친 228열: 남은 길 끝
Acol = np.zeros(VA.shape[1:], bool); Acol[D['afp_mz']-Z0, D['afp_mx']-X0] = True
rcol = road.any(0) & ~Acol
near = rcol & ndi.binary_dilation(Acol, iterations=3)
zz2, xx2 = np.nonzero(near)
NEXT['북쪽 흙길이 학원 발자국에 닿는 자리'] = dict(열=int(near.sum()), x=[int(xx2.min()+X0), int(xx2.max()+X0)] if len(xx2) else None, z=[int(zz2.min()+Z0), int(zz2.max()+Z0)] if len(zz2) else None)
# 수도교 상판 끊긴 자리(세이브 그대로)
pb = D['part'] == 2
top = {}
for x, y, z in zip(D['mx'][pb].tolist(), D['my'][pb].tolist(), D['mz'][pb].tolist()):
    top[z] = max(top.get(z, -1), y)
zs = sorted(top); gaps = [(a, b) for a, b in zip(zs, zs[1:]) if b-a > 1]
NEXT['수도교 상판 끊긴 자리(세이브 원래 모양)'] = [dict(z=[a+1, b-1], x=1719) for a, b in gaps]
del VA
# ---------------- 바람
VW, oW = big(5000, 1750, 330, 150, 320)
p_tw = tp('수도원 남쪽 쌍정자 앞', VW, oW, 5039, 1852, 236, 250, '세이브 남쪽 쌍정자 섬(X-16–15 Z76–89) 남쪽')
p_wp = tp('수도원 서쪽 정자 섬', VW, oW, 4905, 1760, 260, 285, '세이브 서쪽 정자 섬 2채 중 하나', r=10)
p_yard = tp('수도원 본관 앞 마당', VW, oW, 5039, 1790, 240, 262, '', r=10)
p_east = tp('수도원 동쪽 둘레 비탈', VW, oW, 5104, 1760, 230, 260, '본섬 가장자리와 고원을 이은 자리', r=10)
SW = json.loads((QA/'07-0B_설계_바람.json').read_text(encoding='utf8'))
ims = []
for (nm_, cam, yaw, pit) in (('남쪽 쌍정자 앞에서 본관(북쪽)', p_tw, 180, -12), ('서쪽 정자 섬에서 본관(동쪽)', p_wp, -90, -6)):
    if cam is None: continue
    im, _ = raycast(VW, keys(), (cam[0]+0.5, cam[1]+1.62, cam[2]+0.5), yaw, pit, W=960, H=540, fov=75, maxd=500, origin=oW)
    ims.append(lab(im, f'07-0B 수도원 눈높이: {nm_} /tp {cam[0]} {cam[1]} {cam[2]}, 방향 {yaw}'))
stack(ims).save(PV/'07-0B_바람_눈높이.png')
ims = []
for (nm_, cam, yaw) in (('남쪽(광장 쪽)에서', (5000, 262, 2050), 180), ('서쪽에서', (4700, 262, 1750), -90)):
    im, _ = raycast(VW, keys(), cam, yaw, -3, W=1100, H=560, fov=60, maxd=700, origin=oW)
    ims.append(lab(im, f'07-0B 수도원 300블록 실루엣: {nm_} /tp {cam[0]} {cam[1]} {cam[2]}, 방향 {yaw}'))
stack(ims).save(PV/'07-0B_바람_실루엣.png')
# 작은 뜬 섬(올린 섬) 하나
Wd = np.load(ED/'07-0B_칸_바람.npz', allow_pickle=True)
# 넘길 자리: 지운 흙길과 남은 흙길 끝
X0, Y0, Z0 = oW
d2 = np.load(ED/'07-0B_바람_2d.npz')
RD = d2['RD']; Fc = d2['Fcol']
nmW = np.array(REG.names, dtype=object)
G = d2['G1']
topb = VW[np.clip(G-Y0, 0, VW.shape[0]-1), np.arange(G.shape[0])[:, None]+(int(d2['Z0'])-Z0), np.arange(G.shape[1])[None]+(int(d2['X0'])-X0)]
roadnow = np.isin(nmW[topb], ['dirt', 'dirt_path'])
ends = roadnow & ndi.binary_dilation(RD, iterations=1) & ~RD
lab_, n = ndi.label(ndi.binary_dilation(ends, iterations=2))
END = []
for i in range(1, n+1):
    zz, xx = np.nonzero((lab_ == i) & ends)
    if len(zz): END.append(dict(x=int(np.median(xx))+int(d2['X0']), z=int(np.median(zz))+int(d2['Z0']), y=int(G[int(np.median(zz)), int(np.median(xx))]), 열=int(len(zz))))
NEXT['바람: 지운 흙길(발자국 둘레 4칸 안)'] = dict(지운열=int(RD.sum()), 남은흙길끝=END)
tp('뒷정리: 쌍둥이산 r.3.7 뜬 줄기 걷은 자리 둘레', *big(1653, 3730, 12, 140, 190), 1653, 3730, 140, 175, '(1649–1656, 163–168, 3726–3732) 걷음', r=12)
(QA/'07-0B_tp.json').write_text(json.dumps(dict(tp=TP, 다음단계=NEXT), ensure_ascii=False, indent=1, default=int), encoding='utf8')
for t in TP: print(t)
print(json.dumps(NEXT, ensure_ascii=False, default=int))
