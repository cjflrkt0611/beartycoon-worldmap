"""16-0 설계시안 4번: 고원 밑 새 4안(A–D)을 모두 넣는 배치 점검(읽기만, 세계 쓰기 0).
겹침·사이 간격·서로 보이는지(시선), 기존 흙길·인공 블록·설치 건물 상자·폭포 동굴 입구와 충돌을 잰다 → 전체 배치도."""
import sys, os, gzip, json, math
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import c0_공통 as C
src = open(C.HERE/'q3_바람밑새안.py', encoding='utf8').read()
exec(compile(src[:src.index('outs = []')], 'q3', 'exec'))        # 안 A–D 블록 만드는 함수만 가져옴
import b31_io as io, b94_lib as L
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))   # 설치 기록 읽기만
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
BOXES = []
for e in log:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2', 'y1', 'y2')]
    BOXES.append((e['label'][1], min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])))
CAVES = {'폭포 동굴 입구 M1': (4314, 1977), '폭포 동굴 입구 M2': (5350, 2252)}
PATH = d['path']; PLAT = HG >= 175
SZ, SX = HG.shape
res = {}; FOOT = {}
for key, title, fn, *_ in IDEAS:
    VX, info, marks = fn()
    F = np.zeros((SZ, SX), bool)
    for (x, y, z) in VX: F[z-Z0, x-X0] = True
    FOOT[key] = F
    Fd = nd.binary_dilation(F, iterations=3)
    art3 = sum(1 for (x, y, z) in VX if ART[z-Z0, x-X0] and y >= VY[z-Z0, x-X0]-4)   # 인공 칸 위·바로 밑(4칸 안)에 닿는 블록
    rock = sum(1 for (x, y, z) in VX if y <= HG[z-Z0, x-X0] and HG[z-Z0, x-X0] >= 120)   # 벼랑 돌 속에 들어가는 블록
    zz, xx = np.nonzero(F); cx, cz = int(xx.mean()+X0), int(zz.mean()+Z0)
    dpath = nd.distance_transform_edt(~PATH)
    bx_hit = [b[0] for b in BOXES if (Fd[max(0, b[2]-6-Z0):max(0, b[4]+7-Z0), max(0, b[1]-6-X0):max(0, b[3]+7-X0)]).any()]
    near_box = sorted(((math.hypot(max(b[1]-cx, 0, cx-b[3]), max(b[2]-cz, 0, cz-b[4])), b[0]) for b in BOXES))[:2]
    res[key] = dict(이름=title, 가운데=[cx, cz], 넓이칸=int(F.sum()), 상자=[int(xx.min()+X0), int(zz.min()+Z0), int(xx.max()+X0), int(zz.max()+Z0)],
                    흙길겹침=int((Fd & PATH).sum()), 가장가까운흙길=round(float(dpath[F].min()), 1),
                    기존인공겹침=int((F & ART).sum()), 인공블록과맞닿음=art3, 벼랑돌속블록=rock, 설치상자겹침=bx_hit, 가까운설치상자=[(round(a), b) for a, b in near_box],
                    고원윗면칸=int((F & PLAT).sum()),
                    동굴입구까지={k: round(min(math.hypot(x+X0-v[0], z+Z0-v[1]) for z, x in zip(zz[::7], xx[::7]))) for k, v in CAVES.items()})
def los(a, b, h=1.62):
    (x0, z0), (x1, z1) = a, b; n = int(math.hypot(x1-x0, z1-z0))
    y0 = HR[z0-Z0, x0-X0]+1+h; y1 = HR[z1-Z0, x1-X0]+1+h
    for t in np.linspace(0.02, 0.98, n):
        x, z = x0+(x1-x0)*t, z0+(z1-z0)*t
        if HR[int(z)-Z0, int(x)-X0]+1 > y0+(y1-y0)*t: return False
    return True
pairs = {}
keys = list(FOOT)
for i in range(len(keys)):
    for j in range(i+1, len(keys)):
        a, b = keys[i], keys[j]
        dA = nd.distance_transform_edt(~FOOT[a]); gap = float(dA[FOOT[b]].min())
        pairs[f'{a}–{b}'] = dict(사이간격=round(gap), 가운데거리=round(math.dist(res[a]['가운데'], res[b]['가운데'])), 가운데끼리보임=los(tuple(res[a]['가운데']), tuple(res[b]['가운데'])))
