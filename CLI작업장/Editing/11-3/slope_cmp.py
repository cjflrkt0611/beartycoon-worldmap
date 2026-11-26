r"""설치 도구 둘레 단차: 지금 방식 vs 개선안 모의 비교(09-3c 잰 높이 npz 사용, 세계 안 씀)
python -I -X utf8 -B slope_cmp.py
"""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
Q = WS + r'\QA\09-3c'
CASES = [('언덕', 'hill_v4', (3226, 3431, 3238, 3450), 178), ('언덕 기슭(절벽)', 'cliff_v4', (3154, 3186, 3166, 3205), 173)]
EXC_CLIFF = []   # 기존 건물 상자는 모의에서 그냥 지형으로 봄(두 방식 같은 조건)


def cur_method(ha, D, G):
    """지금 bt_place: 체비쇼프 거리, 1–5 마당=G(높이기 6칸까지), 6–25 칸마다 따로 (직선+smoothstep)/2, 폭=2|차| (4–20)"""
    h = ha.astype(float); t = h.copy(); df = h - G
    yard = (D >= 1) & (D <= 5)
    t[yard] = np.where(h[yard] > G, G, np.where(G - h[yard] <= 6, G, h[yard]))
    ad = np.clip(np.abs(df) * 2, 4, 20)
    u = np.clip((D - 5) / ad, 0, 1)
    s = 0.5 * u + 0.5 * (3 * u * u - 2 * u ** 3)
    tt = G + np.floor(df * s + 0.5)
    m = (D >= 6) & (D <= 25) & (u < 1)
    up = (tt > h) & (tt - h > 6)
    t[m & ~up] = tt[m & ~up]
    return np.round(t).astype(int)


def new_method(ha, De, G, F):
    """개선안: ① 유클리드 거리(둥근 모서리) ② 비탈 폭을 이웃과 같이 정함(높이 차를 넓게 흐림) ③ 마당 3칸 + 비탈 ④ 결과를 한 번 더 흐려 칸마다 따로 꺾이지 않게
    ⑤ 기울기 상한(이웃 차 2칸 넘으면 비탈을 바깥으로 늘림) ⑥ 높이기 상한 없이 쌓되 4칸 넘게 쌓을 곳은 기초(건물 쪽)로 받음"""
    h = ha.astype(float); df = h - G
    YARD = 3
    ring = (De > 0) & (De <= 40)
    adf = nd.gaussian_filter(np.where(ring, np.abs(df), 0), 6) / np.maximum(nd.gaussian_filter(ring.astype(float), 6), 1e-3)
    W = np.clip(adf * 1.6, 6, 30)
    u = np.clip((De - YARD) / W, 0, 1)
    w = 3 * u * u - 2 * u ** 3
    t = G + df * w
    t[(De > 0) & (De <= YARD)] = G
    # 결과 흐리기(건물 안 제외), 바깥 끝은 원래 높이 그대로
    keep = (De == 0) | (u >= 1)
    for _ in range(3):
        tb = nd.uniform_filter(t, 5)
        t = np.where(keep | (De <= YARD), t, tb)
    # 기울기 상한: 원래 땅보다 가파르게 만든 곳은 원래 쪽으로 되돌리기(바깥에서 안으로 몇 번)
    for _ in range(30):
        bad = np.zeros(t.shape, bool)
        for ax in (0, 1):
            d_ = np.abs(np.diff(t, axis=ax)); d0 = np.abs(np.diff(h, axis=ax))
            b = (d_ > 2.0) & (d_ > d0 + 0.5)
            if ax == 0: bad[:-1] |= b; bad[1:] |= b
            else: bad[:, :-1] |= b; bad[:, 1:] |= b
        bad &= (De > YARD) & ~keep
        if not bad.any(): break
        t[bad] = 0.7 * t[bad] + 0.3 * h[bad]
    t = np.where(De == 0, h, t)
    return np.round(t).astype(int)


