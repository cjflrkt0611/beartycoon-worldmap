# -*- coding: utf-8 -*-
"""M11-A 엘프 숲 둥근 고리 언덕: 고리를 끊고 능선 높이·폭을 흔든다. 낮추기만(올리지 않음). 설계와 그림만."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
BX = (500, 2380, 1470, 3350); CX, CZ = 985, 2870
# 끊는 자리: (각도°, 바닥에 남길 기복 비율, 안부 반폭(칸), 어깨 길이(칸), 비스듬함)  — 각도 0=동 90=남 180=서 270=북
PLAN = {'A': dict(gaps=[(318, 0.16, 26, 120, 0.5), (112, 0.12, 30, 135, -0.6), (248, 0.30, 18, 95, 0.4)], amp=0.38, seed=7),
        'B': dict(gaps=[(318, 0.30, 16, 80, 0.5), (112, 0.26, 18, 85, -0.6)], amp=0.16, seed=7)}
def crest(G, step=2):
    gs = nd.gaussian_filter(G.astype(np.float32), 3); R = []; Hh = []
    for a in np.radians(np.arange(0, 360, step)):
        rr = np.arange(120, 460); xs = (CX+rr*np.cos(a)).astype(int)-BX[0]; zs = (CZ+rr*np.sin(a)).astype(int)-BX[1]
        h = gs[zs, xs]; i = int(np.argmax(h)); R.append(rr[i]); Hh.append(h[i])
    return np.array(R), np.array(Hh)
def design(d, tag):
    P = PLAN[tag]; x0, z0 = BX[0], BX[1]
    G = d['ground'].astype(np.float32); H, W = G.shape
    zz, xx = np.mgrid[0:H, 0:W]; dx = xx+x0-CX; dz = zz+z0-CZ; r = np.hypot(dx, dz); th = np.degrees(np.arctan2(dz, dx)) % 360
    base = nd.gaussian_filter(nd.maximum_filter(nd.minimum_filter(G, 151), 151), 40)
    relief = np.maximum(G-base, 0)
    F = np.ones((H, W), np.float32)
    warp = (fbm((H, W), 60, P['seed']+1)-0.5)*26          # 골짜기 선을 굽히는 잡음(칸)
    for ang, keep, hw, sh, skew in P['gaps']:
        dth = (th-ang+180) % 360-180
        s = np.radians(dth)*r+skew*(r-312)+warp            # 골짜기 가운데 선에서 잰 호 길이(칸)
        t = np.clip((np.abs(s)-hw)/sh, 0, 1); t = t*t*(3-2*t)
        F = np.minimum(F, keep+(1-keep)*t)
    n2 = fbm((H, W), 120, P['seed']+2, 2); q = np.clip((n2-0.28)/0.6, 0, 1)
    F *= 1-P['amp']*q*q*(3-2*q)
    # 잠금: 물·인공·나무 줄기 둘레는 그대로(멀어지며 서서히 풀림)
    wet = d['fluid'] > d['ground']
    lockW = nd.binary_dilation(wet, iterations=6) | nd.binary_dilation(d['art'], iterations=6) | (r < 190)
    lockT = nd.binary_dilation(d['trunk'], iterations=3) | nd.binary_dilation(d['tree'], iterations=2)
    lock = lockW | lockT
    sm = lambda t: t*t*(3-2*t)
    rel = np.minimum(sm(np.clip(nd.distance_transform_edt(~lockW)/45, 0, 1)), sm(np.clip(nd.distance_transform_edt(~lockT)/8, 0, 1)))
    wr = sm(np.clip((relief-5)/12, 0, 1))                 # 능선 발치에서는 서서히 0으로(네모난 경계 방지)
    F = 1-(1-F)*rel*wr
    Gi = G.astype(np.int32)
    Hn = np.where(r > 190, np.round(base+relief*F), G).astype(np.int32)
    Hn = np.minimum(Hn, Gi)                               # 올리지 않는다
    Hn[lock] = Gi[lock]
    # 줄기 열 ±1 확인용
    # 재질: 깎여서 완만해진 돌 면은 잔디로(안산암·돌은 경사 0.6↑ 비탈에만)
    names = [str(s) for s in d['names']]; gn = d['gname'].copy(); gi = names.index('grass_block')
    gy, gx = np.gradient(nd.gaussian_filter(Hn.astype(np.float32), 1.5)); sl = np.hypot(gx, gy)
    rock = np.isin(gn, [names.index(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'gravel') if n in names])
    thr = 0.6+0.25*(fbm((H, W), 14, P['seed']+3, 3)-0.5)
    regrass = rock & (Hn < Gi-2) & (sl < thr)
    lab, k = nd.label(regrass); sz = np.bincount(lab.ravel()); regrass &= sz[lab] >= 12
    left = rock & (Hn < Gi-2) & ~regrass; lab, k = nd.label(left); sz = np.bincount(lab.ravel()); regrass |= left & (sz[lab] < 6) & (sl < 0.9)
    gn2 = gn.copy(); gn2[regrass] = gi
    return dict(G=Gi, Hn=Hn, gn=gn, gn2=gn2, F=F, lock=lock, r=r, th=th, regrass=regrass, base=base, relief=relief)
def stats(d, D, tag):
    G, Hn = D['G'], D['Hn']; ch = Hn != G; dh = G-Hn
    R0, H0 = crest(G); R1, H1 = crest(Hn)
    wet = d['fluid'] > d['ground']
    hi0 = (D['relief'] > 40); hi1 = ((Hn-D['base']) > 40)
    # 고리가 이어진 정도: 기복 40칸 넘는 능선이 차지하는 각도 비율
    def arc(m):
        a = np.zeros(360, bool); a[np.unique(D['th'][m & (D['r'] > 190)].astype(int) % 360)] = True; return int(a.sum())
    gy, gx = np.gradient(Hn.astype(np.float32)); s1 = np.hypot(gx, gy)
    o = dict(이름=tag, 바뀐칸=int((ch | D['regrass']).sum()), 높이바뀐칸=int(ch.sum()), 재질만바뀐칸=int((D['regrass'] & ~ch).sum()), 잔디로바꾼돌칸=int(D['regrass'].sum()), 최대낮춤=int(dh.max()), 올린칸=int((Hn > G).sum()), 깎는부피_블록=int(dh.sum()),
             능선반지름변동_전후=[round(float(R0.std()/R0.mean()), 3), round(float(R1.std()/R1.mean()), 3)], 능선반지름평균_전후=[round(float(R0.mean()), 1), round(float(R1.mean()), 1)],
             능선높이_최저중앙최고_전=[int(H0.min()), int(np.median(H0)), int(H0.max())], 능선높이_최저중앙최고_후=[int(H1.min()), int(np.median(H1)), int(H1.max())],
             높은능선이_두른각도_전후=[arc(hi0), arc(hi1)], 최고높이_전후=[int(G.max()), int(Hn.max())],
             잠금=dict(줄기열_높이변화최대=int(np.abs(dh[d['trunk']]).max()) if d['trunk'].any() else 0, 줄기열_바뀐칸=int((ch & d['trunk']).sum()), 수관아래열_1칸넘게바뀜=int(((np.abs(dh) > 1) & d['tree']).sum()), 수관아래열_전체=int(d['tree'].sum()),
                     물칸_바뀐칸=int((ch & wet).sum()), 물6칸안_바뀐칸=int((ch & nd.binary_dilation(wet, iterations=6)).sum()), 인공6칸안_바뀐칸=int((ch & nd.binary_dilation(d['art'], iterations=6)).sum()), 마을안쪽190칸_바뀐칸=int((ch & (D['r'] < 190)).sum())),
             검사=dict(곧은경계16칸이상_바뀐칸=straight_runs(ch), 거울대칭IoU_바뀐칸=mirror_iou(ch), 고리판정_변동0_15이상=bool(R1.std()/R1.mean() >= 0.15), 새2칸턱_완만한곳=int((step2(Hn) & ~step2(G) & (s1 < 1.5)).sum()),
                     바뀐곳_새절벽_4칸이상턱=int(((np.abs(np.diff(Hn, axis=0)) >= 4) & ~(np.abs(np.diff(G, axis=0)) >= 4)).sum()+((np.abs(np.diff(Hn, axis=1)) >= 4) & ~(np.abs(np.diff(G, axis=1)) >= 4)).sum()),
                     끊은자리_바닥높이=[int(Hn[int(CZ+312*np.sin(np.radians(a)))-BX[1], int(CX+312*np.cos(np.radians(a)))-BX[0]]) for a, *_ in PLAN[tag]['gaps']],
                     끊은자리_전높이=[int(G[int(CZ+312*np.sin(np.radians(a)))-BX[1], int(CX+312*np.cos(np.radians(a)))-BX[0]]) for a, *_ in PLAN[tag]['gaps']]))
    return o, (R0, H0, R1, H1)
if __name__ == '__main__':
    d = read_box('M11', *BX); x0, z0 = BX[0], BX[1]; names = [str(s) for s in d['names']]
    res = {}; DD = {}; CR = {}
    for tag in ('A', 'B'):
        D = design(d, tag); o, cr = stats(d, D, tag); res[tag] = o; DD[tag] = D; CR[tag] = cr
        print(json.dumps(o, ensure_ascii=False))
        ch = D['Hn'] != D['G']
        for ax in (0, 1):
            m = ch if ax == 0 else ch.T; e = m[1:] != m[:-1]; pad = np.zeros((e.shape[0], e.shape[1]+2), np.int8); pad[:, 1:-1] = e; dd = np.diff(pad, axis=1)
            rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
            for i in np.argsort(-L)[:4]: print('  곧은', 'z' if ax == 0 else 'x', int(rs[i]+1+(z0 if ax == 0 else x0)), '시작', int(cs[i]+(x0 if ax == 0 else z0)), '길이', int(L[i]))
        np.savez_compressed(ED/f'M11_설계_{tag}.npz', origin=np.array([x0, z0]), h_before=D['G'].astype(np.int16), h_after=D['Hn'].astype(np.int16), surf_before=D['gn'], surf_after=D['gn2'], changed=(D['Hn'] != D['G']) | D['regrass'], names=d['names'],
                            note=np.array('낮추기만. 열의 지표 블록(surf_after)을 새 높이에 두고 그 위는 공기(풀·눈층은 같이 내림). 잔디 칸은 아래 3칸 dirt. 나무·물·인공 둘레는 잠금.'))
    json.dump(res, open(ED/'M11_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    # ------------------------------------------------ 그림
    G = DD['A']['G'].astype(np.float32)
    rgb0 = surf_rgb(names, d['gname'], d['above'], d['biomes'], d['biome'])
    RGB = {t: surf_rgb(names, DD[t]['gn2'], d['above'], d['biomes'], d['biome']) for t in 'AB'}
    VWS = [(985, 2835, 180, -2, 25, '마을 한가운데 북쪽에서 북쪽 능선을 봄'), (960, 2900, 20, -2, 25, '마을에서 남남서쪽(새 골짜기 쪽)을 봄'),
           (985, 2560, 294, -8, 0, '북쪽 능선 위에서 동쪽(북동 안부 쪽)을 봄'), (900, 3330, 180, 4, 0, '고리 밖 남쪽에서 북쪽을 봄(실루엣)')]
    k = 0.75
    def tv(Hh, rgb, title):
        a = top_rgb(Hh, rgb, d['fluid'], d['lava'], None); im = Image.fromarray(a).resize((int(a.shape[1]*k), int(a.shape[0]*k)), Image.BILINEAR); ticks(im, x0, z0, k)
        mark(im, x0, z0, k, [(x, z, '①②③④'[i], yaw) for i, (x, z, yaw, *_r) in enumerate(VWS)])
        return label(im, title, 16)
    oA, oB = res['A'], res['B']
    row1 = hstack([tv(G, rgb0, f'① 지금 — 능선 반지름 변동 {oA["능선반지름변동_전후"][0]}(0.15 미만 = 고리로 읽힘)\n높은 능선이 두른 각도 {oA["높은능선이_두른각도_전후"][0]}° / 360°'),
                   tv(DD['A']['Hn'], RGB['A'], f'① 안 A(큰 변경) — 3곳 끊음, 변동 {oA["능선반지름변동_전후"][1]}\n두른 각도 {oA["높은능선이_두른각도_전후"][1]}°, 바뀐 칸 {oA["바뀐칸"]:,}, 최대 {oA["최대낮춤"]}칸 낮춤'),
                   tv(DD['B']['Hn'], RGB['B'], f'① 안 B(작은 변경) — 2곳 끊음, 변동 {oB["능선반지름변동_전후"][1]}\n두른 각도 {oB["높은능선이_두른각도_전후"][1]}°, 바뀐 칸 {oB["바뀐칸"]:,}, 최대 {oB["최대낮춤"]}칸 낮춤')])
    def cm(D, title):
        dh = D['G']-D['Hn']; base = np.uint8(np.dstack([shade(D['G'])*130+90]*3)); c = base.copy()
        for lo, col in ((1, (255, 235, 120)), (6, (255, 180, 40)), (20, (240, 90, 0)), (50, (190, 0, 0)), (90, (110, 0, 90))): c[dh >= lo] = col
        c[D['regrass'] & (dh == 0)] = (90, 190, 90); c[d['tree']] = c[d['tree']]//2+np.array([0, 50, 0], np.uint8); c[d['fluid'] > d['ground']] = (50, 90, 200)
        im = Image.fromarray(c).resize((int(c.shape[1]*k), int(c.shape[0]*k)), Image.NEAREST); ticks(im, x0, z0, k)
        return label(im, title, 16)
    # 능선 그림(각도별 높이)
    pw, ph = int(970*k), int(970*k); pl = Image.new('RGB', (pw, ph), (255, 255, 255)); dr = ImageDraw.Draw(pl)
    for j, (nm_, key, yl) in enumerate((('능선 높이(Y)', 1, (60, 215)), ('능선까지 거리(칸)', 0, (200, 400)))):
        y0p = 40+j*(ph//2); hh = ph//2-70
        dr.text((10, y0p-26), nm_+' — 가로: 방위(동 0°→남 90°→서 180°→북 270°)', fill=(0, 0, 0), font=FN(14)); dr.rectangle([40, y0p, pw-10, y0p+hh], outline=(150, 150, 150))
        for arr, col in ((CR['A'][key], (60, 60, 200)), (CR['B'][2+key], (0, 150, 60)), (CR['A'][2+key], (230, 90, 0))):
            pts = [(40+i/len(arr)*(pw-50), y0p+hh-(np.clip(v, *yl)-yl[0])/(yl[1]-yl[0])*hh) for i, v in enumerate(arr)]; dr.line(pts, fill=col, width=2)
        for v in yl: dr.text((4, y0p+hh-(v-yl[0])/(yl[1]-yl[0])*hh-8), str(v), fill=(0, 0, 0), font=FN(11))
    dr.text((50, ph-24), '파랑 = 지금 · 주황 = 안 A · 초록 = 안 B', fill=(0, 0, 0), font=FN(14))
    row2 = hstack([cm(DD['A'], '③ 안 A 바뀌는 칸 — 연노랑 1–5 · 노랑 6–19 · 주황 20–49 · 빨강 50–89 · 자주 90칸↑ 낮춤\n초록 = 재질만(완만해진 돌 → 잔디), 짙은 녹색 = 나무 수관(그대로)'), cm(DD['B'], '③ 안 B 바뀌는 칸 — 같은 색 기준\n올리는 칸 0'), label(pl, '③ 능선 모양 전/후\n(방위마다 가장 높은 곳의 높이와 거리)', 16)])
    rows = [row1, row2]
    for i, (vx, vz, yaw, pit, up, t) in enumerate(VWS):
        cam = (vx+.5, G[vz-z0, vx-x0]+2.62+up, vz+.5); ims = []
        for Hh, rgb, tt in ((G, rgb0, '지금'), (DD['A']['Hn'], RGB['A'], '안 A'), (DD['B']['Hn'], RGB['B'], '안 B')):
            e = eye_render(Hh, rgb, x0, z0, cam, yaw, pitch=pit, W=int(970*k), H=390, maxd=520, fluid=d['fluid'])
            ims.append(label(e, f'② 눈높이 {"①②③④"[i]} 지금 — /tp @s {vx} {int(G[vz-z0, vx-x0])+1+up} {vz}, {t}' if tt == '지금' else f'② 눈높이 {"①②③④"[i]} {tt} — 같은 자리·같은 눈높이·같은 방향', 15))
        rows.append(hstack(ims))
    out = label(vstack(rows, 10), 'M11-A 엘프 숲 둥근 고리 언덕 시안 — 고리를 끊고 능선 높이·폭을 흔듦(낮추기만). 세계에는 쓰지 않은 설계 그림(지면만 그림: 나무·큰 고목은 그리지 않음)', 22)
    out.save(OUT/'M11_시안.png'); print(out.size)
