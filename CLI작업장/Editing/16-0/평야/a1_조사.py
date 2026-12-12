"""16-0 평야 1단계: 맵 전체 '평야'(기복 없이 넓은 풀밭) 재기(읽기만, 세계를 열지 않음).
입력: 길지우기/판독.npz(정본 12/11 21:13 겉면 판독), 길지우기/구분.npz(마을 테두리 VM·길 C), 길지우기/설치기록.json
4칸 간격 표본. 출력: 조사.npz, 조사.json, Preview/16-0/평야_조사_전체.png
python -I -X utf8 a1_조사.py"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; E16 = HERE.parent; LJ = E16/'길지우기'
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 22); FM = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
S4 = 4
d = np.load(LJ/'판독.npz'); OX, OZ = [int(v) for v in d['origin']]
sl = (slice(-OZ, -OZ+6000, S4), slice(-OX, -OX+6000, S4))
G = d['G'][sl].astype(np.float32); GB = d['GB'][sl]; W = d['W'][sl]; TR = d['TR'][sl]; BI = d['BI'][sl]
NM = [str(n).replace('minecraft:', '') for n in d['names']]; BN = [str(n).replace('minecraft:', '') for n in d['bnames']]
WHEN = str(d['when']); del d
q = np.load(LJ/'구분.npz'); VM = q['VM'][::S4, ::S4] > 0; ROAD = q['C'][::S4, ::S4] > 0; del q
n = G.shape[0]
land = (G > -999) & ~((W > -999) & (W >= G))
nid = lambda s: NM.index(s) if s in NM else -99
grass = GB == nid('grass_block')
ROCK = {'stone', 'andesite', 'gravel', 'cobblestone', 'mossy_cobblestone', 'tuff', 'granite', 'diorite', 'calcite', 'deepslate', 'basalt', 'smooth_basalt', 'blackstone', 'coarse_dirt'}
rock = np.isin(GB, [i for i, s in enumerate(NM) if s in ROCK])
# 64×64 창 높이 표준편차(표본 16×16), 물 칸은 이웃 땅 높이로 메움
Gf = np.where(land, G, np.nan)
idx = nd.distance_transform_edt(~land, return_distances=False, return_indices=True)
Gl = G[idx[0], idx[1]]
m1 = nd.uniform_filter(Gl, 16); m2 = nd.uniform_filter(Gl*Gl, 16); STD = np.sqrt(np.maximum(m2-m1*m1, 0))
Gs = nd.uniform_filter(Gl, 3); gz, gx = np.gradient(Gs); SLOPE = np.hypot(gx, gz)/S4
# 창 안 덮개(나무·바위·물)
TRw = nd.uniform_filter(TR.astype(np.float32), 16); RKw = nd.uniform_filter(rock.astype(np.float32), 16); WAw = nd.uniform_filter((~land).astype(np.float32), 16)
FLAT = land & (STD <= 2.5) & (SLOPE < 0.2)                       # 평평한 땅(재질 무관)
PLAIN = FLAT & grass & ~TR & (TRw < 0.08) & (RKw < 0.1) & (WAw < 0.1)   # 평야 = 평평 + 풀 + 덮개 적음
PB = np.isin(BI, [i for i, s in enumerate(BN) if s in ('plains', 'sunflower_plains', 'meadow')])
# 지역(길지우기 구분과 같은 상자, 앞이 우선) + 섬
REG = [('화산', 256, 227, 1940, 2010), ('툰드라', 3550, 270, 4825, 1293), ('황혼의 숲', 2066, 890, 3492, 1950),
       ('바람 고원(아래 땅 포함)', 4300, 1294, 5700, 2400), ('엘프', 150, 2011, 1300, 3400), ('쌍둥이산', 1318, 3410, 2273, 4000),
       ('늪·학원', 900, 4001, 2400, 5600), ('로비 고원', 2380, 2700, 3760, 3700), ('사막', 4250, 2401, 6000, 4500),
       ('섬(울라울라·포니)', 2600, 4000, 3600, 5600), ('섬(멜레멜레·아칼라)', 0, 3500, 899, 5000)]
RG = np.zeros((n, n), np.uint8); RN = [r[0] for r in REG]+['가운데 들·연결지대']
for i, (nm, a, b, c, dd) in enumerate(REG, 1):
    sub = RG[b//S4:dd//S4+1, a//S4:c//S4+1]; sub[sub == 0] = i
RG[RG == 0] = len(RN)
tab = []
for i, nm in enumerate(RN, 1):
    m = (RG == i) & land; L_ = int(m.sum())
    if L_ < 100: continue
    tab.append(dict(지역=nm, 땅_만칸=round(L_*16/1e4, 1), 평야비율=round(float((PLAIN & m).sum()/L_), 3), 평평한땅비율=round(float((FLAT & m).sum()/L_), 3),
                    평원바이옴비율=round(float((PB & m).sum()/L_), 3), 풀윗면비율=round(float((grass & m).sum()/L_), 3), 나무덮개=round(float((TR & m).sum()/L_), 3),
                    평야_만칸=round(float((PLAIN & m).sum())*16/1e4, 1)))
allL = int(land.sum())
tab.append(dict(지역='맵 전체', 땅_만칸=round(allL*16/1e4, 1), 평야비율=round(float(PLAIN.sum()/allL), 3), 평평한땅비율=round(float(FLAT.sum()/allL), 3),
                평원바이옴비율=round(float(PB.sum()/allL), 3), 풀윗면비율=round(float(grass.sum()/allL), 3), 나무덮개=round(float(TR.sum()/allL), 3), 평야_만칸=round(float(PLAIN.sum())*16/1e4, 1)))
# 덩어리: 평야 밀도 64창 ≥ 0.55 를 덩어리로
dens = nd.uniform_filter(PLAIN.astype(np.float32), 16)
BLOB = (dens >= 0.55) & land
BLOB = nd.binary_opening(BLOB, np.ones((3, 3), bool))
lab, nb = nd.label(BLOB)
# 설치 기록(섬 옮김 반영은 길지우기 s2 와 같은 식)
REC = json.load(open(LJ/'설치기록.json', encoding='utf8'))
ISL = {'버려진': ((2842, 3328, 4180, 4697), (0, -96, 92)), '포니': ((2813, 3426, 4828, 5357), (0, 0, -92)),
       '아칼라': ((3439, 3969, 4138, 4691), (1, 4731, 856)), '멜레멜레': ((3555, 4093, 4831, 5318), (3, -4800, 7751))}
def fwd(k, tx, tz, x, z):
    return [(x+tx, z+tz), (-z+tx, x+tz), (-x+tx, -z+tz), (z+tx, -x+tz)][k]
inst = []
for e in REC:
    x, z = (e['box']['x1']+e['box']['x2'])/2, (e['box']['z1']+e['box']['z2'])/2
    for nm, ((a, b, c, dd), (k, tx, tz)) in ISL.items():
        if a <= e['x'] <= b and c <= e['z'] <= dd: x, z = fwd(k, tx, tz, x, z)
    inst.append((e['label'], x, z))
IA = np.array([[x, z] for _, x, z in inst])
blobs = []
for k in range(1, nb+1):
    zz, xx = np.nonzero(lab == k); A = len(zz)*16
    if A < 15000: continue
    cx, cz = xx.mean()*S4, zz.mean()*S4
    mm = lab == k
    rg = np.bincount(RG[mm], minlength=len(RN)+1); rgn = RN[int(rg.argmax())-1]
    bi = np.bincount(BI[mm].astype(np.int64)+1, minlength=len(BN)+1); bis = [(BN[i-1], round(float(bi[i]/mm.sum()), 2)) for i in np.argsort(-bi)[:2] if i > 0 and bi[i]]
    din = np.hypot(IA[:, 0]-cx, IA[:, 1]-cz); inside = [(inst[i][0]) for i in range(len(inst))
                                                          if xx.min()*S4 <= IA[i, 0] <= xx.max()*S4 and zz.min()*S4 <= IA[i, 1] <= zz.max()*S4 and mm[min(int(IA[i, 1]//S4), n-1), min(int(IA[i, 0]//S4), n-1)]]
    blobs.append(dict(번호=0, 지역=rgn, 중심=[int(cx), int(cz)], 넓이_만칸=round(A/1e4, 1), x범위=[int(xx.min()*S4), int(xx.max()*S4)], z범위=[int(zz.min()*S4), int(zz.max()*S4)],
                      땅Y중앙=int(np.median(G[mm])), 높이표준편차=round(float(np.std(G[mm])), 1), 평야밀도=round(float(PLAIN[mm].mean()), 2),
                      바이옴=bis, 마을테두리비율=round(float(VM[mm].mean()), 2), 길칸비율=round(float(ROAD[mm].mean()), 3),
                      안의설치물=inside[:6], 안의설치물수=len(inside), 가까운설치물=f"{inst[int(din.argmin())][0]} {int(din.min())}칸"))
blobs.sort(key=lambda b: -b['넓이_만칸'])
for i, b in enumerate(blobs, 1): b['번호'] = i
np.savez_compressed(HERE/'조사.npz', PLAIN=PLAIN, FLAT=FLAT, PB=PB, STD=STD.astype(np.float16), RG=RG, LAB=lab.astype(np.int16), step=S4)
json.dump(dict(판독시각=WHEN, 기준='표본 4칸, 평야 = 64×64 창 높이 표준편차 ≤2.5 · 경사 <0.2 · 윗면 잔디 · 나무 없음(창 나무 <8%) · 창 바위 <10% · 창 물 <10%',
               지역표=tab, 덩어리=blobs), open(HERE/'조사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for t in tab: print(t)
for b in blobs[:25]: print(b)
# ---------- 그림 (1픽셀 = 4칸)
gz2, gx2 = np.gradient(Gl); sh = np.clip(0.8+(-gx2*0.5+gz2*0.3)*0.05, 0.45, 1.2)
t = np.clip((Gl-50)/200, 0, 1)
img = np.stack([0.55+0.3*t, 0.62+0.25*t, 0.50+0.3*t], -1)*sh[..., None]
img[TR & land] = img[TR & land]*0.6+np.array([0.1, 0.3, 0.1])*0.4
img[~land] = (0.62, 0.74, 0.88)
img[PLAIN] = img[PLAIN]*0.35+np.array([1.0, 0.85, 0.1])*0.65
edge = BLOB & ~nd.binary_erosion(BLOB, iterations=2)
img[edge] = (0.85, 0.1, 0.1)
img[VM & nd.binary_dilation(VM, iterations=1) & ~nd.binary_erosion(VM, iterations=1)] = (0.2, 0.2, 0.9)
im = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))
can = Image.new('RGB', (n+420, n+60), 'white'); can.paste(im, (40, 40)); dr = ImageDraw.Draw(can)
for v in range(0, 6001, 500):
    dr.text((40+v/S4-14, 18), str(v), fill='black', font=FS); dr.text((2, 40+v/S4-8), str(v), fill='black', font=FS)
LAB = [('화산', 950, 900), ('황혼의 숲', 2700, 1250), ('툰드라', 4100, 500), ('바람 고원', 4950, 1700), ('엘프', 700, 2700), ('로비', 3050, 3150),
       ('사막', 5100, 3600), ('쌍둥이산', 1800, 3700), ('늪·학원', 1600, 4800), ('가운데 들', 2300, 2400), ('울라울라·포니', 2950, 4900), ('멜레멜레·아칼라', 330, 4300)]
for tt, x, z in LAB: dr.text((40+x/S4-30, 40+z/S4), tt, fill=(20, 20, 20), font=FB, stroke_width=3, stroke_fill='white')
for b in blobs[:20]:
    x, z = b['중심']; dr.text((40+x/S4-8, 40+z/S4-30), str(b['번호']), fill=(200, 0, 0), font=FB, stroke_width=3, stroke_fill='white')
X = n+60; y = 50
dr.text((X, y), '평야 조사 (정본 12/11 21:13 판독)', fill='black', font=FB); y += 40
for c, s in (((255, 217, 26), '평야 칸(평평+잔디+덮개 적음)'), ((217, 26, 26), '평야 덩어리 테두리(64창 55%↑)'), ((51, 51, 230), '마을 테두리'), ((60, 110, 55), '나무 덮임')):
    dr.rectangle([X, y, X+22, y+18], fill=c); dr.text((X+30, y-2), s, fill='black', font=FS); y += 28
y += 10; dr.text((X, y), '지역별 평야 비율(땅 기준)', fill='black', font=FM); y += 28
for r in tab: dr.text((X, y), f"{r['지역'][:12]} {r['평야비율']*100:.0f}% (평평 {r['평평한땅비율']*100:.0f}%, 평원바이옴 {r['평원바이옴비율']*100:.0f}%)", fill='black', font=FS); y += 22
y += 10; dr.text((X, y), '큰 덩어리(빨간 번호)', fill='black', font=FM); y += 28
for b in blobs[:20]: dr.text((X, y), f"{b['번호']}. {b['지역'][:8]} {b['넓이_만칸']}만칸 ({b['중심'][0]},{b['중심'][1]})", fill='black', font=FS); y += 21
can.save(PV/'평야_조사_전체.png'); print('그림', PV/'평야_조사_전체.png')
