# -*- coding: utf-8 -*-
"""12-14 M4 시안 그림: 배치(전체 지도) + 대표 3곳 전/후(눈높이·위에서). 세계는 읽기만."""
import sys, os, json
W_ = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261128_2014'
os.environ['C12_REGION'] = W_+r'\dimensions\minecraft\overworld\region'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-2')
from c12 import *
import fullmap
os.environ['C12_REGION'] = W_+r'\dimensions\minecraft\overworld\region'
fullmap.TAG = '20261128_2014'; fullmap.W_ = W_
E14 = ROOT/'CLI작업장'/'Editing'/'12-14'
VILL = {'로비': (3088, 3219, 200), '화산': (1190, 1255, 150), '엘프': (1030, 2870, 150), '툰드라 성채': (4420, 600, 150), '바람': (5030, 1760, 150), '사막': (5160, 3700, 150), '늪·학원': (1783, 4440, 150),
        '버려진 섬': (3000, 4450, 150), '아칼라': (3720, 4450, 150), '멜레멜레': (3820, 5080, 150), '포니': (3100, 5080, 150)}
if __name__ == '__main__':
    J = json.load(open(E14/'M4_계산.json', encoding='utf8')); R = J['경로']
    d, out = fullmap.render()
    T = d['top'].astype(np.float32); G = d['ground'].astype(np.float32)
    # ---------------- 배치 그림(3000×3000, 1점 = 2칸)
    im = Image.fromarray(out).resize((3000, 3000), Image.BOX).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov); S = 0.5
    for v in range(0, 6001, 500):
        p = min(int(v*S), 2999); dr.line([(p, 0), (p, 3000)], fill=(255, 255, 255, 50)); dr.line([(0, p), (3000, p)], fill=(255, 255, 255, 50))
        if v < 6000: dr.text((p+4, 2), f'x {v}', fill=(255, 255, 0, 255), font=FN(18, True), stroke_width=2, stroke_fill=(0, 0, 0, 255)); dr.text((4, p+24), f'z {v}', fill=(255, 255, 0, 255), font=FN(18, True), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for lb, x1, z1, x2, z2 in J['설치상자']: dr.rectangle([min(x1, x2)*S, min(z1, z2)*S, max(x1, x2)*S, max(z1, z2)*S], outline=(255, 0, 255, 255), width=2)
    for n, (x, z, r) in VILL.items():
        dr.ellipse([(x-320)*S, (z-320)*S, (x+320)*S, (z+320)*S], outline=(255, 255, 255, 200), width=2)
        dr.ellipse([(x-r)*S, (z-r)*S, (x+r)*S, (z+r)*S], outline=(255, 220, 0, 230), width=3)
    seen = set(); k = 0
    for r in R:
        pts = [(r['관문자리'][0], r['관문자리'][2])]+[(c['x'], c['z']) for c in r['사슬']]
        if r['사슬'] == [] or r['사슬'][-1]['종류'] != '목적지 표지': pts.append(tuple(r['목적지자리']))
        oks = [c['보임'] for c in r['사슬']]+[r['마지막표지에서_목적지보임']]
        for i in range(len(pts)-1):
            dr.line([(pts[i][0]*S, pts[i][1]*S), (pts[i+1][0]*S, pts[i+1][1]*S)], fill=(60, 255, 90, 255) if oks[min(i, len(oks)-1)] else (255, 50, 50, 255), width=3)
        gx, gz = pts[0]; dr.rectangle([gx*S-6, gz*S-6, gx*S+6, gz*S+6], fill=(255, 220, 0, 255), outline=(0, 0, 0, 255))
        for c in r['사슬']:
            X, Z = c['x']*S, c['z']*S; key = (c['x']//40, c['z']//40)
            if c['종류'] == '목적지 표지': dr.regular_polygon((X, Z, 9), 4, rotation=45, fill=(80, 200, 255, 255) if c['보임'] else (255, 60, 60, 255), outline=(0, 0, 0, 255))
            elif c['종류'].startswith('놓을'): dr.line([(X-7, Z-7), (X+7, Z+7)], fill=(255, 0, 0, 255), width=3); dr.line([(X-7, Z+7), (X+7, Z-7)], fill=(255, 0, 0, 255), width=3)
            else:
                dr.regular_polygon((X, Z, 10), 3, fill=(255, 255, 255, 255) if c['보임'] else (255, 120, 120, 255), outline=(0, 0, 0, 255))
        dx_, dz_ = r['목적지자리']; dr.ellipse([dx_*S-6, dz_*S-6, dx_*S+6, dz_*S+6], fill=(80, 200, 255, 255), outline=(0, 0, 0, 255))
    for n, (x, z, r) in VILL.items(): dr.text((x*S+10, z*S-36), n, fill=(255, 255, 255, 255), font=FN(30, True), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    lg = ['노란 원 = 마을 부지(사용자가 직접 배치) · 흰 원 = 마을에서 320칸(그려지는 한계)', '노란 네모 = 관문(보는 자리) · 흰 세모 = 새 전망 망루(앞 자리에서 보임 확인) · 분홍 세모 = 놓을 수는 있으나 앞 자리에서 안 보임',
          '하늘색 마름모·점 = 목적지(마름모는 높은 표식이 필요한 곳) · 빨간 X = 300칸 안에 놓을 땅 없음(바다 등)', '초록 선 = 시선이 트임(320칸 안) · 빨간 선 = 막힘 · 자주 네모 = 정본 설치 기록 상자']
    dr.rectangle([520, 2820, 2990, 2990], fill=(0, 0, 0, 170))
    for i, t in enumerate(lg): dr.text((534, 2828+i*39), t, fill=(255, 255, 255, 255), font=FN(25))
    dr.text((700, 40), 'M4-A 시안 배치 — 관문에서 다음 목적지까지 "약 300칸마다 다음 표지가 보이게" 놓았을 때 (세계에는 쓰지 않은 설계)', fill=(255, 255, 255, 255), font=FN(32, True), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    Image.alpha_composite(im, ov).convert('RGB').save(OUT/'M4_배치.png', optimize=True)
    # ---------------- 대표 3곳 전/후
    def pick(vn, dest): return [r for r in R if r['마을'] == vn and r['목적지'].startswith(dest)][0]
    REP = [('로비 광장 → 서쪽 진입로 쪽', (3088, 3219), pick('로비', '서쪽 진입로')), ('늪·학원 부지 → 쌍둥이산 보스 제단 쪽', (1783, 4440), pick('늪·학원', '쌍둥이산')), ('로비 북동 진입로 망루 → 바람 고원 쪽(가장 효과 큰 곳)', tuple(pick('로비', '바람')['관문자리'][::2]), pick('로비', '바람'))]
    rows = []
    for title, (vx, vz), r in REP:
        c = r['사슬'][0]; mx, mz = c['x'], c['z']; Hh = 36 if '1' in c['종류'] else (40 if '2' in c['종류'] else 50)
        x0, z0 = max(0, min(vx, mx)-420), max(0, min(vz, mz)-420); x1, z1 = min(6000, max(vx, mx)+420), min(6000, max(vz, mz)+420)
        Tb = T[z0:z1, x0:x1].copy(); rgb = out[z0:z1, x0:x1].astype(np.float32)/np.clip(0.50+0.72*shade(T[z0:z1, x0:x1])[..., None], 0.3, 2)
        fl = d['fluid'][z0:z1, x0:x1].astype(np.float32); fl = np.where(fl > d['ground'][z0:z1, x0:x1], fl, -64)
        Ta = Tb.copy(); rgba = rgb.copy(); g0 = float(G[mz, mx]); a, b = mz-z0, mx-x0
        Ta[a-5:a+6, b-4:b+5] = g0+Hh-10; rgba[a-5:a+6, b-4:b+5] = (150, 142, 128)            # 망루 몸체(바닥 9×11, 실제 설계도는 24×14 계단·버팀 포함)
        Ta[a-7:a+8, b-6:b+7] = np.maximum(Ta[a-7:a+8, b-6:b+7], np.where((np.abs(np.arange(-7, 8))[:, None] >= 6) | (np.abs(np.arange(-6, 7))[None] >= 5), g0+3, 0));
        Ta[a-6:a+7, b-5:b+6] = np.maximum(Ta[a-6:a+7, b-5:b+6], g0+Hh-10); rgba[a-6:a+7, b-5:b+6] = (150, 142, 128)
        Ta[a-7:a+8, b-6:b+7] = np.where(Ta[a-7:a+8, b-6:b+7] >= g0+Hh-10, Ta[a-7:a+8, b-6:b+7], Ta[a-7:a+8, b-6:b+7])
        Ta[a-4:a+5, b-3:b+4] = g0+Hh-4; rgba[a-4:a+5, b-3:b+4] = (96, 70, 48)                # 지붕
        Ta[a-1:a+2, b-1:b+2] = g0+Hh; rgba[a-1:a+2, b-1:b+2] = (255, 170, 40)                 # 꼭대기 불빛
        yaw = (np.degrees(np.arctan2(-(mx-vx), (mz-vz)))) % 360
        cam = (vx+.5, float(G[vz, vx])+1+1.62, vz+.5); dist = np.hypot(mx-vx, mz-vz)
        e0 = eye_render(Tb, rgb, x0, z0, cam, yaw, pitch=3, W=1000, H=480, fov=70, maxd=320, fluid=fl)
        e1 = eye_render(Ta, rgba, x0, z0, cam, yaw, pitch=3, W=1000, H=480, fov=70, maxd=320, fluid=fl)
        # 위에서 본 전/후(1점 = 1칸, 가운데 = 두 점의 중간)
        cx, cz = (vx+mx)//2-x0, (vz+mz)//2-z0; cs = (slice(max(0, cz-260), cz+260), slice(max(0, cx-260), cx+260))
        def tv(Tx, rg, after):
            a_ = top_rgb(Tx, rg, fl)[cs]; im_ = Image.fromarray(a_); ox, oz = x0+cs[1].start, z0+cs[0].start; ticks(im_, ox, oz, 1, 100)
            mark(im_, ox, oz, 1, [(vx, vz, '보는 자리', yaw)]+([(mx, mz, c['종류'], None)] if after else []))
            dd = ImageDraw.Draw(im_); dd.ellipse([vx-ox-320, vz-oz-320, vx-ox+320, vz-oz+320], outline=(255, 255, 255))
            return im_.resize((480, int(480*im_.height/im_.width)))
        t0 = hstack([label(e0, f'눈높이 지금 — /tp @s {vx} {int(G[vz, vx])+1} {vz} 에서 {c["종류"]} 자리 쪽을 봄(시야 320칸까지만 그림)', 16), label(tv(Tb, rgb, False), '위에서 지금(흰 원 = 320칸)', 16)])
        t1 = hstack([label(e1, f'눈높이 안 A — {c["종류"]}({r["사슬"][0]["x"]}, {r["사슬"][0]["z"]}), 거리 {int(dist)}칸, 꼭대기 Y{int(g0+Hh)}', 16), label(tv(Ta, rgba, True), '위에서 안 A', 16)])
        rows.append(label(vstack([t0, t1], 6), f'■ {title} — 다음 목적지 {r["목적지"]}까지 {r["거리"]}칸, 지금 가리는 것: {r["가리는것"]}', 20))
        print(title, 'yaw', int(yaw), '거리', int(dist))
    label(vstack(rows, 14), 'M4-A 시안 대표 3곳 전/후 — 세계에는 쓰지 않은 합성 그림(맨 위 블록 높이 지도 렌더: 나무는 덩어리로 보임. 망루는 크기만 맞춘 덩어리)', 22).save(OUT/'M4_전후.png', optimize=True)
