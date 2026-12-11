"""가운데 들 길 설계 그림(읽기만): 위에서 본 전/후 + 노선·들를 점·소재(길 안 이음) 표시.
python -I -X utf8 p2_가운데들길그림.py [x0 z0 x1 z1 축소 이름]"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(C.HERE/'판독_가운데들.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
s = np.load(C.HERE/'설계_가운데들길.npz'); J = json.load(open(C.HERE/'설계_가운데들길.json', encoding='utf8'))
ROAD = s['ROAD']; RID = s['RID']; STEP1 = s['STEP1']
if len(sys.argv) > 5: x0, z0, x1, z1 = [int(v) for v in sys.argv[1:5]]; k = float(sys.argv[5]); tag = sys.argv[6]
else: x0, z0, x1, z1, k, tag = 1900, 1600, 3800, 2800, 0.62, '전체'
sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
base = C.shade_rgb(d['rgb'][sl], d['vy'][sl]).astype(np.float32)
after = base.copy()
after[ROAD[sl]] = (150, 122, 65); after[STEP1[sl]] = (110, 70, 50)
def enhance(img, mark):       # 축소해도 보이게 길 칸을 두껍게 칠한 판
    from scipy import ndimage as nd
    m = nd.binary_dilation(mark, iterations=2)
    o = img.copy(); o[m] = (235, 190, 60); return o
W_, H_ = int((x1-x0)*k), int((z1-z0)*k)
A = Image.fromarray(base.astype(np.uint8)).resize((W_, H_), Image.LANCZOS)
Bi = Image.fromarray(enhance(base, ROAD[sl]).astype(np.uint8)).resize((W_, H_), Image.LANCZOS)
pad = 36
can = Image.new('RGB', (W_*2+pad*2+10, H_+pad+150), 'white'); can.paste(A, (pad, pad)); can.paste(Bi, (pad*2+W_+10, pad)); dr = ImageDraw.Draw(can)
def P(x, z, i): return (pad+i*(W_+pad+10)+(x-x0)*k, pad+(z-z0)*k)
for i in (0, 1):
    for x in range((x0//100+1)*100, x1, 100):
        X = P(x, z0, i)[0]; dr.line([X, pad-6, X, pad], fill='black')
        if x % 500 == 0 or (x1-x0) < 1300: dr.text((X-14, pad-22), str(x), fill='black', font=FS)
    for z in range((z0//100+1)*100, z1, 100):
        Z = P(x0, z, i)[1]; dr.line([pad+i*(W_+pad+10)-6, Z, pad+i*(W_+pad+10), Z], fill='black')
        if z % 500 == 0 or (z1-z0) < 1300: dr.text((pad+i*(W_+pad+10)-34, Z-8), str(z), fill='black', font=FS)
for nm, (x, z, r) in list(J['소재'].items())+list(J['기타지킬곳'].items()):
    if not (x0 <= x < x1 and z0 <= z < z1): continue
    for i in (0, 1):
        a, b = P(x, z, i); rr = r*k
        dr.ellipse([a-rr, b-rr, a+rr, b+rr], outline=(200, 30, 30), width=2)
        dr.text((a+4, b-8), nm, fill=(170, 0, 0), font=FS)
cols = [(230, 60, 160), (30, 110, 230), (20, 160, 120)]
for ri, r in enumerate(J['노선']):
    for (nm, _, _), (x, z) in zip(r['점'], r['실제점']):
        if not (x0 <= x < x1 and z0 <= z < z1): continue
        a, b = P(x, z, 1); dr.ellipse([a-5, b-5, a+5, b+5], fill=cols[ri], outline='white')
        dr.text((a+7, b+2), nm, fill=cols[ri], font=FS)
dr.text((pad, 6), '지금(정본 판독)', fill='black', font=FB); dr.text((pad*2+W_+10, 6), '시안: 노랑 = 새 흙길(그림에서 보이게 두껍게 칠함)', fill='black', font=FB)
y = H_+pad+8
dr.text((pad, y), f"새 흙길 {J['수치']['길칸']:,}칸(폭 2–4), 1단 턱 반블록 {J['수치']['턱반블록칸']:,}칸, 이웃 2단 남음 {J['수치']['이웃2단남음']}. 빨간 원 = 가운데 들 소재·지킬 곳(길이 들어가지 않는 범위)", fill='black', font=FS)
for ri, r in enumerate(J['노선']):
    dr.text((pad, y+22+ri*20), f"● {r['이름']}: {r['들머리']} → {r['날머리']}, 중심선 {len(r['중심선'])}칸, 높이 Y{r['높이'][0]}–{r['높이'][1]}", fill=cols[ri], font=FS)
out = C.PV/f'설계시안_가운데들길_위_{tag}.png'; can.save(out); print(out, can.size)
