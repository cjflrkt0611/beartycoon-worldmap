# 물 걷기 전/후 그림: 자리별 위에서 본 그림 모음 + 눈높이 전/후 (읽기만)
import sys, json
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, hv
X, Y, Z, AK, BK = hv.load_plan('물설계')
S0 = hv.Surf(); S1 = S0.copy(); S1.apply([(X, Y, Z, AK)])
st = json.load(open(hc.HERE/'물설계.json', encoding='utf8'))['자리']
rows = {r['id']: r for r in json.load(open(hc.HERE/'물무리_분류.json', encoding='utf8'))}
# 자리별 위에서 본 전/후
P = 300; panels = []
for s in st:
    r = rows[s['id']]; m = 18
    x0, z0, x1, z1 = r['x0']-m, r['z0']-m, r['x1']+m, r['z1']+m
    if max(x1-x0, z1-z0) < 70:
        cx, cz = (x0+x1)//2, (z0+z1)//2; x0, x1, z0, z1 = cx-35, cx+35, cz-35, cz+35
    k = max(1, int(P/max(x1-x0, z1-z0)))
    a = hv.top_img(S0, (x0, z0, x1, z1), k); b = hv.top_img(S1, (x0, z0, x1, z1), k)
    im = hv.pair(a, b, f"{s['id']}번 지금 ({r['cx']},{r['cz']})", f"후: {s['방식']}")
    panels.append(im)
cols = 2; W_ = max(p.size[0] for p in panels); H_ = max(p.size[1] for p in panels)
sheet = Image.new('RGB', (cols*(W_+10), ((len(panels)+1)//2)*(H_+10)), 'white')
for n, p in enumerate(panels): sheet.paste(p, ((n % cols)*(W_+10), (n//cols)*(H_+10)))
sheet.save(hc.PV/'화산_물_자리별_위.png'); print('자리별', sheet.size)
# 전체 위에서 본 전/후(작게)
box = (192, 128, 2048, 2112); k = 1
a = hv.top_img(S0, box, 1).resize((928, 992)); b = hv.top_img(S1, box, 1).resize((928, 992))
for im in (a, b):
    d = ImageDraw.Draw(im)
    for s in st:
        cx, cz = s['자리']; px, pz = (cx-192)/2, (cz-128)/2
        d.ellipse([px-14, pz-14, px+14, pz+14], outline=(255, 0, 255), width=3); d.text((px+15, pz-10), str(s['id']), fill='white', font=hv.FB, stroke_width=2, stroke_fill='black')
hv.pair(a, b, '지금 (분홍 동그라미 = 걷을 물 자리)', '후 (온천·건물 안 물·경계 밖 물은 그대로)').save(hc.PV/'화산_물_전체_위.png')
# 눈높이
VIEWS = [('7번 호수(북동 초지) → 메움', 1860, 625, 280, 70, 8),
         ('6번 호수와 북동 미니화산 → 메움', 1735, 550, 300, 70, 8),
         ('9번 곧은 물 홈(서쪽 초지) → 굽은 마른 균열', 421, 628, 330, 30, 6),
         ('5번 네모 물(북서 초지) → 마른 균열', 532, 478, 300, 35, 6),
         ('16번 서쪽 비탈 못 → 식은 분출구', 786, 1185, 250, 40, 6),
         ('14번 동쪽 비탈 못 → 용암 고임', 1292, 1039, 90, 40, 6),
         ('13번 북서 비탈 못 → 마른 화구', 909, 874, 60, 40, 6)]
rows_ = []
for t, tx, tz, yaw, D, up in VIEWS:
    ex, ez, ey, ty = hv.cam_for(S0, tx, tz, yaw, D, up)
    a = hv.eye_img(S0, ex, ez, 0, yaw, W=760, Hs=360, far=360, ey=ey, target=(D, ty)); b = hv.eye_img(S1, ex, ez, 0, yaw, W=760, Hs=360, far=360, ey=ey, target=(D, ty))
    rows_.append(hv.pair(a, b, f'지금 — {t}', '후', f'카메라 /tp @s {ex} {int(ey)} {ez} (땅 위 {up}칸, 공중일 수 있음)  바라보는 방향 {yaw}° (0=동, 90=남, 180=서, 270=북), 목표 {D}칸 앞'))
eye = Image.new('RGB', (rows_[0].size[0], sum(r.size[1] for r in rows_)), 'white')
y = 0
for r in rows_: eye.paste(r, (0, y)); y += r.size[1]
eye.save(hc.PV/'화산_물_눈높이.png'); print('눈높이', eye.size)
