"""15-0 4번 삼각형 배치 — 2단계 자리별 시안 그림(월드 쓰기 없음).
자리마다: 위에서 본 새 언덕(등고선) / 동선 위 공백 지점 눈높이 지금 / 같은 자리 언덕·건물 넣은 뒤.
언덕: 한쪽이 가파르고 반대쪽이 완만한 삼각 봉우리(꼭짓점을 동선 반대쪽으로 조금 밀고, 타원·잡음). 건물은 설계도 크기 상자(어두운 색)로만.
결과: Preview/15-0/삼각_시안_1.png …, Editing/15-0/삼각_시안.json"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WS/'Editing/12-2'))
import os; os.environ.setdefault('C12_REGION', '.')
import c12
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', s)
d = np.load(WS/'Editing/12-2/판독_전체_20261207.npz')
GR = d['ground'].astype(np.int32); TOP = d['top'].astype(np.int32); FL = d['fluid'].astype(np.int32)
GR[GR == GR.min()] = -64
WET = FL > GR; H = np.where(WET, FL, GR); TOPV = np.maximum(TOP, H)
RGB = c12.surf_rgb(d['names'], d['gname'], d['above'], d['biomes'], d['biome'])
J = json.load(open(WS/'Editing/15-0/삼각_조사.json', encoding='utf8'))
picks = J['st']['후보']; gaps = J['gaps']; routes = J['routes']
# 건물 맡김(같은 것 반복 없음). (설계도 번호, 이름, 가로, 높이, 세로, 정상 보상)
ASSIGN = {1: ('b149', '전망 망루 2', 18, 40, 16, '전망대(쌍둥이산·엘프 호수 조망)'), 2: ('b151', '순례자 제단', 18, 18, 14, '제단 + 보물 상자'),
          3: ('b148', '전망 망루 1', 24, 36, 14, '전망대(화산 조망)'), 4: ('b153', '거석 고리', 38, 18, 38, '고리 가운데 제단 + 상자'),
          5: ('b104', '도로 사당 2', 28, 24, 32, '사당 안 상자'), 6: ('b162', '기사 성상', 14, 24, 14, '성상 발치 상자'),
          7: ('새', '새 설계도: 무너진 봉화탑', 16, 34, 16, '봉화대 꼭대기 전망 + 상자'), 8: ('b164', '폐허 아치 문', 26, 22, 10, '아치 밑 상자'),
          9: ('b163', '돌무덤 케른', 22, 16, 14, '케른 속 상자'), 10: ('b103', '도로 사당 1', 24, 22, 28, '사당 안 상자'),
          11: ('b106', '수로 폐허 2', 32, 20, 22, '작은 탑 위 상자'), 12: ('b105', '수로 폐허 1', 26, 20, 24, '상자'),
          13: ('b158', '쉼터 정자', 11, 13, 9, '정자 아래 상자'), 14: ('b154', '여행자 오두막', 13, 14, 11, '오두막 안 상자'),
          15: ('b165', '표석 1', 12, 14, 12, '표석 옆 상자'), 16: ('b156', '갈림길 이정표', 7, 11, 7, '없음'), 17: ('b159', '여행자 야영지', 15, 6, 12, '야영지 상자')}
SIZE = {'대': (35, 110), '중': (22, 75), '소': (10, 42)}   # 언덕 높이, 반지름
picks[15]['크기'] = '소'                                    # 16번은 공백 5점뿐 → 소(이정표만)
for p in picks:
    if p['no'] == 2 or p['no'] == 5: p['크기'] = '중'      # 엘프 둘레는 1번 대가 맡음 → 중
def nz(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), sig); return a / (a.std() + 1e-9)
def hill(p):
    hh, R = SIZE[p['크기']]; cx, cz = p['x'], p['z']
    # 가장 가까운 동선 점 → 언덕 꼭짓점을 동선 반대로 R*0.25 밀고, 동선 쪽 면은 완만(오르는 길), 반대쪽은 가파름
    allp = np.array([q for r in routes.values() for q in r]); k = np.argmin(np.hypot(allp[:, 0] - cx, allp[:, 1] - cz))
    vx, vz = cx - allp[k, 0], cz - allp[k, 1]; L_ = math.hypot(vx, vz) or 1; ux, uz = vx / L_, vz / L_
    r0 = int(R * 1.6); x0, z0 = cx - r0, cz - r0
    zz, xx = np.mgrid[z0:z0 + 2 * r0, x0:x0 + 2 * r0].astype(float)
    a = (xx - cx) * ux + (zz - cz) * uz; b = -(xx - cx) * uz + (zz - cz) * ux        # a: 동선 반대 방향
    sh = (2 * r0, 2 * r0)
    rr = np.hypot(np.where(a > 0, a / (R * 0.65), a / (R * 1.25)), b / (R * 0.85)) + 0.18 * nz(sh, R / 6, p['no'])
    add = hh * np.clip(1 - rr, 0, 1) ** 1.25 + 2.0 * nz(sh, 4, p['no'] + 50) * (rr < 1)
    base = H[z0:z0 + 2 * r0, x0:x0 + 2 * r0].astype(float)
    peak = int(np.unravel_index(np.argmax(add), add.shape)[0] + z0), int(np.unravel_index(np.argmax(add), add.shape)[1] + x0)
    new = np.maximum(base, base + np.clip(add, 0, None))
    return x0, z0, base, new, peak, (ux, uz)
def eye(h, rgb, x0, z0, cam, look, W=440, Hh=230, canopy=None):
    yaw = (math.degrees(math.atan2(-(look[0] - cam[0]), look[1] - cam[2]))) % 360
    dist = math.hypot(look[0] - cam[0], look[1] - cam[2])
    return c12.eye_render(h, rgb, x0, z0, cam, yaw, pitch=2, W=W, H=Hh, fov=70, maxd=min(340, dist + 60), canopy=canopy)
cards = []; info = []
for p in picks:
    A = ASSIGN[p['no']]; x0, z0, base, new, (pz, px), (ux, uz) = hill(p)
    hh = float(np.clip(new - base, 0, None).max())
    # 건물 상자를 꼭대기에
    bw, bh_, bl = A[2], A[3], A[4]
    gpk = int(round(new[pz - z0, px - x0]))
    bx0, bz0 = px - bw // 2, pz - bl // 2
    # 시점: 덮는 공백점 가운데 거리 200–300에 가장 가까운 것
    G = np.array([(g[2], g[3]) for g in gaps]); dd = np.hypot(G[:, 0] - px, G[:, 1] - pz)
    def clear(k_):
        x_, z_ = int(G[k_, 0]), int(G[k_, 1]); ey = H[z_, x_] + 1.6
        if (TOPV[max(0, z_ - 3):z_ + 4, max(0, x_ - 3):x_ + 4] > H[z_, x_] + 2).any(): return False      # 머리 위·바로 옆 가림
        L_ = math.hypot(px - x_, pz - z_); t = np.linspace(0, 1, int(L_))[1:]; t = t[t * L_ < L_ - 30]
        xs = (x_ + (px - x_) * t).astype(int); zs = (z_ + (pz - z_) * t).astype(int)
        return bool((TOPV[zs, xs] < ey + (gpk + bh_ - ey) * t).all())
    def cone(k_):
        x_, z_ = int(G[k_, 0]), int(G[k_, 1]); ey = H[z_, x_] + 1.6; a0 = math.atan2(pz - z_, px - x_); bad = 0
        for da in np.radians(np.arange(-30, 31, 6)):
            for r_ in range(4, 40, 3):
                xx_ = int(x_ + r_ * math.cos(a0 + da)); zz_ = int(z_ + r_ * math.sin(a0 + da))
                if 0 <= xx_ < 6000 and 0 <= zz_ < 6000 and TOPV[zz_, xx_] > ey + r_ * 0.05: bad += 1
        return bad
    sc = []
    for k_ in np.argsort(np.abs(dd - 240))[:200]:
        if dd[k_] > 320 or dd[k_] < 120 or not clear(k_): continue
        sc.append((cone(k_) * 25 + abs(dd[k_] - 240), int(k_)))
    j = min(sc)[1] if sc else None
    if j is None: j = int(np.argmin(np.abs(dd - 240))); print('맑은 시점 없음', p['no'])
    cxp, czp = int(G[j, 0]), int(G[j, 1])
    # 큰 창(시점~자리 포함)
    X0, Z0 = min(cxp, x0) - 40, min(czp, z0) - 40; X1, Z1 = max(cxp, x0 + new.shape[1]) + 40, max(czp, z0 + new.shape[0]) + 40
    X0, Z0 = max(0, X0), max(0, Z0); X1, Z1 = min(6000, X1), min(6000, Z1)
    hb = GR[Z0:Z1, X0:X1].copy(); fl = FL[Z0:Z1, X0:X1]; rgb = RGB[Z0:Z1, X0:X1].copy()
    tr = d['tree'][Z0:Z1, X0:X1]; tp = TOP[Z0:Z1, X0:X1]
    can = (np.where(tr, hb + 2, 999), np.where(tr, tp, -999))
    cam = (cxp + 0.5, H[czp, cxp] + 1.6, czp + 0.5)
    im0 = eye(hb, rgb, X0, Z0, cam, (px, pz), canopy=can)
    ha = hb.copy(); sl = (slice(z0 - Z0, z0 - Z0 + new.shape[0]), slice(x0 - X0, x0 - X0 + new.shape[1]))
    raise_ = np.clip(new - base, 0, None)
    ha[sl] = np.where(raise_ > 0.5, np.round(base + raise_).astype(int) - 0, ha[sl]) if True else ha[sl]
    rgb2 = rgb.copy(); rgb2[sl][raise_ > 3] = rgb2[sl][raise_ > 3] * 0.9 + np.array([20, 10, 0]) * 0.1
    bs = (slice(bz0 - Z0, bz0 - Z0 + bl), slice(bx0 - X0, bx0 - X0 + bw)); ha[bs] = gpk + bh_; rgb2[bs] = (95, 70, 55)
    can2 = (np.where(tr & ~(raise_ > 0.5) if False else tr, hb + 2, 999), np.where(tr, tp, -999))
    can2[0][sl] = np.where(raise_ > 0.5, 999, can2[0][sl]); can2[1][sl] = np.where(raise_ > 0.5, -999, can2[1][sl])
    im1 = eye(ha, rgb2, X0, Z0, cam, (px, pz), canopy=can2)
    # 위에서 본 언덕
    k = 2; top = np.round(new).astype(int)
    tv = c12.top_rgb(top, RGB[z0:z0 + new.shape[0], x0:x0 + new.shape[1]])
    tv = tv.copy(); ci = (top % 4 == 0) & (np.roll(top, 1, 1) != top); tv[ci & (raise_ > 1)] = (90, 60, 30)
    tv[bz0 - z0:bz0 - z0 + bl, bx0 - x0:bx0 - x0 + bw] = (60, 40, 30)
    tim = Image.fromarray(tv).resize((230, 230)); dr = ImageDraw.Draw(tim)
    s_ = 230 / new.shape[0]
    dr.line([((new.shape[1] / 2) * s_, (new.shape[0] / 2) * s_), ((new.shape[1] / 2 - ux * 60) * s_, (new.shape[0] / 2 - uz * 60) * s_)], fill=(255, 255, 255), width=2)
    dr.text((4, 212), '흰 선 = 동선 쪽(완만한 면)', fill=(255, 255, 255), font=F(12), stroke_width=2, stroke_fill=(0, 0, 0))
    W_ = 230 + 440 * 2 + 16; card = Image.new('RGB', (W_, 270), (25, 25, 25)); card.paste(tim, (0, 34)); card.paste(im0, (238, 34)); card.paste(im1, (238 + 448, 34))
    dc = ImageDraw.Draw(card)
    dc.text((6, 6), f"{p['no']}번 {p['크기']}형 · ({px}, {pz}) 땅 Y{int(base[pz - z0, px - x0])} → 언덕 +{int(hh)} · {A[1]}({A[0]}) · 정상: {A[5]} · 동선 {', '.join(p['동선'])}", fill=(255, 255, 255), font=F(15, True))
    dc.text((244, 38), f'지금: 동선 ({cxp},{czp})에서 {int(dd[j])}칸', fill=(255, 255, 255), font=F(13), stroke_width=2, stroke_fill=(0, 0, 0))
    dc.text((244 + 448, 38), '언덕·건물 넣은 뒤(건물은 상자로만)', fill=(255, 255, 255), font=F(13), stroke_width=2, stroke_fill=(0, 0, 0))
    cards.append(card)
    info.append(dict(no=p['no'], 크기=p['크기'], 자리=(px, pz), 땅Y=int(base[pz - z0, px - x0]), 언덕높이=int(hh), 건물=A[1], 설계도=A[0], 정상보상=A[5], 동선=p['동선'], 덮는공백점=p['덮는공백점'], 시점=(cxp, czp), 시점거리=int(dd[j])))
    print(info[-1], flush=True)
for i in range(0, len(cards), 6):
    grp = cards[i:i + 6]; out = Image.new('RGB', (grp[0].size[0], sum(c.size[1] + 6 for c in grp)), (0, 0, 0)); y = 0
    for c in grp: out.paste(c, (0, y)); y += c.size[1] + 6
    out.save(WS/f'Preview/15-0/삼각_시안_{i // 6 + 1}.png')
json.dump(info, open(WS/'Editing/15-0/삼각_시안.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
