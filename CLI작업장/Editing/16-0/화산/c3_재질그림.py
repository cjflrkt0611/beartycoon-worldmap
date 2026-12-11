# 길 재질 세 안 눈높이 비교(텍스처) — 지금 / A / B / C (읽기만)
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, hv
J = json.load(open(hc.HERE/'길노선.json', encoding='utf8')); R = {r['이름']: r['점'] for r in J['노선']}
S0 = hv.Surf(); X, Y, Z, AK, BK = hv.load_plan('물설계'); S0w = S0.copy(); S0w.apply([(X, Y, Z, AK)])
OPTS = {}
for o in 'ABC':
    s = S0w.copy(); X, Y, Z, AK, BK = hv.load_plan(f'길설계_{o}'); s.apply([(X, Y, Z, AK)]); OPTS[o] = s
NAME = {o: json.load(open(hc.HERE/f'길설계_{o}.json', encoding='utf8'))['재질'] for o in 'ABC'}
VIEWS = [('돌 비탈(동쪽 순환 턱길, 중턱 → 둑길)', '동쪽 둑길 북쪽 끝(순환 턱길)', 0.22, 14),
         ('풀 비탈(마을 → 온천2 쪽 큰길)', '중턱 성문 동쪽 문 앞(신전)', 0.06, 14),
         ('높은 비탈(정상 오름길)', '화산 정상(남쪽 테두리)', 0.80, 12)]
rows = []
for t, rn, fr, k in VIEWS:
    p = R[rn]; i = int(len(p)*fr); (cx, cz), (tx, tz) = p[i], p[min(i+k, len(p)-1)]
    yaw = math.degrees(math.atan2(tz-cz, tx-cx))
    s1 = OPTS['B']; ey = float(s1.HT[cz-s1.Z0, cx-s1.X0])+2.6
    ty = float(s1.HT[tz-s1.Z0, tx-s1.X0]); D = math.hypot(tx-cx, tz-cz)
    ims = [hv.eye_tex(S0, cx, cz, ey, yaw, W=520, Hs=320, target=(D, ty))]+[hv.eye_tex(OPTS[o], cx, cz, ey, yaw, W=520, Hs=320, target=(D, ty)) for o in 'ABC']
    W_ = 520; row = Image.new('RGB', (W_*4+30, 320+56), 'white'); d = ImageDraw.Draw(row)
    labs = ['지금'] + [f'{o}안: {NAME[o]}' for o in 'ABC']
    for n, im in enumerate(ims):
        row.paste(im, (n*(W_+10), 28)); d.text((n*(W_+10)+4, 4), labs[n], fill='black' if n == 0 else 'darkred', font=hv.FS)
    d.text((4, 352), f'{t} — 카메라 /tp @s {cx} {int(ey)-1} {cz}, 바라보는 방향 {round(yaw)}° (0=동, 90=남, 180=서, 270=북)', fill='black', font=hv.FS)
    rows.append(row)
out = Image.new('RGB', (rows[0].size[0], sum(r.size[1] for r in rows)), 'white'); y = 0
for r in rows: out.paste(r, (0, y)); y += r.size[1]
out.save(hc.PV/'화산_길_재질비교.png'); print(out.size)
