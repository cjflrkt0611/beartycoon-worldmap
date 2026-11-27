# -*- coding: utf-8 -*-
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m6lib import *
BX = (1560, 3640, 1980, 4060)
if __name__ == '__main__':
    d = read_box('M6', *BX); bx0, bz0 = BX[0], BX[1]
    D = np.load(ED/'M6_설계.npz'); R = json.load(open(ED/'M6_수치.json', encoding='utf8')); ck = np.load(ED/'M6_검사.npz'); ck0 = np.load(ED/'M6_검사_지금.npz')
    EX0, EZ0 = [int(v) for v in D['origin']]; hb = D['h_before'].astype(np.float32); ha = D['h_after'].astype(np.float32); H, W = hb.shape
    G0 = d['ground'].astype(np.float32); rgb0 = surf_rgb(d['names'], d['gname'], d['above'], d['biomes'], d['biome'])
    sl = (slice(EZ0-bz0, EZ0-bz0+H), slice(EX0-bx0, EX0-bx0+W))
    def cols(names2d):
        out = np.zeros(names2d.shape+(3,), np.float32)
        for n in np.unique(names2d):
            c = (165, 165, 172) if 'stairs' in n else ((178, 178, 184) if 'slab' in n else color_of(str(n)))
            out[names2d == n] = c
        return out
    G1 = G0.copy(); rgb1 = rgb0.copy()
    G0[sl] = hb; rgb0[sl] = np.where((d['gname'][sl] == list(d['names']).index('grass_block'))[..., None], rgb0[sl], cols(D['surf_before']))
    half = np.char.find(D['surf_after'], 'stairs') >= 0
    G1[sl] = ha-np.where(half, 0.5, 0); ca = cols(D['surf_after']); same = (D['surf_after'] == D['surf_before'])
    rgb1[sl] = np.where(same[..., None], rgb0[sl], ca)
    # ---- ① 위에서 본 전/후 (1칸 = 14점)
    SC = 20
    def tv(Gh, rgb, title, after):
        a = top_rgb(Gh[sl], rgb[sl]); a[Gh[sl] < 200] = (40, 40, 60)
        im = Image.fromarray(a).resize((W*SC, H*SC), Image.NEAREST); dr = ImageDraw.Draw(im); f = FN(11)
        hh = (ha if after else hb)
        for z in range(H):
            for x in range(W):
                v = int(hh[z, x])
                if v >= 200: dr.text((x*SC+1, z*SC+2), str(v % 100), fill=(0, 0, 0) if sum(a[z, x]) > 330 else (255, 255, 255), font=f)
        if after:
            for m, col in ((D['plateau'], (255, 220, 0)), (D['rim'], (255, 60, 60))):
                zz, xx = np.nonzero(m)
                for z, x in zip(zz, xx): dr.rectangle([x*SC, z*SC, x*SC+SC-1, z*SC+SC-1], outline=col)
            for x, z, f_ in D['path']: dr.rectangle([(x-EX0)*SC+2, (z-EZ0)*SC+2, (x-EX0)*SC+SC-3, (z-EZ0)*SC+SC-3], outline=(0, 200, 255))
        ticks(im, EX0, EZ0, SC, 10)
        return label(im, title, 16)
    p1 = tv(G0, rgb0, '① 지금 — 위에서 본 서봉 정상\n숫자 = 지면 높이 끝 두 자리, 남색 = 보스 공간 쪽 절벽 아래', False)
    p2 = tv(G1, rgb1, '① 안 A — 노랑 테두리 = 마루(바닥 Y247, 77칸)\n빨강 = 보스 쪽 바위 난간(2칸 높이) · 하늘색 = 돌계단 길(폭 2)', True)
    # ---- ③ 바뀐 칸 + 시선 단면
    dh = ha-hb; base = np.uint8(np.dstack([shade(hb)*140+80]*3)); c = base.copy()
    c[dh > 0] = (255, 200, 60); c[dh > 5] = (255, 120, 0); c[dh > 15] = (220, 0, 0); c[dh < 0] = (60, 120, 255); c[(dh == 0) & D['changed']] = (160, 90, 200); c[hb < 200] = (40, 40, 60)
    im3 = Image.fromarray(c).resize((W*SC, H*SC), Image.NEAREST); ticks(im3, EX0, EZ0, SC, 10)
    p3 = label(im3, f'③ 바뀌는 칸 — 높이 바뀐 열 {R["난간있음"]["높이바뀐열"]}\n노랑 1–5칸 올림 · 주황 6–15 · 빨강 16칸↑ · 파랑 낮춤 · 보라 재질만', 16)
    # 단면: 정상 → 보스 바닥 중심
    V, keys = read_volume('M6', X0, Z0, X1, Z1, Y0, Y1); S0 = classify(keys)[1][V]; S1 = classify([str(k) for k in ck['keys2']])[1][ck['V2']]
    p0 = np.array([1748.5, 3784.0]); p1_ = np.array([C[0], C[1]+46]); L = np.linalg.norm(p1_-p0); n = int(L*2)
    ts = np.linspace(0, 1, n); xs = p0[0]+(p1_[0]-p0[0])*ts; zs = p0[1]+(p1_[1]-p0[1])*ts
    def prof(S):
        col = S[:, (zs-Z0).astype(int), (xs-X0).astype(int)]; return (S.shape[0]-1-np.argmax(col[::-1], 0))+Y0+1
    pr0, pr1 = prof(S0), prof(S1)
    PW, PH = W*SC, H*SC; sec = Image.new('RGB', (PW, PH), (255, 255, 255)); ds = ImageDraw.Draw(sec)
    def sx(dist): return 30+dist/L*(PW-60)
    def sy(y): return PH-30-(y-60)/(256-60)*(PH-70)
    for pr, col, wd in ((pr0, (60, 60, 200), 2), (pr1, (230, 100, 0), 2)):
        ds.line([(sx(t*L), sy(v)) for t, v in zip(ts, pr)], fill=col, width=wd)
    ex = np.linalg.norm(np.array([1748.5, 3796.5])-p0); ey = 247+1+1.62
    def march(fd):
        e = np.array([p0[0]+(p1_[0]-p0[0])*ex/L, ey, p0[1]+(p1_[1]-p0[1])*ex/L]); t_ = np.array([p0[0]+(p1_[0]-p0[0])*fd/L, 69.5, p0[1]+(p1_[1]-p0[1])*fd/L])
        n_ = int(np.linalg.norm(t_-e)*4)
        for i in range(2, n_):
            q = e+(t_-e)*i/n_
            if S1[int(q[1])-Y0, int(q[2])-Z0, int(q[0])-X0]: return i/n_
        return 1.0
    hits = {}
    for fz in (C[1]-44, C[1], C[1]+44):
        fd = (fz-p0[1])/(p1_[1]-p0[1])*L; k = march(fd); hits[fz] = (fd, k)
        ds.line([(sx(ex), sy(ey)), (sx(ex+(fd-ex)*k), sy(ey+(69.5-ey)*k))], fill=(200, 0, 0), width=2)
        ds.line([(sx(ex+(fd-ex)*k), sy(ey+(69.5-ey)*k)), (sx(fd), sy(69.5))], fill=(255, 190, 190), width=1)
    ds.ellipse([sx(ex)-4, sy(ey)-4, sx(ex)+4, sy(ey)+4], fill=(200, 0, 0))
    ds.text((sx(ex)+8, sy(ey)-22), '마루 남쪽 끝에 선 눈', fill=(200, 0, 0), font=FN(14)); ds.text((sx(L*0.55), sy(64)+4), '보스 바닥(Y67)', fill=(0, 0, 0), font=FN(14))
    ds.text((34, 8), '파랑 = 지금 지형 · 주황 = 안 A · 빨강 = 눈에서 바닥으로 가는 시선, X표 = 막히는 곳', fill=(0, 0, 0), font=FN(14))
    # 확대(정상 둘레)
    zx0, zx1 = 0, 30
    def sx2(dist): return PW*0.45+dist/zx1*(PW*0.52)
    def sy2(y): return PH*0.62-(y-228)/(254-228)*(PH*0.5)
    ds.rectangle([PW*0.44, PH*0.09, PW-4, PH*0.64], outline=(120, 120, 120))
    for pr, col in ((pr0, (60, 60, 200)), (pr1, (230, 100, 0))):
        m = ts*L <= zx1; ds.line([(sx2(t*L), sy2(max(228, v))) for t, v in zip(ts[m], pr[m])], fill=col, width=3)
    ds.ellipse([sx2(ex)-4, sy2(ey)-4, sx2(ex)+4, sy2(ey)+4], fill=(200, 0, 0))
    for fz, (fd, k) in hits.items():
        k2 = min(k, (zx1-ex)/(fd-ex)); X_, Y_ = sx2(ex+(fd-ex)*k2), sy2(ey+(69.5-ey)*k2)
        ds.line([(sx2(ex), sy2(ey)), (X_, Y_)], fill=(200, 0, 0), width=2)
        if k < 1: ds.line([(X_-5, Y_-5), (X_+5, Y_+5)], fill=(0, 0, 0), width=2); ds.line([(X_-5, Y_+5), (X_+5, Y_-5)], fill=(0, 0, 0), width=2)
    ds.text((PW*0.45, PH*0.10), '정상 둘레 확대(북→남 30칸)', fill=(0, 0, 0), font=FN(13))
    p4 = label(sec, f'③ 시선 단면(정상 북쪽 → 보스 바닥 남쪽 끝)\n걸어서 닿는 새 칸 {R["난간있음"]["새로닿는칸"]} 중 바닥이 보이는 칸 {R["난간있음"]["새로닿는칸_바닥보임"]}(뛰어도 {R["난간있음"]["새로닿는칸_뛰었을때_바닥보임"]})', 16)
    rows = [hstack([p1, p2]), hstack([p3, p4])]
    # ---- ② 눈높이
    VWS = [('서쪽 능선에서 정상을 올려다봄', (1733.5, 230+1.62, 3799.5), 245, 30, '/tp @s 1733 230 3799'),
           ('북쪽 선반에서 남쪽(정상)을 봄', (1748.5, 244+1.62, 3781.5), 0, 4, '/tp @s 1748 244 3781'),
           ('정상에서 보스 공간 쪽(남남동)을 내려다봄', (1748.5, 250.62, 3792.5), 342, -32, '정상 한가운데'),
           ('정상에서 북서쪽(트인 쪽) 전망', (1748.5, 250.62, 3792.5), 135, -12, '정상 한가운데')]
    for i, (t, cam, yaw, pit, tp) in enumerate(VWS):
        e0 = eye_render(G0, rgb0, bx0, bz0, cam, yaw, pitch=pit, W=PW, H=430, maxd=260, fluid=d['fluid'])
        e1 = eye_render(G1, rgb1, bx0, bz0, cam, yaw, pitch=pit, W=PW, H=430, maxd=260, fluid=d['fluid'])
        rows.append(hstack([label(e0, f'② 눈높이 {i+1} 지금 — {t} ({tp})', 16), label(e1, f'② 눈높이 {i+1} 안 A — 같은 자리·같은 방향', 16)]))
    out = label(vstack(rows, 10), 'M6-A 쌍둥이산 서봉 정상 시안 — 바위 마루 + 둘레 돌계단 길 + 보스 쪽 바위 난간. 세계에는 쓰지 않은 설계 그림(지면만, 계단은 반 칸 높이로 그림)', 22)
    out.save(OUT/'M6_시안.png'); print(out.size)