def game_method(ha, De, G):
    """게임 안에서 바로 할 수 있는 개선(명령만): 유클리드 둥근 둘레, 마당 3칸, 비탈 폭은 건물 하나에 한 값
    (설치 순간 둘레 16곳(거리 15칸)의 땅 높이 차 평균으로), 곡선 smoothstep, 높이기 6칸까지"""
    h = ha.astype(float); df = h - G; YARD = 3
    cz, cx = [c / 2 for c in h.shape]
    zz, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
    ang = np.arctan2(zz - cz, xx - cx)                      # 방향 8곳(45°)마다 거리 12–24칸 땅 높이 차 최대 → 폭, 사이는 각도로 섞음
    sec = ((ang + np.pi) / (np.pi / 4)) % 8
    Ws = []
    for k in range(8):
        m = (np.floor(sec) == k) & (De >= 12) & (De <= 24)
        Ws.append(float(np.clip(np.percentile(np.abs(df[m]), 80) * 1.6, 6, 30)) if m.any() else 6.0)
    Ws = np.array(Ws); k0 = np.floor(sec - 0.5).astype(int) % 8; fr = (sec - 0.5) % 1
    Wmap = Ws[k0] * (1 - fr) + Ws[(k0 + 1) % 8] * fr
    Wv = float(Ws.max())
    u = np.clip((De - YARD) / Wmap, 0, 1); w = 3 * u * u - 2 * u ** 3
    tt = G + df * w
    t = h.copy()
    m = (De > 0) & (u < 1)
    up = (tt > h) & (tt - h > 6)
    t[m & ~up] = tt[m & ~up]
    t[(De > 0) & (De <= YARD) & ((h <= G) & (G - h <= 6) | (h > G))] = G
    return np.round(t).astype(int), Wv


def metrics(ha, t, Dc, G):
    out = Dc > 0
    def steep(H):
        n = 0
        s = np.zeros(H.shape, bool)
        for ax in (0, 1):
            a = np.abs(np.diff(H, axis=ax)) > 2
            if ax == 0: s[:-1] |= a; s[1:] |= a
            else: s[:, :-1] |= a; s[:, 1:] |= a
        return s & out & (Dc <= 30)
    new_st = steep(t) & ~steep(ha)
    # 같은 높이 고리 띠: 거리 고리마다 같은 높이 최빈값 비율 평균(6–20칸)
    rf = []
    for d in range(6, 21):
        m = (Dc == d)
        if m.sum() < 8: continue
        v, c = np.unique(t[m], return_counts=True); rf.append(c.max() / m.sum())
    cut = (t < ha) & out; fill = (t > ha) & out
    # 1칸 단 테 = 이웃 차가 정확히 1이고 그 선이 거리 고리를 따라 가는 정도: 고리 방향 이웃 같은 높이 비율로 대신
    return {'원래 없던 3칸 이상 단(칸)': int(new_st.sum()), '고리 띠 정도(6–20칸 평균, 1=고리 전체 같은 높이)': round(float(np.mean(rf)), 2),
            '깎은 칸': int(cut.sum()), '쌓은 칸': int(fill.sum()), '최대 깎음': int((ha - t)[out].max()), '최대 쌓음': int((t - ha)[out].max()),
            '비탈 바깥 끝(원래와 다른 가장 먼 칸)': round(float(Dc[(t != ha) & out].max()), 1) if ((t != ha) & out).any() else 0}


def shade(H, G):
    Hm = H.astype(float)
    gz, gx = np.gradient(Hm); ls = np.clip(0.62 - 0.3 * gx - 0.3 * gz, 0, 1)
    tt = np.clip((Hm - (G - 25)) / 50, 0, 1)
    rgb = np.stack([0.30 + 0.55 * tt, 0.55 + 0.25 * (1 - abs(tt - 0.5) * 2), 0.30 + 0.15 * (1 - tt)], -1) * (0.45 + 0.75 * ls[..., None])
    rgb *= np.where(Hm.astype(int) % 2 == 0, 1.0, 0.9)[..., None]
    return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)


try: F = ImageFont.truetype('malgun.ttf', 18); F2 = ImageFont.truetype('malgun.ttf', 14)
except Exception: F = F2 = None
res = {}; panels = []
for name, key, box, G in CASES:
    z = np.load(Q + rf'\{key}_h.npz'); ha, Dc, X1, Z1 = z['ha'], z['D'], int(z['X1']), int(z['Z1'])
    ha = np.where(ha < -900, G, ha)
    bx1, bz1, bx2, bz2 = box
    zz, xx = np.mgrid[Z1:Z1 + ha.shape[0], X1:X1 + ha.shape[1]]
    dx = np.maximum(np.maximum(bx1 - xx, xx - bx2), 0); dz = np.maximum(np.maximum(bz1 - zz, zz - bz2), 0)
    De = np.hypot(dx, dz)
    tc = cur_method(ha, Dc, G); tn = new_method(ha, De, G, None); tg, Wv = game_method(ha, De, G)
    tc[Dc == 0] = G; tn[Dc == 0] = G; tg[Dc == 0] = G
    res[name] = {'지금 방식': metrics(ha, tc, Dc, G), '안 A 게임 안 개선': dict(metrics(ha, tg, Dc, G), 비탈폭=round(Wv, 1)), '안 B 마무리 다듬기(파이썬)': metrics(ha, tn, Dc, G)}
    print(name, json.dumps(res[name], ensure_ascii=False), flush=True)
    # 단면: 건물 가운데 동서 줄
    zc = (bz1 + bz2) // 2 - Z1
    panels.append((name, box, X1, Z1, G, ha, tc, tg, tn, zc))

