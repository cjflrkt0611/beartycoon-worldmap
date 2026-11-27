# -*- coding: utf-8 -*-
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
BX = (4500, 1100, 5600, 1800); TX0, TZ0, TX1, TZ1 = 4600, 1200, 5500, 1700
LOCKS = [(4723, 1212, 45, '03-1 B 능선 마루 턱 계단(11/16 승인)')]
def main(THR=0.22, TAG=''):
    d = read_box('M1', *BX); x0, z0 = BX[0], BX[1]
    G = d['ground'].astype(np.int32); names = [str(s) for s in d['names']]; gn = d['gname']
    water = d['fluid'] > d['ground']; land = ~water
    half = np.array([('slab' in n or 'stairs' in n) for n in names]+[False])[np.where(gn < 0, len(names), gn)]
    def walk(H): return H.astype(np.float32)+np.where(half, 0.5, 1.0)
    # 들판(지형A 정의): 64칸 창 평균 높이 기울기 0.3 이하, 창 안 물 50% 미만, 인공 4칸 밖
    ws = nd.uniform_filter(walk(G), 64); gz, gx = np.gradient(ws); slope64 = np.hypot(gz, gx)
    wf = nd.uniform_filter(water.astype(np.float32), 64); art = nd.binary_dilation(d['art'], iterations=4)
    fieldA = land & (slope64 <= 0.3) & (wf < 0.5) & ~art
    # 평평한 들판만: 중간 규모(가우스 8칸) 기울기 0.22 미만 — 오르막 비탈(계단 턱 승인)은 뺀다
    gs = nd.gaussian_filter(G.astype(np.float32), 8); a, b = np.gradient(gs); slope8 = np.hypot(a, b)
    flat = fieldA & (slope8 < THR)
    T = (slice(TZ0-z0, TZ1-z0), slice(TX0-x0, TX1-x0))
    def stat(H, m=None):
        hw = walk(H); out = {}
        s15 = step2(hw, land)
        dmax = np.zeros(H.shape, np.float32)
        for ax in (0, 1):
            dd = np.abs(np.diff(hw, axis=ax)); ok = (land[1:] & land[:-1]) if ax == 0 else (land[:, 1:] & land[:, :-1]); dd[~ok] = 0
            if ax == 0: dmax[1:] = np.maximum(dmax[1:], dd); dmax[:-1] = np.maximum(dmax[:-1], dd)
            else: dmax[:, 1:] = np.maximum(dmax[:, 1:], dd); dmax[:, :-1] = np.maximum(dmax[:, :-1], dd)
        return dmax
    dm0 = stat(G)
    # 100칸 격자 칸 가운데 들판 2칸↑ 턱 20% 넘는 칸
    cell = np.zeros(G.shape, np.float32); cells = []
    for cz in range(TZ0, TZ1, 100):
        for cx in range(TX0, TX1, 100):
            s = (slice(cz-z0, cz-z0+100), slice(cx-x0, cx-x0+100)); f = fieldA[s]
            if f.sum() < 2000: continue
            r = float(((dm0[s] >= 1.5) & f).sum()/f.sum())
            cells.append((cx, cz, int(f.sum()), round(100*r, 1)))
            if r > 0.20: cell[s] = 1
    # 격자 선이 드러나지 않게: 칸 표시를 흐리고 잡음으로 흔든 뒤 자른다
    soft = nd.gaussian_filter(cell, 14)+(fbm(G.shape, 40, 11)-0.5)*0.35
    sel = (soft > 0.5) & flat & ~d['trunk']
    zz, xx = np.mgrid[0:G.shape[0], 0:G.shape[1]]
    lockm = np.zeros(G.shape, bool)
    for lx, lz, lr, _ in LOCKS: lockm |= (xx+x0-lx)**2+(zz+z0-lz)**2 <= lr*lr
    sel &= ~lockm
    inT = np.zeros(G.shape, bool); inT[T] = True; sel &= inT
    # 다듬는 구역 밖(고정) 이웃과의 턱을 새로 만들지 않게 하는 바닥
    Gf = np.where(sel, -999, G); p = np.pad(Gf, 1, mode='constant', constant_values=-999)
    fl = np.full(G.shape, -999, np.int32)
    for nb in (p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]):
        fl = np.maximum(fl, np.where(nb > G, np.minimum(G, nb-1), -999))
    H = G.copy()
    for it in range(80):
        p = np.pad(H, 1, mode='edge'); nmin = np.minimum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        loc = np.round(nd.uniform_filter(H.astype(np.float32), 5)).astype(np.int32)
        Hn = np.where(sel, np.maximum(np.maximum(G-3, fl), np.minimum(H, nmin+1)), H)
        if (Hn == H).all(): break
        H = Hn
    # 물가: 물 높이보다 낮추지 않는다
    wl = nd.maximum_filter(np.where(water, d['fluid'], -64), 3); H = np.where(sel, np.maximum(H, np.minimum(G, wl)), H)
    dm1 = stat(H); chg = H != G
    def rates(dm, m): return round(100*float(((dm >= 1.5) & (dm <= 2) & m).sum()/m.sum()), 2), round(100*float(((dm > 2) & m).sum()/m.sum()), 2)
    fT = fieldA & inT; flT = flat & inT
    R = dict(범위=[TX0, TZ0, TX1, TZ1], 들판칸=int(fT.sum()), 평평한들판칸=int(flT.sum()),
             들판_2칸턱_전후=[rates(dm0, fT)[0], rates(dm1, fT)[0]], 들판_3칸이상_전후=[rates(dm0, fT)[1], rates(dm1, fT)[1]],
             들판_2칸이상_전후=[round(100*float(((dm0 >= 1.5) & fT).sum()/fT.sum()), 2), round(100*float(((dm1 >= 1.5) & fT).sum()/fT.sum()), 2)],
             다듬는구역_2칸이상_전후=[round(100*float(((dm0 >= 1.5) & sel).sum()/max(1, sel.sum())), 2), round(100*float(((dm1 >= 1.5) & sel).sum()/max(1, sel.sum())), 2)],
             고른칸수=int(cell[T].sum()//10000), 다듬는구역칸=int(sel.sum()), 바뀐칸=int(chg.sum()), 낮춤분포={str(k): int(((G-H) == k).sum()) for k in (1, 2, 3)}, 최대낮춤=int((G-H).max()), 올린칸=int((H > G).sum()),
             비탈_바뀐칸=int((chg & ~flat).sum()), 승인계단잠금_바뀐칸=int((chg & lockm).sum()), 줄기열_바뀐칸=int((chg & d['trunk']).sum()), 인공4칸안_바뀐칸=int((chg & art).sum()), 물칸_바뀐칸=int((chg & water).sum()),
             최고높이_전후=[int(G[T].max()), int(H[T].max())])
    # 칸별 전후
    cb = []
    for cx, cz, nf, r in cells:
        s = (slice(cz-z0, cz-z0+100), slice(cx-x0, cx-x0+100)); f = fieldA[s]
        cb.append((cx, cz, r, round(100*float(((dm1[s] >= 1.5) & f).sum()/f.sum()), 1)))
    R['칸별_전후'] = cb; R['20%넘는칸_전후'] = [sum(1 for c in cb if c[2] > 20), sum(1 for c in cb if c[3] > 20)]
    # 인위 모양 검사(바뀐 칸 마스크, 고른 구역 마스크)
    R['검사'] = dict(곧은경계16칸이상_바뀐칸=straight_runs(chg), 곧은경계16칸이상_다듬는구역=straight_runs(sel), 거울대칭IoU=mirror_iou(sel[T]),
                   새2칸턱_다듬는구역밖=int(((dm1 >= 1.5) & ~(dm0 >= 1.5) & ~sel).sum()), 새2칸턱_전체=int(((dm1 >= 1.5) & ~(dm0 >= 1.5)).sum()),
                   평탄판_9x9완전평면_전후=[int((nd.maximum_filter(G, 9) == nd.minimum_filter(G, 9))[sel].sum()), int((nd.maximum_filter(H, 9) == nd.minimum_filter(H, 9))[sel].sum())])
    # 선택표 미리보기와 같은 정의(33칸 창 기울기 0.3 미만, 지면 높이 차 2 이상)로도 잰다
    sm = nd.uniform_filter(G.astype(np.float32), 33); a, b = np.gradient(sm); f33 = (np.hypot(a, b) < 0.3) & inT
    R['미리보기정의_2칸이상_전후'] = [round(100*float((step2(G+0.0) & f33).sum()/f33.sum()), 2), round(100*float((step2(H+0.0) & f33).sum()/f33.sum()), 2)]
    R['기울기별'] = []
    for lo, hi in ((0, .1), (.1, .22), (.22, .35), (.35, .5), (.5, 9)):
        m = fieldA & inT & (slope8 >= lo) & (slope8 < hi)
        R['기울기별'].append((lo, hi, int(m.sum()), round(100*float(((dm0 >= 1.5) & m).sum()/max(1, m.sum())), 1), round(100*float(((dm1 >= 1.5) & m).sum()/max(1, m.sum())), 1)))
    R['칸별_전후'] = [c for c in R['칸별_전후'] if c[2] > 20]
    print(TAG, {k: R[k] for k in ('들판_2칸이상_전후','미리보기정의_2칸이상_전후','다듬는구역_2칸이상_전후','다듬는구역칸','바뀐칸','낮춤분포','20%넘는칸_전후','기울기별','검사','칸별_전후')})
    json.dump(R, open(ED/f'M1_수치{TAG}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    np.savez_compressed(ED/f'M1_설계{TAG}.npz', origin=np.array([x0, z0]), h_before=G.astype(np.int16), h_after=H.astype(np.int16), surf_before=gn, surf_after=gn, above_before=d['above'], above_after=d['above'],
                        changed=chg, names=d['names'], note=np.array('높이만 낮춤. 열의 지표 블록(surf)과 그 위 블록(above: 눈층·풀)을 새 높이로 그대로 옮기고 사이 칸은 공기. 좌표 = origin + (열 x, 행 z).'))
    np.savez_compressed(ED/f'M1_중간{TAG}.npz', sel=sel, flat=flat, fieldA=fieldA, dm0=dm0, dm1=dm1, lockm=lockm, cell=cell)
if __name__ == '__main__':
    main(0.22, '')
    main(0.40, '_비탈포함')
    main(9, '_들판전부')
