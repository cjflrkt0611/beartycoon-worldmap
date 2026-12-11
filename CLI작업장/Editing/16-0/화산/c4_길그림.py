# 길 그림: 노선 전체(위) + 눈높이 전/후(텍스처, ★B, 물 걷기·지형 고침 함께 얹음) (읽기만)
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, hv
OPT = sys.argv[1] if len(sys.argv) > 1 else 'B'
J = json.load(open(hc.HERE/'길노선.json', encoding='utf8')); R = {r['이름']: r['점'] for r in J['노선']}
S0 = hv.Surf(); S1 = S0.copy()
for nm in ('물설계', '지형설계', f'길설계_{OPT}'):
    X, Y, Z, AK, BK = hv.load_plan(nm); S1.apply([(X, Y, Z, AK)])
# ---- 노선 전체
AX0, AZ0, AX1, AZ1 = J['상자']
im = hv.top_img(S1, (AX0, AZ0, AX1, AZ1), 1); dr = ImageDraw.Draw(im)
g = np.load(hc.HERE/f'길칸_{OPT}.npz'); keep = g['DPKEEP']; conv = g['DPCONV']
ov = np.array(im).astype(np.float32)
ov[g['ROAD']] = ov[g['ROAD']]*0.3+np.array([255, 70, 0])*0.7
ov[conv] = ov[conv]*0.3+np.array([255, 200, 0])*0.7
ov[keep] = ov[keep]*0.3+np.array([160, 90, 30])*0.7
im = Image.fromarray(ov.astype(np.uint8)); dr = ImageDraw.Draw(im)
for nm, p in R.items():
    x, z = p[-1]; dr.ellipse([x-AX0-5, z-AZ0-5, x-AX0+5, z-AZ0+5], outline='white', width=2)
    dr.text((x-AX0+8, z-AZ0-9), nm, fill='white', font=hv.FS, stroke_width=2, stroke_fill='black')
lg = Image.new('RGB', (im.width, im.height+44), 'white'); lg.paste(im, (0, 44)); d = ImageDraw.Draw(lg)
d.text((6, 2), '화산 길 ★B안 (위 = 북, 1칸 = 1화소). 주황 = 새 길(큰길 4칸·가지 3칸), 노랑 = 화산 지면 위 흙길 → 같은 재질로 바꿈, 갈색 = 잔디 위 R4 흙길(그대로)', fill='black', font=hv.FS)
d.text((6, 22), '흰 동그라미 = 노선 끝(목적지). 용암(주황빨강)은 건너지 않음 — 동쪽 둑길(원래 있는 높은 둑)로 북쪽에 감.', fill='black', font=hv.FS)
lg.save(hc.PV/'화산_길_노선.png'); print('노선', lg.size)
# ---- 눈높이 전/후
def cam(route, fr, k):
    p = R[route]; i = int(len(p)*fr); return p[i], p[min(i+k, len(p)-1)]
VIEWS = [('마을 동쪽 큰길에서 정상 쪽(북서)', (1165, 1566), (1048, 1204)),
         ('온천2 곁 큰길에서 온천 쪽', (1297, 1439), (1352, 1372)),
         ('중턱 성문 앞(신전 쪽, 서쪽을 봄)', (1268, 1249), (1215, 1250)),
         ('남쪽 비탈 굽잇길(아래에서 위로)', *cam('중턱 성문 동쪽 문 앞(신전)', 0.62, 20)),
         ('동쪽 둑길(용암 위 높은 둑) 북쪽으로', (1357, 1151), (1327, 1055)),
         ('정상 오름길(위쪽 굽이)', *cam('화산 정상(남쪽 테두리)', 0.72, 25))]
rows = []
for t, (cx, cz), (tx, tz) in VIEWS:
    yaw = math.degrees(math.atan2(tz-cz, tx-cx)); D = math.hypot(tx-cx, tz-cz)
    ey = float(S1.HT[cz-S1.Z0, cx-S1.X0])+2.6; ty = float(S1.HT[tz-S1.Z0, tx-S1.X0])
    ty = ey+(ty-ey)*0.45 if D > 150 else ty
    a = hv.eye_tex(S0, cx, cz, ey, yaw, W=700, Hs=360, target=(D, ty)); b = hv.eye_tex(S1, cx, cz, ey, yaw, W=700, Hs=360, target=(D, ty))
    rows.append(hv.pair(a, b, f'지금 — {t}', f'후(★{OPT})', f'/tp @s {cx} {int(ey)-1} {cz}  바라보는 방향 {round(yaw) % 360}° (0=동, 90=남, 180=서, 270=북)'))
out = Image.new('RGB', (rows[0].size[0], sum(r.size[1] for r in rows)), 'white'); y = 0
for r in rows: out.paste(r, (0, y)); y += r.size[1]
out.save(hc.PV/'화산_길_눈높이.png'); print('눈높이', out.size)