S_ = 5
rows = []
S_ = 4
for name, box, X1, Z1, G, ha, tc, tg, tn, zc in panels:
    ims = [shade(ha, G), shade(tc, G), shade(tg, G), shade(tn, G)]
    LINES = [None, tc, tg, tn]; COLS = [None, (200, 40, 40), (30, 90, 200), (30, 120, 40)]
    Wd, Hd = ha.shape[1] * S_, ha.shape[0] * S_
    PH = 150
    can = Image.new('RGB', (Wd * 4 + 80, Hd + PH + 70), 'white'); dr = ImageDraw.Draw(can)
    for i, (im, lab) in enumerate(zip(ims, ['원래 땅', '지금 방식', '안 A 게임 안 개선', '안 B 마무리 다듬기'])):
        ox = i * (Wd + 20)
        can.paste(Image.fromarray(im).resize((Wd, Hd), Image.NEAREST), (ox, 30))
        bx1, bz1, bx2, bz2 = box
        dr.rectangle([ox + (bx1 - X1) * S_, 30 + (bz1 - Z1) * S_, ox + (bx2 - X1 + 1) * S_, 30 + (bz2 - Z1 + 1) * S_], fill=(90, 70, 60), outline=(0, 0, 0))
        dr.line([ox, 30 + zc * S_ + S_ // 2, ox + Wd, 30 + zc * S_ + S_ // 2], fill=(255, 255, 255), width=1)
        dr.text((ox + 4, 4), f'{name} — {lab}', fill='black', font=F2)
    # 단면 그림(흰 줄 자리)
    y0 = Hd + 50; xs = np.arange(ha.shape[1])
    lo = min(ha[zc].min(), tc[zc].min(), tn[zc].min(), tg[zc].min()) - 2; hi = max(ha[zc].max(), tc[zc].max(), tn[zc].max(), tg[zc].max()) + 2
    sy = (PH - 10) / max(hi - lo, 1)
    for i in range(4):
        ox = i * (Wd + 20)
        dr.rectangle([ox, y0, ox + Wd, y0 + PH], outline=(200, 200, 200))
        def line(H, col, wd):
            pts = [(ox + x * S_ + S_ / 2, y0 + PH - (H[zc, x] - lo) * sy) for x in xs]
            for a, b in zip(pts[:-1], pts[1:]):
                dr.line([a, (b[0], a[1]), b], fill=col, width=wd)   # 계단처럼
        line(ha, (150, 150, 150), 1)
        if i: line(LINES[i], COLS[i], 2)
        bx1, _, bx2, _ = box
        dr.rectangle([ox + (bx1 - X1) * S_, y0 + PH - (G + 8 - lo) * sy, ox + (bx2 - X1 + 1) * S_, y0 + PH - (G - lo) * sy], outline=(90, 70, 60), width=2)
        dr.text((ox + 4, y0 + 2), '흰 줄 자리 단면 (회색 = 원래 땅)', fill=(80, 80, 80), font=F2)
    rows.append(can)
Wt = max(r.width for r in rows); Ht = sum(r.height for r in rows) + 50
sheet = Image.new('RGB', (Wt, Ht), 'white'); d = ImageDraw.Draw(sheet)
d.text((8, 8), '설치 도구 둘레 단차 — 지금 방식과 개선안 모의 비교(09-3c 시험 자리 실제 높이, 2칸 줄무늬 = 높이 2칸)', fill='black', font=F)
y = 40
for r in rows: sheet.paste(r, (0, y)); y += r.height
os.makedirs(WS + r'\Preview\11-3', exist_ok=True); os.makedirs(WS + r'\QA\11-3', exist_ok=True)
sheet.save(WS + r'\Preview\11-3\단차_지금_개선안.png')
json.dump(res, open(WS + r'\QA\11-3\단차_모의비교.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('그림', sheet.size)
