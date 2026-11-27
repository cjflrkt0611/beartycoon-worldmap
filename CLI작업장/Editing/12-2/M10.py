# -*- coding: utf-8 -*-
"""M10-A 화산 둘레 평지 맨 돌판 → 잔디(높이 그대로). 보조 재질 색감 A/B. 설계와 그림만."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
BX = (100, 0, 2050, 2400); TX0, TZ0, TX1, TZ1 = 200, 100, 1900, 2300
def drop_small(m, n=12):
    lab, k = nd.label(m)
    if k == 0: return m
    sz = np.bincount(lab.ravel()); return m & (sz[lab] >= n)
def main():
    d = read_box('M10', *BX); x0, z0 = BX[0], BX[1]
    G = d['ground'].astype(np.float32); names = [str(s) for s in d['names']]; gn = d['gname'].copy()
    for n in ('tuff', 'moss_block', 'mossy_cobblestone', 'grass_block', 'stone'):
        if n not in names: names.append(n)
    ID = {n: names.index(n) for n in names}
    T = np.zeros(G.shape, bool); T[TZ0-z0:TZ1-z0, TX0-x0:TX1-x0] = True
    wet = d['fluid'] > d['ground']; land = ~wet & (d['ground'] > -64)
    gy, gx = np.gradient(G); sraw = np.hypot(gx, gy); flat = sraw < 0.3
    Gs = nd.gaussian_filter(G, 3); a, b = np.gradient(Gs); sS = np.hypot(a, b)
    na = fbm(G.shape, 70, 101); nb = fbm(G.shape, 28, 102); nc = fbm(G.shape, 11, 103, 3); nd_ = fbm(G.shape, 9, 104, 3); ne = fbm(G.shape, 16, 105, 3)
    lava = wet & d['lava']; magma = np.isin(gn, [ID[n] for n in ('magma_block',) if n in ID])
    dl = nd.distance_transform_edt(~(lava | magma))
    dT = nd.distance_transform_edt(~T)                     # 범위 밖으로는 잡음 따라 0–70칸까지만 번지게(네모 가장자리 선 방지)
    TS = T | (dT < 70*nc)
    stone = (gn == ID['stone']) & land & TS
    keep_lava = dl <= 6.5+10*nb**1.5                      # 용암 둘레: 최소 6칸, 곳에 따라 16칸까지(같은 폭 띠 금지)
    keep_alt = G > 76+44*na                               # 화산 본체 윗부분·분화구는 돌 그대로
    keep_slope = sS > 0.30+0.22*nb                        # 비탈
    art = nd.binary_dilation(d['art'], iterations=3)
    conv = stone & ~keep_lava & ~keep_alt & ~keep_slope & ~art & ~d['trunk']
    conv = nd.binary_opening(conv, np.ones((3, 3), bool)) & stone & ~(dl <= 6.5) & ~art
    conv = drop_small(conv, 12)
    rest = stone & ~conv
    small = rest & ~drop_small(rest, 12) & ~(dl <= 6.5) & (sraw < 1.5) & ~art & ~d['trunk']   # 1–11칸 돌 반점은 잔디로
    conv |= small
    for _ in range(3):      # 1–11칸 점 정리: 잔디 속 돌 점은 잔디로, 돌 속 잔디 점은 돌 그대로
        rest = stone & ~conv
        conv |= rest & ~drop_small(rest, 12) & ~(dl <= 6.5) & ~art & ~d['trunk']
        ga = ((gn == ID['grass_block']) & land) | conv
        conv &= drop_small(ga, 12)
    # 새 잔디–돌 경계가 가로·세로로 16칸 넘게 곧으면 9칸마다 3칸씩 엇갈리게 끊는다
    for _ in range(4):
        lab3 = np.zeros(G.shape, np.int8); lab3[conv] = 1; lab3[stone & ~conv] = 2; nfix = 0
        for ax in (0, 1):
            m = lab3 if ax == 0 else lab3.T; cv = conv if ax == 0 else conv.T; lk = ((dl <= 6.5) | art | d['trunk']); lk = lk if ax == 0 else lk.T
            for a_, b_ in ((1, 2), (2, 1)):
                ee = (m[1:] == a_) & (m[:-1] == b_); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
                for i in np.nonzero(L >= 13)[0]:
                    r, c0 = rs[i], cs[i]; srow = r if b_ == 2 else r+1      # 돌 쪽 줄
                    for c in range(c0+5, c0+L[i]-3, 9):
                        seg = slice(c, c+3+(c % 2))
                        if not lk[srow, seg].any(): cv[srow, seg] = True; nfix += 1
                        else: cv[(r+1 if b_ == 2 else r), seg] = False; nfix += 1
        if nfix == 0: break
    # ---- 보조 재질(잔디로 바뀌는 칸 안에서만, 굽은 무리 12칸↑)
    dk = nd.distance_transform_edt(~(stone & ~conv))      # 남는 돌까지 거리
    rel = G-nd.gaussian_filter(G, 7)
    A_tuff = drop_small(conv & (nc > 0.725) & (dk < 30+40*na), 12)
    B_moss = drop_small(conv & (nd_ > 0.74) & (rel < 0.2) & (dk > 3), 12)
    B_mcob = drop_small(conv & (ne > 0.80) & (dk < 18+24*na) & ~B_moss, 12)
    surfA = gn.copy(); surfA[conv] = ID['grass_block']; surfA[A_tuff] = ID['tuff']
    surfB = gn.copy(); surfB[conv] = ID['grass_block']; surfB[B_moss] = ID['moss_block']; surfB[B_mcob] = ID['mossy_cobblestone']
    # ---- 수치
    landT = land & T
    def flat_stone(s): return round(100*float(((s == ID['stone']) & flat & landT).sum()/landT.sum()), 2)
    def win(s, W=64):
        ok = 0; tot = 0; kinds = []; fm = flat & landT
        for z in range(TZ0-z0, TZ1-z0, W):
            for x in range(TX0-x0, TX1-x0, W):
                m = fm[z:z+W, x:x+W]
                if m.sum() < 1000: continue
                u, c = np.unique(s[z:z+W, x:x+W][m], return_counts=True); tot += 1; ok += c.max()/m.sum() >= 0.85; kinds.append(int((c/m.sum() >= 0.02).sum()))
        return dict(창수=tot, 주재질85이상=int(ok), 비율=round(100*ok/max(1, tot), 1), 재질2퍼센트이상_평균=round(float(np.mean(kinds)), 2), 최대=int(max(kinds)))
    def winchg(s, W=64):
        ok = 0; tot = 0; fm = flat & land
        for z in range(0, G.shape[0]-W, W):
            for x in range(0, G.shape[1]-W, W):
                if conv[z:z+W, x:x+W].sum() < 400: continue
                m = fm[z:z+W, x:x+W]
                if m.sum() < 1000: continue
                u, c = np.unique(s[z:z+W, x:x+W][m], return_counts=True); tot += 1; ok += c.max()/m.sum() >= 0.85
        return [int(ok), tot]
    def spk(s):
        n = 0
        for nm_ in ('grass_block', 'stone', 'tuff', 'moss_block', 'mossy_cobblestone'):
            m = (s == ID[nm_]) & T; lab, k = nd.label(m); sz = np.bincount(lab.ravel()); ch = np.zeros(k+1, bool)
            idx = np.unique(lab[conv | (nd.binary_dilation(conv) & m)]); ch[idx] = True; ch[0] = False
            n += int(((sz <= 3) & ch).sum())
        return n
    def comp(s, m):
        u, c = np.unique(s[m], return_counts=True); o = np.argsort(-c)[:6]; return {names[u[i]]: round(100*c[i]/m.sum(), 1) for i in o}
    fm = flat & landT
    R = dict(범위=[TX0, TZ0, TX1, TZ1], 땅칸=int(landT.sum()), 바뀐칸=int(conv.sum()), 최대높이변화=0,
             평지맨돌비율_전=flat_stone(gn), 평지맨돌비율_후A=flat_stone(surfA), 평지맨돌비율_후B=flat_stone(surfB),
             돌칸_전후=[int(stone.sum()), int((stone & ~conv).sum())], 평지돌칸_전후=[int((stone & flat).sum()), int((stone & ~conv & flat).sum())],
             남은평지돌_이유=dict(용암6칸안=int((stone & ~conv & flat & (dl <= 6.5)).sum()), 용암둘레_흔든폭=int((stone & ~conv & flat & keep_lava & ~(dl <= 6.5)).sum()),
                            본체윗부분=int((stone & ~conv & flat & keep_alt & ~keep_lava).sum()), 비탈속계단면=int((stone & ~conv & flat & keep_slope & ~keep_alt & ~keep_lava).sum())),
             평지지표_전=comp(gn, fm), 평지지표_후A=comp(surfA, fm), 평지지표_후B=comp(surfB, fm),
             창64_전=win(gn), 창64_후A=win(surfA), 창64_후B=win(surfB),
             바뀐칸있는창_주재질85이상=dict(전=winchg(gn), 후A=winchg(surfA), 후B=winchg(surfB)),
             보조A=dict(응회암=int(A_tuff.sum()), 바뀐칸대비=round(100*A_tuff.sum()/conv.sum(), 2)), 보조B=dict(이끼블록=int(B_moss.sum()), 이끼낀조약돌=int(B_mcob.sum()), 바뀐칸대비=round(100*(B_moss.sum()+B_mcob.sum())/conv.sum(), 2)),
             잠금=dict(용암6칸안_바뀐칸=int((conv & (dl <= 6.5)).sum()), 용암칸_바뀐칸=int((conv & lava).sum()), 물칸_바뀐칸=int((conv & wet).sum()), 인공3칸안_바뀐칸=int((conv & art).sum()), 줄기열_바뀐칸=int((conv & d['trunk']).sum()), 돌아닌지표_바뀐칸=int((conv & (gn != ID['stone'])).sum()), 높이바뀐칸=0, 범위밖으로_번진_바뀐칸=int((conv & ~T).sum())))
    # 인위 모양 검사
    lab, k = nd.label(conv); sz = np.bincount(lab.ravel())[1:]
    # 동심 띠: 용암 거리 등고선과 잔디 경계가 나란한가 — 경계 칸의 용암 거리 분포
    edge = conv & nd.binary_dilation(stone & ~conv); near = edge & (dl < 40)
    hist = np.bincount(np.clip(dl[near].astype(int), 0, 39), minlength=40)
    # 범위 네모 가장자리에 붙은 바뀐 칸(곧은 선 위험)
    br = int(conv[TZ0-z0, :].sum()+conv[TZ1-z0-1, :].sum()+conv[:, TX0-x0].sum()+conv[:, TX1-x0-1].sum())
    def longest(m):
        best = (0, None)
        for ax in (0, 1):
            mm = m if ax == 0 else m.T; e = mm[1:] != mm[:-1]
            for sg in (True, False):
                ee = e & (mm[1:] == sg); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                rs, cs = np.nonzero(dd == 1); re, ce = np.nonzero(dd == -1); L = ce-cs
                for i in np.argsort(-L)[:3]:
                    if L[i] > best[0]: best = (int(L[i]), (('z' if ax == 0 else 'x'), int(rs[i]+1+(z0 if ax == 0 else x0)), int(cs[i]+(x0 if ax == 0 else z0))))
        return best
    print('가장 긴 곧은 경계', longest(conv))
    def new_straight(minlen=16):
        lab3 = np.zeros(G.shape, np.int8); lab3[conv] = 1; lab3[stone & ~conv] = 2; cnt = 0; best = 0
        for ax in (0, 1):
            m = lab3 if ax == 0 else lab3.T
            for a_, b_ in ((1, 2), (2, 1)):
                ee = (m[1:] == a_) & (m[:-1] == b_); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                L = np.nonzero(dd == -1)[1]-np.nonzero(dd == 1)[1]
                if len(L): cnt += int((L >= minlen).sum()); best = max(best, int(L.max()))
        return cnt, best
    kept = stone & ~conv; lab, k2 = nd.label(kept); sz2 = np.bincount(lab.ravel()); tiny = (sz2[lab] <= 3) & kept
    ga = ((gn == ID['grass_block']) & land) | conv; lab, k3 = nd.label(ga); sz3 = np.bincount(lab.ravel()); tinyg = (sz3[lab] <= 3) & conv
    R['검사'] = dict(곧은경계16칸이상=straight_runs(conv), 새로생긴_잔디돌경계_곧은16칸이상=new_straight(), 남은돌_1_3칸점=dict(용암6칸안=int(nd.label(tiny & (dl <= 6.5))[1]), 그밖=int(nd.label(tiny & ~(dl <= 6.5))[1])), 새잔디_1_3칸점=int(nd.label(tinyg)[1]), 범위가장자리에_닿은_바뀐칸=br, 덩어리수=int(k), 가장작은덩어리=int(sz.min()), 덩어리12칸미만=int((sz < 12).sum()),
                   작은점1_3칸_A=spk(surfA), 작은점1_3칸_B=spk(surfB), 거울대칭IoU=mirror_iou(conv[TZ0-z0:TZ1-z0, TX0-x0:TX1-x0]),
                   용암둘레_돌띠폭_분포=dict(경계칸=int(near.sum()), 폭7칸=round(100*hist[6:8].sum()/max(1, near.sum()), 1), 폭8_11=round(100*hist[8:12].sum()/max(1, near.sum()), 1), 폭12_17=round(100*hist[12:18].sum()/max(1, near.sum()), 1), 폭18이상=round(100*hist[18:].sum()/max(1, near.sum()), 1)),
                   보조무리_최소칸=dict(A_응회암=int(np.bincount(nd.label(A_tuff)[0].ravel())[1:].min()), B_이끼=int(np.bincount(nd.label(B_moss)[0].ravel())[1:].min()), B_이끼조약돌=int(np.bincount(nd.label(B_mcob)[0].ravel())[1:].min())))
    print(json.dumps(R, ensure_ascii=False, indent=1))
    json.dump(R, open(ED/'M10_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    np.savez_compressed(ED/'M10_설계.npz', origin=np.array([x0, z0]), h_before=d['ground'], h_after=d['ground'], surf_before=d['gname'], surf_after_A=surfA, surf_after_B=surfB, changed=conv, names=np.array(names),
                        note=np.array('높이 그대로. changed 칸의 맨 위 블록을 surf_after_A(또는 B)로 바꾸고, 잔디·이끼 칸은 그 아래 3칸의 stone 을 dirt 로(잔디→흙3→돌). 응회암·이끼 낀 조약돌 칸은 맨 위 1칸만.'))
    return d, R, conv, surfA, surfB, names

def figure(d, R, conv, surfA, surfB, names):
    x0, z0 = BX[0], BX[1]; G = d['ground'].astype(np.float32)
    rgb0 = surf_rgb(names, d['gname'], d['above'], d['biomes'], d['biome']); rgbA = surf_rgb(names, surfA, d['above'], d['biomes'], d['biome']); rgbB = surf_rgb(names, surfB, d['above'], d['biomes'], d['biome'])
    VWS = [(1100, 1700, 180, '남쪽 평지에서 북쪽(화산)을 봄'), (560, 1000, 270, '서쪽 평지에서 동쪽(화산)을 봄'), (1180, 1955, 135, '남쪽 가장자리에서 북서쪽을 봄'), (1150, 1640, 90, '용암 천 옆에서 서쪽을 봄')]
    cx0, cz0, cx1, cz1 = 150, 60, 1950, 2340; C = (slice(cz0-z0, cz1-z0), slice(cx0-x0, cx1-x0)); k = 3
    def tv(rgb, title):
        a = top_rgb(G, rgb, d['fluid'], d['lava'])[C][::k, ::k]; im = Image.fromarray(a); ticks(im, cx0, cz0, 1/k, 200)
        mark(im, cx0, cz0, 1/k, [(x, z, '①②③④'[i], yaw) for i, (x, z, yaw, _) in enumerate(VWS)])
        return label(im, title, 16)
    row1 = hstack([tv(rgb0, f'① 지금 — 평지 맨 돌 {R["평지맨돌비율_전"]}%\n(1점 = 3칸, 북쪽이 위)'), tv(rgbA, f'① 안 A-가 「잿빛 풀밭」 — 평지 맨 돌 {R["평지맨돌비율_후A"]}%\n잔디 + 응회암 무리(회색 계열)'), tv(rgbB, f'① 안 A-나 「이끼 낀 재」 — 평지 맨 돌 {R["평지맨돌비율_후B"]}%\n잔디 + 이끼 블록·이끼 낀 조약돌(녹색 계열)')])
    # 확대 2곳(1점 = 1칸... 2배)
    zs = [(1000, 1560, '남쪽 평지·용암 천'), (560, 1000, '서쪽 평지·미니 화산')]
    zr = []
    for zx, zz_, nm_ in zs:
        s = (slice(zz_-z0, zz_-z0+240), slice(zx-x0, zx-x0+240)); ims = []
        for rgb, t in ((rgb0, '지금'), (rgbA, 'A-가'), (rgbB, 'A-나')):
            im = Image.fromarray(top_rgb(G, rgb, d['fluid'], d['lava'])[s]).resize((720, 720), Image.NEAREST); ticks(im, zx, zz_, 3, 50)
            ims.append(label(im, f'① 확대 {nm_} — {t} (x {zx}–{zx+240}, z {zz_}–{zz_+240}, 1칸 = 3점)', 15))
        zr.append(hstack(ims))
    # 바뀐 칸
    base = np.uint8(np.dstack([shade(G)*130+90]*3)); c = base.copy(); c[conv] = (90, 190, 90); st = (d['gname'] == names.index('stone')) & ~conv & (d['fluid'] <= d['ground']); c[st] = (120, 120, 130)
    c[(d['fluid'] > d['ground']) & d['lava']] = (230, 100, 20); c[(d['fluid'] > d['ground']) & ~d['lava']] = (50, 90, 200)
    im3 = Image.fromarray(c[C][::k, ::k]); ticks(im3, cx0, cz0, 1/k, 200)
    p3 = label(im3, f'③ 바뀌는 칸 — 초록 = 잔디로 바뀌는 돌 {R["바뀐칸"]:,}칸\n회색 = 남는 돌(비탈·용암 둘레·본체 윗부분), 높이 변화 0', 16)
    # 눈높이
    rows = [row1]+zr
    eyes = []
    for i, (vx, vz, yaw, t) in enumerate(VWS):
        cam = (vx+.5, G[vz-z0, vx-x0]+2.62, vz+.5); ims = []
        for rgb, tt in ((rgb0, '지금'), (rgbA, '안 A-가'), (rgbB, '안 A-나')):
            e = eye_render(G, rgb, x0, z0, cam, yaw, pitch=-7, W=720, H=400, maxd=420, fluid=d['fluid'])
            ims.append(label(e, f'② 눈높이 {"①②③④"[i]} {tt} — /tp @s {vx} {int(G[vz-z0, vx-x0])+1} {vz}, {t}' if tt == '지금' else f'② 눈높이 {"①②③④"[i]} {tt} — 같은 자리·같은 방향', 15))
        rows.append(hstack(ims))
    rows.append(p3)
    out = label(vstack(rows, 10), 'M10-A 화산 둘레 평지 맨 돌판 시안 — 높이는 그대로, 평지 돌만 잔디로. 세계에는 쓰지 않은 설계 그림(지면만, 잔디 색은 바이옴 색: 창백한 정원 = 회녹색)', 22)
    out.save(OUT/'M10_시안.png'); print(out.size)

if __name__ == '__main__':
    r = main(); figure(*r)
