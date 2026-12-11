# 구름 높이 단면 그림: 로비 고원 → 바람 고원을 잇는 선의 땅 높이 + 지금 구름(Y192.33) · 제안(Y320) · 다른 안(Y280), 오른쪽에 지역별 높이 막대.
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
from c12 import FN
D = np.load(HERE/'판독_전체.npz'); X0, Z0 = int(D['box'][0]), int(D['box'][1])
G = D['ground']; T = D['top']; F = D['fluid']
H = json.load(open(HERE/'높이판독.json', encoding='utf8'))
PATH = [(2620, 3420, ''), (2908, 3199, '로비 고원(풍차·광장·길드 회관)'), (3080, 3220, ''), (3228, 3231, ''), (3560, 2870, ''), (3900, 2560, ''), (4250, 2300, '강'), (4600, 1980, ''), (5030, 1760, '바람마을'), (5250, 1640, '북동 고원'), (5500, 1450, '')]
pts = []; labels = []
for (xa, za, la), (xb, zb, lb) in zip(PATH[:-1], PATH[1:]):
    n = int(max(abs(xb-xa), abs(zb-za)))
    if la: labels.append((len(pts), la))
    for i in range(n): pts.append((xa+(xb-xa)*i/n, za+(zb-za)*i/n))
labels.append((len(pts)-1, PATH[-1][2]))
xs = np.array([int(p[0]) for p in pts]); zs = np.array([int(p[1]) for p in pts])
top = T[zs-Z0, xs-X0].astype(float); gnd = G[zs-Z0, xs-X0].astype(float); fl = F[zs-Z0, xs-X0].astype(float)
W, Hh = 1960, 900; im = Image.new('RGB', (W, Hh), 'white'); d = ImageDraw.Draw(im)
L, R, Tp, B = 90, 1250, 70, 820
y0, y1 = -10, 340
def Y(y): return B-(y-y0)/(y1-y0)*(B-Tp)
def Xp(i): return L+i/(len(pts)-1)*(R-L)
# 눈금
for y in range(0, 341, 40):
    d.line([(L, Y(y)), (R, Y(y))], fill=(232, 232, 232)); d.text((L-48, Y(y)-9), f'Y{y}', fill=(110, 110, 110), font=FN(15))
# 땅
poly = [(Xp(i), Y(max(gnd[i], y0))) for i in range(len(pts))]
d.polygon(poly+[(R, B), (L, B)], fill=(150, 175, 110))
# 물
for i in range(len(pts)):
    if fl[i] > gnd[i]: d.line([(Xp(i), Y(gnd[i])), (Xp(i), Y(fl[i]+1))], fill=(90, 150, 220))
# 건물·나무(맨 위 블록이 지반보다 높은 곳)
for i in range(len(pts)):
    if top[i] > gnd[i]+1 and fl[i] < top[i]: d.line([(Xp(i), Y(gnd[i])), (Xp(i), Y(top[i]))], fill=(120, 110, 100))
# 구름 띠
def band(yb, col, txt, tx, dash=False):
    if dash:
        for x in range(L, R, 14): d.line([(x, Y(yb)), (x+8, Y(yb))], fill=col, width=2)
    else:
        d.rectangle([L, Y(yb+4), R, Y(yb)], fill=col)
    f = FN(17, True); w_ = d.textlength(txt, font=f)
    d.rectangle([tx-4, Y(yb)-30, tx+w_+4, Y(yb)-8], fill=(255, 255, 255))
    d.text((tx, Y(yb)-30), txt, fill=col if dash else tuple(max(c-80, 0) for c in col), font=f)
for i, t in labels:
    if t: d.line([(Xp(i), Tp+40), (Xp(i), B)], fill=(200, 200, 200)); d.text((Xp(i)+4, Tp+42), t, fill=(60, 60, 60), font=FN(15))
band(192.33, (190, 190, 198), '지금 구름 Y192.33–196(바닐라) — 로비 고원 땅 바로 위', 420)
band(320, (120, 170, 235), '★ 데이터팩 구름 Y320–324 — 세계 꼭대기 위', L+10)
band(280, (230, 150, 60), '다른 안 Y280 — 화산·북부 최고봉·바람마을 높은 구조물이 구름을 뚫음', 420, dash=True)
d.line([(L, Y(63)), (R, Y(63))], fill=(60, 110, 200), width=1); d.text((L+10, Y(63)-22), '바다 Y63', fill=(60, 110, 200), font=FN(15))
d.text((L, 18), '구름 높이 단면 — 로비 고원(서남) → 바람 고원(동북), 정본 세계 판독', fill=(20, 20, 20), font=FN(24, True))
d.text((L, B+12), f'단면 길이 {len(pts)}칸 · 초록 = 땅(단단한 블록 맨 위, 건물 벽·지붕 포함), 갈색 줄 = 나무·소품, 파랑 = 물. 위 띠 두께 4칸은 26.2 jar CloudRenderer 상수(4.0)로 본 값', fill=(90, 90, 90), font=FN(15))
# 오른쪽 막대: 지역별 높이
bx0 = 1310; bars =[('로비 고원', H['로비 고원']), ('바람 고원', H['바람 고원']), ('화산', H['화산']), ('북부 설산', H['북부 설산']), ('쌍둥이산', H['쌍둥이산'])]
d.text((bx0, 52), '지역별 지반 높이(5–95% 막대 · 점 = 가장 높은 땅)', fill=(30, 30, 30), font=FN(16, True))
bw = 62
for j, (nm, r) in enumerate(bars):
    x = bx0+30+j*(bw+60)
    lo, hi = r['고원지반_5_95']; md = r['고원지반_중앙값']; mx = r['지반최고']
    d.rectangle([x, Y(hi), x+bw, Y(lo)], fill=(160, 185, 120)); d.line([(x, Y(md)), (x+bw, Y(md))], fill=(40, 70, 30), width=3)
    d.ellipse([x+bw/2-5, Y(mx)-5, x+bw/2+5, Y(mx)+5], fill=(180, 60, 50)); d.text((x+bw/2+8, Y(mx)-9), str(mx), fill=(150, 40, 30), font=FN(14))
    d.text((x-4, B+8), nm, fill=(50, 50, 50), font=FN(14))
for yb, col in ((192.33, (205, 205, 210)), (320, (120, 170, 235))):
    d.rectangle([bx0+10, Y(yb+4), W-30, Y(yb)], fill=col)
for x in range(bx0+10, W-30, 14): d.line([(x, Y(280)), (x+8, Y(280))], fill=(230, 150, 60), width=2)
d.line([(bx0+10, Y(63)), (W-30, Y(63))], fill=(60, 110, 200))
out = ROOT/'CLI작업장'/'Preview'/'16-0'/'섬과높이_구름단면.png'; im.save(out); print(out)
