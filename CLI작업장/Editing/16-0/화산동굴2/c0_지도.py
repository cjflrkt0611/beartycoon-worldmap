# 고리 방 확대 평면(읽기만, 살핌용): 서는 높이 색, 용암, 폭포, FEAT 테두리, 10칸 눈금 → c0_지도.png
import sys, json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
K = json.load(open(OLD/'w보정_T_표.json', encoding='utf8'))['keys']; C = Q.cls(K)
FEAT = np.load(OLD/'w설계.npz')['FEAT']
x0, x1, z0, z1 = [int(a) for a in sys.argv[1:5]] if len(sys.argv) > 4 else (995, 1145, 1035, 1170)
ylo, yhi = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (120, 200)
S = 6
sub = T[ylo-Y0:yhi-Y0, z0-Z0:z1-Z0, x0-X0:x1-X0]
st = np.zeros(sub.shape, bool); st[1:-2] = C['PASS'][sub[1:-2]] & C['PASS'][sub[2:-1]] & C['SUP'][sub[:-3]]
lv = C['LAVA'][sub]
fall = np.vectorize(lambda i: 'level=8' in K[i])(np.arange(len(K)))[sub] & lv
# 위에서 첫 빈 구간 아래 서는 칸: 가장 낮은 서는 칸(고리 바닥) 대신, 밑에서 첫 서는 칸
has = st.any(0); fy = np.where(has, np.argmax(st, 0)+ylo, -1)
img = Image.new('RGB', ((x1-x0)*S, (z1-z0)*S+30), (60, 55, 52)); d = ImageDraw.Draw(img)
for z in range(z1-z0):
    for x in range(x1-x0):
        c = (60, 55, 52)
        if fy[z, x] > 0:
            v = (fy[z, x]-128)/30; v=float(np.clip(v,0,1)); c = (int(60+195*v), int(40+200*v), int(160-140*v))
        if lv[:, z, x].any() and (fy[z, x] < 0 or lv[:max(fy[z, x]-ylo, 1), z, x].any()): c = (240, 120, 20)
        if fall[:, z, x].sum() > 5: c = (255, 230, 60)
        d.rectangle([x*S, z*S, x*S+S-1, z*S+S-1], fill=c)
        f = FEAT[z+z0-Z0, x+x0-X0]
        if f in (1, 2, 3, 4, 5, 6): d.rectangle([x*S+2, z*S+2, x*S+3, z*S+3], fill=[0, (255, 255, 255), (255, 0, 255), (0, 255, 255), (0, 0, 0), (255, 0, 0), (255, 255, 0)][f])
for x in range(x0, x1):
    if x % 10 == 0: d.line([(x-x0)*S, 0, (x-x0)*S, (z1-z0)*S], fill=(255, 255, 255)); d.text(((x-x0)*S+1, (z1-z0)*S+2), str(x), fill=(255, 255, 255))
for z in range(z0, z1):
    if z % 10 == 0: d.line([0, (z-z0)*S, (x1-x0)*S, (z-z0)*S], fill=(255, 255, 255)); d.text((1, (z-z0)*S+1), str(z), fill=(255, 255, 255))
d.text((5, (z1-z0)*S+15), f'서는 높이 Y128(보라)~Y158(노랑) 밑에서 첫 서는 칸, 주황 용암, 노랑 폭포, 점: 흰1 분홍2 하늘3 검4 빨5 노6', fill=(255, 255, 255))
out = HERE/(sys.argv[7] if len(sys.argv) > 7 else 'c0_지도.png'); img.save(out); print(out)