out = dict(안=res, 사이=pairs, 설치상자수=len(BOXES))
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(C.HERE/'바람밑네안배치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# ---------------- 전체 배치도
a0, b0, a1, b1 = 4100, 1250, 5900, 2700; k = 0.62
base = C.shade_rgb(RGB, VY)[b0-Z0:b1-Z0, a0-X0:a1-X0].astype(np.float32)*0.8+40
pm = nd.binary_dilation(PATH, iterations=2)[b0-Z0:b1-Z0, a0-X0:a1-X0]; base[pm] = (250, 220, 40)
cols = {'A': (150, 95, 50), 'B': (30, 110, 30), 'C': (60, 200, 230), 'D': (240, 240, 245)}
for kk, F in FOOT.items():
    m = nd.binary_dilation(F, iterations=2)[b0-Z0:b1-Z0, a0-X0:a1-X0]; base[m] = cols[kk]
im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((int((a1-a0)*k), int((b1-b0)*k)), Image.LANCZOS)
pad = 40; can = Image.new('RGB', (im.size[0]+pad+20, im.size[1]+pad+150), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
P = lambda x, z: (pad+(x-a0)*k, pad+(z-b0)*k)
for x in range((a0//250+1)*250, a1, 250): dr.text((P(x, b0)[0]-14, 12), str(x), fill='black', font=FS)
for z in range((b0//250+1)*250, b1, 250): dr.text((0, P(a0, z)[1]-8), str(z), fill='black', font=FS)
for lab, x0_, z0_, x1_, z1_ in BOXES:
    if a0 <= x0_ <= a1 and b0 <= z0_ <= b1: dr.rectangle([*P(x0_, z0_), *P(x1_, z1_)], outline=(200, 0, 200), width=1)
for nm, (x, z) in CAVES.items():
    p = P(x, z); dr.polygon([(p[0], p[1]-9), (p[0]-8, p[1]+6), (p[0]+8, p[1]+6)], fill=(230, 40, 40), outline='black'); dr.text((p[0]+9, p[1]-8), nm.replace('폭포 동굴 ', '동굴 '), fill=(180, 0, 0), font=FS)
for kk, r in res.items():
    x0_, z0_, x1_, z1_ = r['상자']; dr.rectangle([*P(x0_-8, z0_-8), *P(x1_+8, z1_+8)], outline='black', width=2)
    dr.text((P(x0_-8, z0_-8)[0], P(x0_-8, z0_-8)[1]-24), f"{kk} {r['이름'].split(' —')[0].split('(')[0]}", fill='black', font=FB)
for pr, v in pairs.items():
    a, b = pr.split('–')
    if v['가운데거리'] < 700:
        dr.line([P(*res[a]['가운데']), P(*res[b]['가운데'])], fill=(0, 0, 0) if v['가운데끼리보임'] else (150, 150, 150), width=1)
        mx = [(res[a]['가운데'][0]+res[b]['가운데'][0])/2, (res[a]['가운데'][1]+res[b]['가운데'][1])/2]
        dr.text((P(*mx)[0]+6, P(*mx)[1]+10), f"{v['사이간격']}칸{' 보임' if v['가운데끼리보임'] else ''}", fill='black', font=FS)
ty = im.size[1]+pad+6
for t in ['고원 밑 새 4안 모두 넣는 배치도: 갈색 A 흙 탑 군락, 진초록 B 미로 정원, 하늘색 C 석회 계단 샘, 흰색 D 거미줄 그늘 골(검은 테 = 각 안 범위 +8칸).',
          '노란 칠 = 기존 흙길(바람 마을길 포함), 분홍 네모 = 설치 건물 상자, 빨간 세모 = 유성의 폭포 동굴 입구 2곳. 선 = 안 사이 가운데끼리(검정 = 눈높이에서 서로 보임, 회색 = 가려짐), 숫자 = 범위 사이 가장 가까운 간격.',
          '네 안 모두 고원 밑 땅에만 놓고 고원 위로 오르는 길은 내지 않는다.']:
    dr.text((pad, ty), t, fill='black', font=FS); ty += 22
can.save(C.PV/'설계시안_바람밑네안_배치도.png'); print('그림', can.size)
